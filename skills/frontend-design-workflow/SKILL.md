---
name: frontend-design-workflow
description: 跨项目的前端与移动端设计工作流。按任务规划、评审、局部修复或实现网站、H5、PWA、微信小程序、iOS、Android，以及已有 React Native、Expo、Flutter、Taro 和 uni-app 界面。处理手机优先布局、品牌、动效、手势、键盘遮挡、安全区和多端验收。适合“用我的前端工作流做”“把这个页面适配手机”等请求。纯后端与构建排错无需启动。
---

# 前端与移动端设计工作流

## 先界定交付范围

有源码时先读项目约定、目标页面和相邻组件，找出可用的内容、品牌变量、路由、数据接口和本地预览方式。能从项目判断的事直接判断。用一句话锁定谁在什么场景做什么、完成后看到什么，以及这次保留什么。小改可直接执行。

| 用户想要的结果 | 如何完成 |
|---|---|
| 只规划 | 包括“先审批”“仅设计”。给出目标平台和原型载体、页面关系、视觉取舍、组件与关键状态、操作和失败恢复、可访问性与待测项。无源码时跳过工程探测，用明确的假设出方案，遵守约定的停止位置。 |
| 只评审 | 保持项目文件和业务数据原样。按影响列出位置、复现条件、证据、造成的后果和最小修法。标明实测与推断。 |
| 局部调整 | 先定位现有组件、状态和影响范围，复用设计变量。同位置、同数据对比前后，检查相邻功能。用户限定单页时，优先用局部样式或默认关闭的组件选项，保持其他调用方行为并核对。 |
| 新建或整体改版 | 从内容和任务确定方向，打通主要路径，落实响应式与状态，检查成品并修复范围内的问题。仅在用户要求确认或确需选择时暂停。 |

## 先分清运行环境

先看用户指定的交付端，再看目标应用的配置和实际路由。手机端可能是网页、微信小程序、原生界面或嵌入 WebView 的局部页面。进入具体应用目录，必要时用 [离线识别工具](scripts/mobile-plan.py) 读取工程线索。工具只给候选和待测项。多个候选时沿用用户选定范围，确实影响交付且无法判断时才澄清。保留当前技术栈。

| 交付端 | 设计与验收依据 |
|---|---|
| 桌面网站或普通响应式页面 | 沿用下文的 Web 流程。涉及触控、手机布局或手机专属交互时再读移动端参考。 |
| H5、PWA、内嵌网页 | 读 [移动端共通规则与 H5](references/mobile.md)，交付 DOM、CSS 和交互，分别检查网页与外层宿主。 |
| 微信小程序 | 读 [移动端共通规则](references/mobile.md) 和 [微信小程序](references/wechat.md)。原生小程序交付 WXML、WXSS、JS 或 TS、JSON。Taro 或 uni-app 改源文件，按微信目标构建。 |
| iOS、Android、React Native、Expo、Flutter | 读 [移动端共通规则](references/mobile.md) 和 [原生与跨端 App](references/native.md) 对应章节。按实际平台交付可集成的视图、导航和状态。 |
| 同一流程交付多端 | 先定共用的内容、主操作、成功条件和异常恢复，按端说明差异，逐端验证。只要求一个端时不要扩成全端改版。 |

限定单端时保留其他端的代码路径与行为。共享组件优先用目标端分支或默认关闭的选项。全局配置变更单列影响；其他端没有运行证据就注明行为待测。用户要求实现小程序或原生功能时，应修改对应工程。HTML 示意、浏览器截图与样例代码都不能代替宿主构建和运行结果。

## 让页面用途决定布局

同一宿主内复用品牌标识、语义颜色、字体和基础组件。跨端复用业务含义和视觉层级，控件、字阶、导航和反馈按宿主适配。每页只选一个主导构图，公开页和工作台可以有不同节奏。对新设计，在排版前同时推演初始画面、关键操作、结果及失败后的下一步。有明确方向就沿用。做局部修复时直接复现，跳过风格探索。方向开放时，比较有实质差异的构图，选出最能支撑任务的一种，说明一处舍弃的做法及原因。

- **访问者做选择**。把影响决定的事实、产品证据和下一步放在一起。活动页可以让日期、地点和报名状态组成海报主体。满额时仍能找到后续安排。
- **使用者反复操作**。让高频工具靠近结果，优先扫读、连续操作和错误恢复。同一活动的核销台应围绕检索、身份核对、核销和重复提示组织。更新后保持列表位置、筛选与焦点。
- **读者查证信息**。用正文宽度、目录、定位与出处帮助阅读。手机上让依据靠近对应结论，返回时保留阅读位置。
- **体验与演示**。用一个可操作的实例解释产品。允许跳过动画，内容在触屏、键盘和减少动态效果时仍可获得。样例和真实操作分清，避免暗示已发生真实提交。

用项目特有的素材、内容关系或操作反馈建立辨识度。遮住标志后，检查页面是否仍能说明产品用途。若换个名字就能套到任何产品，先改信息组织。不要为了风格统一硬套深色、波纹、卡片数量、固定分区或某个框架。

## 按需组合本机技能

从本技能的同级目录读取各技能的 SKILL.md。下表附上对应的公开源文件。离线精简安装只含工作流和 Lucent，其余技能缺失时按本页的原则执行并说明缺少的专项检查。按任务选读入口和必要参考。让一个方向主导，其他技能解决具体问题。用户明确选择、现有业务约束和无障碍需求优先于参考示例。局部修补不顺带换品牌、加依赖或重做全站。已有品牌且本次不改品牌时跳过 Brand Identity。辅助参考中的建档、发布、外部评审和工具安装不自动成为本次任务。

| 触发条件 | 读取与使用 |
|---|---|
| 新品牌、更新标识或配色字体体系 | [Brand Identity](https://github.com/fatihaydost/brand-identity-skill/blob/4639362602153ddeed49b593dd7f286bfa9627c2/skills/brand-identity/SKILL.md) 比较可辨识度、字形覆盖、对比度及小尺寸表现。已有规范时先复用。 |
| 全新布局、缺乏特色、层级混乱 | [Taste](https://github.com/Leonxlnx/taste-skill/blob/bada7b70eb0c0f0d59ebfeac5c3022d54646b0eb/skills/taste-skill/SKILL.md) 从真实素材选择构图、字体和留白，用中文长标题和业务数字校准。 |
| 手机网页、触摸与滑动 | [Mobile Native](https://github.com/emilkowalski/skills/blob/82d613b20ae1ef6e8c1951232d8f8edabf784f95/skills/mobile-native/SKILL.md) 处理移动 Web。[Gestures](https://github.com/emilkowalski/skills/blob/82d613b20ae1ef6e8c1951232d8f8edabf784f95/skills/gestures/SKILL.md) 处理拖动抢占、取消与回弹。原生组件优先使用宿主提供的手势。 |
| Apple 风格的直接操控 | [Apple Design](https://github.com/emilkowalski/skills/blob/82d613b20ae1ef6e8c1951232d8f8edabf784f95/skills/apple-design/SKILL.md) 提供手感与视觉参考。原生实现按平台指南，保留 Android 的返回方式和控件语义。 |
| 编辑式叙事、可展开证据、指针显影 | [Lucent](../lucent-inspired-web-design/SKILL.md) 选相关章节。局部特效不能抢走控件事件或成为唯一入口。 |
| 控件手感、按下、切换、弹层 | [Emil](https://github.com/emilkowalski/skills/blob/82d613b20ae1ef6e8c1951232d8f8edabf784f95/skills/emil-design-eng/SKILL.md) 处理即时反馈、退出和中断。多个元素协同时读 [Choreograph](https://github.com/emilkowalski/skills/blob/82d613b20ae1ef6e8c1951232d8f8edabf784f95/skills/choreograph/SKILL.md)。 |
| 找适合动的地方、审已有动效 | 前者用 [Find Animation Opportunities](https://github.com/emilkowalski/skills/blob/82d613b20ae1ef6e8c1951232d8f8edabf784f95/skills/find-animation-opportunities/SKILL.md) 只提建议。后者读 [Review Animations](https://github.com/emilkowalski/skills/blob/82d613b20ae1ef6e8c1951232d8f8edabf784f95/skills/review-animations/SKILL.md) 与其标准，检查快速反向操作和性能。 |
| 组件尺寸、结构拆解或解释动画 | [Dimensional Drawing](https://github.com/enesozturk/dimensional-drawing/blob/5c457437c8c83524308aad3b7443e81adcc13153/skills/dimensional-drawing/SKILL.md) 从真实界面测量。需要动画再接 [Motion](https://github.com/enesozturk/dimensional-drawing/blob/5c457437c8c83524308aad3b7443e81adcc13153/skills/dimensional-drawing-motion/SKILL.md)。 |
| 产品演示、游标走查、营销用示例 | [Stageshow](https://github.com/benjitaylor/skills/blob/299140fafd08df55a9c234e610c3f64af3f45531/stageshow/SKILL.md) 独立制作，沿用目标产品的外观。演示工具与业务依赖分开。 |
| 体验评审、无障碍或响应式检查 | 选用 [Impeccable](https://github.com/pbakaus/impeccable/blob/a6ee310ec2cd7dd51334d47a111dd25fc38ecdef/.agents/skills/impeccable/SKILL.md) 对应检查项。仅评审可直接参照 [审查要点](https://github.com/pbakaus/impeccable/blob/a6ee310ec2cd7dd51334d47a111dd25fc38ecdef/.agents/skills/impeccable/reference/audit.md)，不用会写入项目的命令。 |

## 验证交付

实现任务优先使用项目原有构建与测试。Web 在适用的桌面与手机宽度执行同一条关键路径。仅对 Web 使用 [本地检查脚本](scripts/check-layout.mjs)，用法见 [执行参考](references/local-tools.md)。小程序与 App 走各自的构建、平台工具和设备验证。每个端分别说明环境、验证动作、结果和未覆盖场景。工具缺失时继续完成可行的实现和静态检查。只做方案时列出待验证项。

- 对照目标检查主操作、长文本、缩放、意外溢出与遮挡。数据页核对筛选后的条数、单位和空结果。表格内部有意滚动与整页溢出分开判断。
- 按改动选测加载、失败重试、重复操作、焦点归位和减少动态效果。弹层另测矮屏、键盘弹起与底部安全区。验证失败后输入仍可恢复。用测试数据完成有副作用的路径，避免真实发送和提交。
- 找到问题时，开发任务修复后复跑触发它的步骤，评审任务只报告。最后检查变更范围，交付可打开的结果，简述设计取舍、验证证据和未覆盖场景。自动截图不能证明流程可用。
