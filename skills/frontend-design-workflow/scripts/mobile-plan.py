"""Identify likely mobile hosts and print a test plan. No builds or project writes."""
import argparse
import json
from pathlib import Path

PLATFORMS = {
    "h5": ("mobile.md", "浏览器与移动 Web", [
        "检查窄屏、矮屏、横向布局与文本放大，复核真实浏览器工具栏伸缩",
        "验证软键盘、底部操作和焦点可见性，触控不依赖悬停"]),
    "wechat": ("wechat.md", "微信小程序", [
        "构建微信目标，在开发者工具检查页面注册、胶囊、底栏和原生组件层级",
        "从分享直达、正常入栈、切后台后返回，分别检查前进、回退与数据恢复",
        "在 iOS 和 Android 微信复验输入、读屏和安全区"]),
    "ios": ("native.md", "iOS", [
        "按工程选择 Xcode 目标，在小屏模拟器测试安全区、动态字体和交互式返回取消",
        "检查主要命中范围、深色外观、VoiceOver 顺序和真机键盘"]),
    "android": ("native.md", "Android", [
        "确认模块和变体，验证系统栏、软键盘、字体缩放、旋转和分屏",
        "验证系统返回、预测性返回取消、三键导航和 TalkBack"]),
}
SCENARIOS = {
    "form": "切换输入法并输入中文，检查最后一项、错误定位、连点去重和超时恢复",
    "gesture": "验证拖动取消、边缘返回与滚动冲突，检查无手势的等效入口",
    "permission": "在测试环境模拟授权、拒绝和撤销，验证手动替代路径",
}


def detect(root):
    warnings, hosts, stacks = [], {}, []
    def read(name):
        file = root / name
        if not file.is_file() or file.is_symlink():
            return ""
        try:
            if file.stat().st_size <= 1_000_000:
                return file.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError):
            pass
        warnings.append(f"无法读取或文件过大 {name}")
        return ""

    def config(name):
        text = read(name)
        if text:
            try:
                data = json.loads(text)
                if isinstance(data, dict):
                    return data
            except ValueError:
                pass
            warnings.append(f"配置需手动核对 {name}")
        return {}

    def mark(host, source):
        hosts.setdefault(host, []).append(source)

    pkg = config("package.json")
    deps = {key for section in ("dependencies", "devDependencies", "peerDependencies")
            if isinstance(pkg.get(section), dict) for key in pkg[section]}
    wx = config("project.config.json")
    if wx.get("compileType") in ("miniprogram", "plugin") or wx.get("miniprogramRoot"):
        mark("wechat", "project.config.json")
    if any((root / f).is_file() for f in ("app.wxss", "miniprogram/app.wxss", "src/app.wxss")):
        mark("wechat", "app.wxss")
    if any((root / d).is_dir() and any((root / d).glob("*/*.wxml"))
           for d in ("pages", "miniprogram/pages", "src/pages")):
        mark("wechat", "WXML")
    if "@tarojs/taro" in deps:
        stacks.append("Taro")
    if "@dcloudio/uni-app" in deps or any(
            (root / d / "pages.json").is_file() and (root / d / "manifest.json").is_file()
            for d in (".", "src")):
        stacks.append("uni-app")
    if deps & {"@tarojs/plugin-platform-weapp", "@dcloudio/uni-mp-weixin"}:
        mark("wechat", "微信构建依赖")
    if "expo" in deps or isinstance(config("app.json").get("expo"), dict):
        stacks.append("Expo")
    elif "react-native" in deps:
        stacks.append("React Native")
    if any(line.strip() == "sdk: flutter" for line in read("pubspec.yaml").splitlines()):
        stacks.append("Flutter")
    if set(stacks) & {"Expo", "React Native", "Flutter"}:
        for host in ("ios", "android"):
            mark(host, "跨端框架可能支持，需核对实际构建目标")
    for base in (root, root / "ios"):
        if not base.is_dir() or base.is_symlink():
            continue
        projects = [f for f in base.glob("*.xcodeproj/project.pbxproj") if f.is_file()]
        if projects or any(base.glob("*.xcworkspace")):
            mark("ios", "Xcode 工程，确认目标是否为 iOS")
            break
    if any((root / d / "src/main/AndroidManifest.xml").is_file()
           for d in (".", "app", "android", "android/app")):
        mark("android", "AndroidManifest.xml")
    if (root / "index.html").is_file() or deps & {
            "react-dom", "next", "nuxt", "react-native-web", "@dcloudio/uni-h5",
            "@tarojs/plugin-platform-h5"} or ("vue" in deps and not stacks):
        mark("h5", "Web 入口或依赖，确认是否面向浏览器")
    if len(hosts) > 1:
        warnings.append("检测到多个候选，仅按用户要求选择交付端。")
    return hosts, stacks, warnings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path, default=Path.cwd())
    parser.add_argument("--target", choices=PLATFORMS, action="append")
    parser.add_argument("--scenario", choices=SCENARIOS, action="append", default=[])
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if not args.root.is_dir():
        parser.error("请指定应用目录")
    hosts, stacks, warnings = detect(args.root)
    if not hosts and not args.target:
        warnings.append("宿主未确定，检查工程入口或用 --target 指定。")
    if args.target and set(args.target) - hosts.keys():
        warnings.append("按指定平台规划，部分目标没有对应的工程线索。")
    targets = dict.fromkeys(args.target or hosts)
    plans = []
    for host in targets:
        guide, label, tests = PLATFORMS[host]
        plans.append({"target": host, "label": label, "guide": "references/" + guide,
                      "pending": tests + [SCENARIOS[k] for k in dict.fromkeys(args.scenario)]})
    report = {"kind": "plan-only", "stacks": stacks, "candidates": hosts,
              "selection": "explicit" if args.target else "inferred",
              "notes": warnings, "plans": plans}
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return
    print("待测计划 · 未执行构建、浏览器或设备测试")
    if stacks:
        print("框架", "、".join(stacks))
    for key, hints in hosts.items():
        print("候选", key, " / ".join(hints))
    for note in warnings:
        print(note)
    for plan in plans:
        print("\n", plan["label"], plan["guide"])
        for item in plan["pending"]:
            print("  [ ]", item)


if __name__ == "__main__":
    main()
