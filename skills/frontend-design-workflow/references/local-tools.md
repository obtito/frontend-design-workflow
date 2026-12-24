# 本机执行参考

先用仓库自己的预览和测试。完整安装后，以下技能位于 Codex 用户技能目录中，不要求项目使用 React，也不用把技能依赖复制进项目。

## 选择执行环境

移动端先读[平台识别与验收](mobile.md)。微信小程序和原生 App 分别使用[微信检查路径](wechat.md)和[原生检查路径](native.md)。以下浏览器检查仅覆盖网页及可独立运行的网页原型。

## 页面和交互检查

在目标项目中执行。把示例地址或文件替换成实际入口。只对可信的静态构建或本地开发服务运行，页面自身的脚本仍可访问网络。需要真实登录时优先使用项目提供的测试环境。

```sh
skills="${CODEX_HOME:-$HOME/.codex}/skills"
check="$skills/frontend-design-workflow/scripts/check-layout.mjs"
node "$check" http://127.0.0.1:5173/ --kind dashboard --quick
node "$check" dist/index.html --kind site --edges
```

脚本需要 Node.js 22 或更新版本和 Chrome、Chromium 或 Edge，调用 Taste 的 look.mjs。默认检查 1440、390、1024、768、320 像素宽度，最后一档带减少动态效果与放大文字。快速模式取前两档。加 `--mobile` 会逐项运行 320 × 720、375 × 667、390 × 844、430 × 932、844 × 390，分别输出报告，不与 `--quick`、`--edges`、`--at` 混用。可用 `--at 375x667` 补测矮屏，用 `--against <上次报告路径>` 对照旧版。查看打印路径中的 report.json、截图和可用的交互记录。退出码 0 表示自动检查完成且没有阻断问题，1 表示检测到异常，2 表示未完成。截图和报告在临时目录，需长期交付时另存所需证据。

可信离线 HTML 还可以用 `--task <步骤文件.json>`。例如把下面的选择器和断言改为实际弹窗，按打开、内容、退出、焦点归位测试。不要在这条路径上触发真实提交。浏览器预览 URL 的交互用项目测试或本机浏览器验证。

```json
[["tap","#open"],["see","dialog[open]","周末夜游"],["key","Escape"],["see","#open:focus"]]
```

中文优先检查标题自然断行、无空格的长标识、数字与单位、输入法候选及键盘遮挡。模拟宽度无法证明真机键盘行为。用键盘检查焦点是否被吸顶栏遮住，验证提交错误定位、保留已填值和可恢复的反馈。不把自动报告当成完整无障碍审计。

## 专项工具

- **品牌**。运行 `python3 "$skills/brand-identity/scripts/brand.py" check --json` 验证字体处理和浏览器。如已安装 uv，依赖会使用独立缓存。没有 uv 时按 check 的输出创建虚拟环境。输出只放在当前任务指定的位置。
- **版式**。Taste 的 style.mjs 用公开、不含身份信息的简短英语或德语描述选择候选。营销页用 site 或 software，工具用 dashboard。实际页面保留项目语言，逐项验证中文字体与换行。
- **界面检查**。首次执行时启动器可能需要下载并校验当前平台对应的引擎。Impeccable 启动器位于 `"$skills/impeccable/scripts/impeccable"`。独立执行完整技能时按它的说明运行。仅参考检查项时可以直接阅读 reference 下的 audit、adapt、harden、craft-floor。
- **演示**。首次使用时在 Stageshow 技能目录执行 `npm ci --ignore-scripts`，准备独立的 React 和 Vite 示例环境。可从技能目录执行 `./node_modules/.bin/vite playground --config playground/vite.config.ts --host 127.0.0.1`，只在本地预览。把定制代码放在本次任务的独立位置，保留全局示例。优先在 Vite 开发预览执行 scripts/film.mjs，合并 CSS 的构建产物可能让检查器误判样式归属。分别看静帧、操作过渡与循环衔接。报告若有采样缺口或告警，标明未通过的部分。自带示例也要检查，不能直接当作已验收的成品。检查结束关闭临时服务。
- **结构图**。先读 dimensional-drawing/examples 的静态图。需要导出动画时，使用 dimensional-drawing-motion/adapters/headless/render.mjs。在该适配器目录用 `npm install --ignore-scripts` 安装 Playwright，指定本机浏览器和支持 libx264 的 ffmpeg。macOS 示例为 `CHROMIUM_PATH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"`，已安装 imageio-ffmpeg 但 ffmpeg 不在 PATH 时可用 `--ffmpeg "$(python3 -c 'import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())')"`。先用 `--still` 查重叠和裁切，再按要求导出。

## 需要联合评审时

用户点名外部模型时，先确认当前可用的模型。将同一项任务、不可变条件与必要证据交给两方，按授权范围提供材料。Neon 从核心操作和品牌辨识度提出一种替代构图，移动端检查单手可达性和宿主惯例。Claude 从组件复用、失败恢复和改动范围挑一条反例，区分网页、平台工具和真机证据。各自先独立判断。对分歧用同一份内容和视口复现，以任务能否完成、是否符合约束和实际画面做取舍。只看了方案的评审不能证明实现已通过。常规任务在本地完成，无需外部模型。

## 延伸设计参考

需要校准创意方向时，从 [Anthropic 前端设计](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md) 借鉴如何从产品本身选出视觉重点。需要检查键盘焦点、表单恢复与内容溢出时，参考 [Vercel 界面指南](https://github.com/vercel-labs/web-interface-guidelines/blob/main/command.md)。仅按需查阅，已安装技能可独立工作。
