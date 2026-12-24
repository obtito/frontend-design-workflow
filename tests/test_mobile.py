"""Run with python3 -B -m unittest discover -s tests. No network or SDK needed."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / "skills" / "frontend-design-workflow"
PLAN = WORKFLOW / "scripts" / "mobile-plan.py"


class MobileTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)

    def fixture(self, name, text=""):
        f = self.base / name
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")
        return f

    def plan(self, *args):
        before = {f: f.read_bytes() for f in self.base.rglob("*") if f.is_file()}
        data = json.loads(subprocess.check_output(
            [sys.executable, "-B", PLAN, self.base, "--json", *args]))
        after = {f: f.read_bytes() for f in self.base.rglob("*") if f.is_file()}
        self.assertEqual(before, after)
        self.assertEqual(data["kind"], "plan-only")
        for entry in data["plans"]:
            self.assertTrue((WORKFLOW / entry["guide"]).is_file())
            self.assertTrue(entry["pending"])
        return data

    def test_empty_and_unrelated(self):
        self.assertFalse(self.plan()["plans"])
        self.fixture("app.json", '{"name":"sample"}')
        self.assertFalse(self.plan()["plans"])
        self.fixture("index.html")
        self.assertEqual(set(self.plan()["candidates"]), {"h5"})

    def test_wechat_with_custom_root(self):
        self.fixture("project.config.json", '{"miniprogramRoot":"packages/app/"}')
        self.assertEqual(set(self.plan()["candidates"]), {"wechat"})

    def test_wechat_without_config(self):
        self.fixture("pages/booking/booking.wxml")
        self.assertEqual(set(self.plan()["candidates"]), {"wechat"})

    def test_expo_scope(self):
        self.fixture("app.json", '{"expo":{"name":"app"}}')
        result = self.plan("--target", "android", "--scenario", "form")
        self.assertEqual(result["stacks"], ["Expo"])
        self.assertEqual(set(result["candidates"]), {"ios", "android"})
        self.assertEqual([p["target"] for p in result["plans"]], ["android"])
        self.assertGreater(len(result["plans"][0]["pending"]),
                           len(self.plan("--target", "android")["plans"][0]["pending"]))

    def test_mixed_source_targets(self):
        self.fixture("package.json", json.dumps({"dependencies": {
            "@tarojs/taro": "*", "@tarojs/plugin-platform-weapp": "*",
            "@tarojs/plugin-platform-h5": "*"}}))
        data = self.plan("--target", "wechat")
        self.assertEqual(set(data["candidates"]), {"h5", "wechat"})
        self.assertEqual(data["stacks"], ["Taro"])
        self.assertEqual([p["target"] for p in data["plans"]], ["wechat"])

    def test_uniapp_unconfirmed(self):
        self.fixture("src/pages.json", "{}")
        self.fixture("src/manifest.json", "{}")
        self.assertIn("uni-app", self.plan()["stacks"])
        self.assertFalse(self.plan()["plans"])

    def test_flutter_native_and_explicit(self):
        self.fixture("pubspec.yaml", "dependencies:\n  flutter:\n    sdk: flutter\n")
        self.assertEqual(set(self.plan()["candidates"]), {"ios", "android"})
        self.assertEqual([p["target"] for p in self.plan(
            "--target", "android", "--target", "ios", "--target", "ios")["plans"]], ["android", "ios"])

    def test_native_projects(self):
        self.fixture("app/src/main/AndroidManifest.xml")
        self.assertEqual(set(self.plan()["candidates"]), {"android"})
        self.fixture("ios/Booking.xcodeproj/project.pbxproj")
        self.assertEqual(set(self.plan()["candidates"]), {"ios", "android"})

    def test_invalid_config(self):
        self.fixture("package.json", "not valid")
        data = self.plan("--target", "ios")
        self.assertTrue(data["notes"])
        self.assertEqual(data["plans"][0]["target"], "ios")

    def test_upgrade_and_rollback_copy(self):
        def run(*args, code=0):
            p = subprocess.run([sys.executable, "-B", ROOT / "install.py", "--dest",
                                self.base, "--core-only", *args], capture_output=True, text=True)
            self.assertEqual(p.returncode, code, p.stderr)
        run()
        rel = "frontend-design-workflow/SKILL.md"
        changed = self.fixture(rel, "---\nname: frontend-design-workflow\n---\ncustom")
        original = changed.read_bytes()
        other = self.fixture("lucent-inspired-web-design/personal.txt", "local")
        run()
        self.assertEqual(changed.read_bytes(), original)
        run("--check", code=1)
        run("--update-workflow")
        self.assertEqual(changed.read_bytes(), (WORKFLOW / "SKILL.md").read_bytes())
        self.assertEqual(other.read_text(), "local")
        run("--check")
        run("--update-workflow")
        backups = list(self.base.glob("*.zip"))
        self.assertEqual(len(backups), 1)
        with ZipFile(backups[0]) as z:
            self.assertEqual(z.read(rel), original)
