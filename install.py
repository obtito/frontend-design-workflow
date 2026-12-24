"""Install the workflow for the current Codex user using Python 3.10+."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from http.client import IncompleteRead
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import ssl
import stat
import sys
from tempfile import TemporaryDirectory
import time
from urllib.error import HTTPError, URLError
import urllib.request
from zipfile import ZipFile, BadZipFile, is_zipfile, ZIP_DEFLATED
from uuid import uuid4

ROOT = Path(__file__).resolve().parent
CORE = ("frontend-design-workflow", "lucent-inspired-web-design")
DEFAULT = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "skills"


def download(repo, revision, archive):
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo) or not re.fullmatch("[a-f0-9]{40}", revision):
        raise ValueError(f"Invalid source: {repo} @ {revision}")
    url = f"https://codeload.github.com/{repo}/zip/{revision}"
    tls = ssl.create_default_context()
    # Some macOS Python builds ship without a default CA path.
    if not tls.get_ca_certs() and Path("/etc/ssl/cert.pem").is_file():
        tls.load_verify_locations("/etc/ssl/cert.pem")
    print(f"Download {repo} @ {revision[:12]}", flush=True)
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "frontend-design-workflow"})
            with urllib.request.urlopen(req, context=tls, timeout=60) as response, archive.open("wb") as out:
                shutil.copyfileobj(response, out)
            if not is_zipfile(archive):
                raise BadZipFile(f"Incomplete download: {repo}")
            return
        except (URLError, TimeoutError, ConnectionError, IncompleteRead, BadZipFile) as exc:
            if attempt == 2 or (isinstance(exc, HTTPError) and exc.code not in (408, 429, 500, 502, 503, 504)):
                raise
            print(f"Retrying {repo} after {exc}", file=sys.stderr, flush=True)
            time.sleep(2 ** attempt)


def extract(z, prefix, target):
    for entry in z.infolist():
        if entry.is_dir() or not entry.filename.startswith(prefix):
            continue
        suffix = entry.filename[len(prefix):]
        rel = PurePosixPath(suffix)
        mode = entry.external_attr >> 16
        if (not rel.parts or rel.is_absolute() or ".." in rel.parts or "\\" in suffix
                or ":" in suffix or stat.S_ISLNK(mode)):
            raise ValueError(f"Invalid archive entry: {entry.filename}")
        dest = target / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        with z.open(entry) as src, dest.open("xb") as out:
            shutil.copyfileobj(src, out)
        if mode & 0o111:
            dest.chmod(0o755)


def prepare(repo, revision, paths, stage):
    archive = stage / (repo.replace("/", "_") + ".zip")
    download(repo, revision, archive)
    with ZipFile(archive) as z:
        roots = {item.split("/", 1)[0] for item in z.namelist()}
        if len(roots) != 1:
            raise ValueError(f"Unexpected archive layout: {repo}")
        root = roots.pop() + "/"
        for name, subdir in paths.items():
            target = stage / name
            extract(z, root + subdir + "/", target)
            entry = target / "SKILL.md"
            if not entry.is_file():
                raise ValueError(f"Missing skill: {name}")
            for filename in ("LICENSE", "NOTICE", "NOTICE.md"):
                if root + filename in z.namelist() and not (target / filename).exists():
                    (target / filename).write_bytes(z.read(root + filename))
            if name == "brand-identity":
                (target / "requirements.txt").write_bytes(z.read(root + "requirements.txt"))
            if name == "impeccable":
                (target / "scripts/impeccable").chmod(0o755)
            if name in ("design-taste-frontend", "review-animations"):
                # Translate Claude-only frontmatter for Codex without changing the skill body.
                start, front, body = entry.read_text(encoding="utf-8").split("---\n", 2)
                if name == "design-taste-frontend":
                    front = front.split("hooks:\n", 1)[0]
                else:
                    front = front.replace("disable-model-invocation: true\n", "")
                    (target / "agents").mkdir(exist_ok=True)
                    (target / "agents/openai.yaml").write_text(
                        "policy:\n  allow_implicit_invocation: false\n", encoding="utf-8")
                entry.write_text(start + "---\n" + front + "---\n" + body, encoding="utf-8")


def current_workflow(target):
    source = ROOT / "skills" / CORE[0]
    return all((target / f.relative_to(source)).is_file()
               and (target / f.relative_to(source)).read_bytes() == f.read_bytes()
               for f in source.rglob("*") if f.is_file() and "__pycache__" not in f.parts
               and f.name != ".DS_Store")


def update_workflow(target, new):
    # Keep backups zipped so Codex will never discover a second SKILL.md.
    backup = target.parent / f"{target.name}-backup-{uuid4().hex[:10]}.zip"
    paths = list(target.rglob("*"))
    if target.is_symlink() or any(f.is_symlink() or not (f.is_file() or f.is_dir()) for f in paths):
        raise ValueError(f"Cannot safely back up special paths in {target}")
    with ZipFile(backup, "x", compression=ZIP_DEFLATED) as z:
        for f in paths:
            z.write(f, f.relative_to(target.parent))
    with ZipFile(backup) as z:
        if z.testzip() is not None:
            raise BadZipFile(f"Backup failed: {backup}")
    print(f"Backup: {backup}")
    previous = new.parent / "previous-workflow"
    target.rename(previous)
    try:
        new.rename(target)
    except BaseException:
        previous.rename(target)
        raise
    print(f"Updated {target.name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dest", type=Path, default=DEFAULT, help="Skills directory")
    parser.add_argument("--core-only", action="store_true", help="Install workflow and Lucent offline")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="Check entries and bundled workflow files")
    mode.add_argument("--update-workflow", action="store_true",
                      help="Back up and replace only the main workflow, also install missing skills")
    args = parser.parse_args()
    dest = args.dest.expanduser().resolve()
    sources = {} if args.core_only else json.loads((ROOT / "sources.json").read_text(encoding="utf-8"))
    names = [*CORE, *(n for src in sources.values() for n in src["skills"])]
    if len(set(names)) != len(names) or any(not re.fullmatch("[a-z0-9-]+", n) for n in names):
        raise ValueError("Invalid skill list")
    missing = []
    replace = False
    for name in names:
        target = dest / name
        entry = target / "SKILL.md"
        if entry.is_file() and f"name: {name}" in entry.read_text(encoding="utf-8").splitlines():
            if name == CORE[0] and not current_workflow(target):
                if args.update_workflow:
                    if target.resolve() == (ROOT / "skills" / name).resolve():
                        raise ValueError("Cannot update the source directory in place")
                    replace = True
                    missing.append(name)
                else:
                    print(f"Different workflow files: {target}. Use --update-workflow to back up and replace.")
                    if args.check:
                        missing.append(name)
            else:
                print(f"Found {name}")
        elif args.check:
            print(f"Missing or invalid: {name}")
            missing.append(name)
        elif target.exists() or target.is_symlink():
            raise ValueError(f"Will not overwrite existing path: {target}")
        else:
            missing.append(name)
    if args.check or not missing:
        return int(bool(missing))
    dest.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".frontend-", dir=dest) as folder:
        stage = Path(folder)
        for name in CORE:
            if name in missing:
                shutil.copytree(ROOT / "skills" / name, stage / name, ignore=shutil.ignore_patterns(
                    ".DS_Store", "node_modules", "__pycache__"))
        with ThreadPoolExecutor(max_workers=3) as pool:
            tasks = []
            for repo, source in sources.items():
                paths = {n: p for n, p in source["skills"].items() if n in missing}
                if paths:
                    tasks.append(pool.submit(prepare, repo, source["revision"], paths, stage))
            for task in tasks:
                task.result()
        for name in missing:
            if f"name: {name}" not in (stage / name / "SKILL.md").read_text(encoding="utf-8").splitlines():
                raise ValueError(f"Unexpected skill name: {name}")
        if replace:
            update_workflow(dest / CORE[0], stage / CORE[0])
            missing.remove(CORE[0])
        for name in missing:
            if os.path.lexists(dest / name):
                raise FileExistsError(dest / name)
            (stage / name).rename(dest / name)
            print(f"Installed {name}")
    print(f"Ready in {dest}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, BadZipFile, KeyError, IncompleteRead) as exc:
        sys.exit(f"Installation failed: {exc}")
