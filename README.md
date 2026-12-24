# Frontend Design Workflow · 前端设计工作流

一个面向 Codex 的中文技能。用同一个入口做前端规划、页面实现、局部修复和设计评审。工作流先读当前项目，再按任务组合品牌、排版、交互与浏览器检查工具。

```text
$frontend-design-workflow 为同一场夜游活动设计观众预约页和工作人员检票台。
沿用现有品牌，先给我两个页面的布局和状态变化，暂时不写代码。
```

预约页帮人决定要不要来，检票台让工作人员连续核验。两者可以共用字体和品牌色，但应该有不同的信息密度、控件位置和操作反馈。

| 场景 | 先解决的问题 | 验收示例 |
| --- | --- | --- |
| 预约页 | 时间、地点、剩余名额和下一步是否清楚 | 满额时能找到其他场次，手机上能完成选择 |
| 检票台 | 检索、核对和确认是否连贯 | 重复核验有提示，失败后保留输入和焦点 |
| 局部修复 | 哪个组件改变就能解决问题 | 同一份数据对比修改前后，检查相邻调用方 |
| 只做评审 | 哪个问题最影响用户完成任务 | 给出复现条件、证据和最小修法，保持源码原样 |

## 安装

使用 Python 3.10 或更新版本。完整安装从 [六个固定版本的 GitHub 仓库](sources.json) 获取十项配套技能，加上本仓库的工作流和 Lucent，共十二个入口。

```sh
git clone https://github.com/obtito/frontend-design-workflow.git
cd frontend-design-workflow
python3 install.py
python3 install.py --check
```

默认安装到 `~/.codex/skills`。如果设置了 `CODEX_HOME`，则使用其下的 `skills`。用 `--dest <目录>` 可自定义位置。已有同名技能将保留，冲突路径会报错。检查命令只核对入口名称，不验证上游版本或浏览器环境。

只需要设计流程和 Lucent 参考时，可以在下载本仓库后离线安装。

```sh
python3 install.py --core-only
python3 install.py --core-only --check
```

在下一轮 Codex 对话中输入 `$frontend-design-workflow` 和任务。切换项目时无需重新安装。

## 三种常用指令

**从设计到实现**

> $frontend-design-workflow 结合现有产品和内容，重新设计首页并实现。保留路由和数据接口，验证手机和桌面的主操作。

**只做局部修复**

> $frontend-design-workflow 只修复退款弹窗在小屏上按钮被挡住的问题。保留品牌和其他页面的现有行为，使用测试数据。

**只做评审**

> $frontend-design-workflow 审查注册流程，按影响列出复现步骤和修改建议，区分实测与推断，不改文件。

## 浏览器检查

完整安装后可用 Node.js 22+ 和 Chrome、Edge 或 Chromium 运行下面的本地演示。示例会打开弹窗、检查文字、按 Escape 关闭，再确认焦点回到按钮。

```sh
node "${CODEX_HOME:-$HOME/.codex}/skills/frontend-design-workflow/scripts/check-layout.mjs" \
  examples/dialog.html --kind dashboard --task examples/dialog.json
```

默认检查五种宽度，交互步骤在桌面和手机宽度执行。截图和 JSON 报告写入临时目录。仅对可信本地页面运行，模拟视口不能覆盖所有真机行为。

## 技能与来源

| 模块 | 分工 | 来源 |
| --- | --- | --- |
| Frontend Design Workflow | 选择任务范围、组合技能、组织验收 | [工作流正文](skills/frontend-design-workflow/SKILL.md) |
| Lucent Inspired | 编辑式排版、证据交互、指针效果 | [独立整理的设计参考](skills/lucent-inspired-web-design/references/design-reference.md) |
| Brand Identity | 标志、字形、颜色和品牌应用 | [fatihaydost/brand-identity-skill](https://github.com/fatihaydost/brand-identity-skill) |
| Taste | 版式方向和浏览器检查 | [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) |
| Emil Skills | 控件手感、动效机会、编排与审查 | [emilkowalski/skills](https://github.com/emilkowalski/skills) |
| Dimensional Drawing 与 Motion | 结构标注和结构图动画 | [enesozturk/dimensional-drawing](https://github.com/enesozturk/dimensional-drawing) |
| Stageshow | 独立产品演示 | [benjitaylor/skills](https://github.com/benjitaylor/skills/tree/main/stageshow) |
| Impeccable | 可用性、无障碍和响应式检查 | [pbakaus/impeccable](https://github.com/pbakaus/impeccable) |

安装器按清单下载第三方技能并保留上游许可文件。为适配 Codex，安装时会去掉 Taste 的 Claude 专用停止钩子，将 Review Animations 的显式调用设置转换为 Codex 策略。仓库不分发第三方运行程序、依赖缓存或业务项目。

品牌测量、演示预览和视频导出的运行依赖按需准备。联合评审仅在明确要求并具备相应模型访问权限时使用。详见[工具配置和验证方法](skills/frontend-design-workflow/references/local-tools.md)。
