# iOS、Android 与跨端 App

确认目标系统、最低版本、现有 UI 框架、导航、设计变量和测试入口。新增界面复用项目的列表、导航、表单、弹窗与状态管理。局部修复限定到相关视图和必要状态。对现有 UIKit、Views 或旧版 Material 项目，适配当前组件即可，不因本次设计引入整套迁移。

## iOS

- 采用 [Apple HIG 布局](https://developer.apple.com/design/human-interface-guidelines/layout) 和原有系统控件。SwiftUI 使用适配部署版本的导航栈、表单、列表或 sheet，UIKit 遵循现有导航控制器和展示方式。标签表示稳定的同级目的地。保留系统返回，验证交互式返回中途取消。未保存内容要有可恢复路径。
- 让背景按需延伸，正文和控件避让系统遮挡。固定栏检查底部 Home 指示区、sheet 高度、横向紧凑空间和键盘。SwiftUI 检查滚动容器、safeAreaInset 和焦点的关系，避免给整个表单忽略键盘安全区。UIKit 可按版本用 [keyboardLayoutGuide](https://developer.apple.com/documentation/uikit/uiview/keyboardlayoutguide) 与安全区约束。
- 常用控件优先采用约 44 × 44 pt 或更大的可点击范围。测实际命中区，别用图标尺寸代替。动态字体用语义文本样式。文字放大时将并排标签和金额改为纵排，允许按钮换行。浅深色用语义颜色。为图标按钮、开关、错误和进度提供清晰的 VoiceOver 读法，测试朗读顺序、焦点恢复与减少动态效果。参阅 [Apple 无障碍设计](https://developer.apple.com/design/human-interface-guidelines/accessibility)。
- 检查现有 scheme、workspace 或 project、测试目标与可用模拟器。按工程选用 Xcode 或 xcodebuild 执行已有构建与 UI 测试。可用 `xcrun simctl list devices available` 查看设备。小屏、大号辅助字体、深色和取消返回是优先场景。Swift 编译器存在不能代替 iOS SDK。

## Android

- 参考 [Material 3](https://developer.android.com/develop/ui/compose/designsystems/material3)。Compose 优先沿用现有 Material 主题、Scaffold 和导航组件，Views 延续现有布局与 Material 控件。依据可用窗口宽度安排底部导航、导航轨、列表与详情，不按设备名称决定。分屏、折叠或旋转时保留选择与滚动。
- 交互区域以至少 48 × 48 dp 为目标，文字用可缩放 sp。小图标扩大命中区但避免相邻区域重叠。TalkBack 应能区分名称、角色、值和状态。测试字体放大、显示大小、长标题和高对比场景。见 [Android 可访问性](https://developer.android.com/develop/ui/compose/accessibility/api-defaults)。
- 端到端布局下分别处理系统栏、挖孔、手势区和输入法。检查 Scaffold 的内边距是否已由子容器消耗，避免再重复叠加。Compose 对照 [WindowInsets 和 imePadding](https://developer.android.com/develop/ui/compose/system/insets-ui)，Views 核对相应 insets 监听和窗口配置。最后一个字段和操作应可达。
- 保留系统返回和项目导航栈，区分上一级与系统返回。检查键盘、浮层、详情各自的返回行为与[预测性返回](https://developer.android.com/develop/ui/compose/system/predictive-back)的预览、取消、完成。不要全局吞掉返回事件。
- 根据现有 Gradle wrapper、模块和构建变体选择本地测试、构建或设备测试。先确认 SDK 与 `adb devices` 所示测试设备。区分 JVM 测试、APK 构建与 [Compose 设备测试](https://developer.android.com/develop/ui/compose/testing)。分开记录三键导航、手势导航、深色、键盘和恢复路径。

## React Native、Expo、Flutter

| 工程 | 沿用的实现 | 分端验证 |
| --- | --- | --- |
| React Native / Expo | 项目现有导航、可访问性属性、安全区提供者、虚拟列表和键盘处理。检查软键盘调整与避让容器是否叠加。只修单端时先找页面级解法，谨慎评估修改全局窗口配置的影响。 | 按目标分别构建或运行。只跑 Web 或 JS 测试不能覆盖原生模块、返回手势和读屏。 |
| Flutter | 复用现有 Theme、路由、SafeArea、MediaQuery、Scaffold 和 Semantics。检查 viewInsets 与页面缩放，避免双倍避让。 | 在项目支持时运行 flutter analyze、flutter test，再对实际目标运行集成测试。区分 Widget 测试与设备结果。 |
| 内嵌 WebView | 识别容器和页面的职责。原生导航、安全区、键盘、返回与 Web 历史只由相应层处理。 | 分开验证网页内容和宿主桥接，检查键盘弹出、外部返回、深链和恢复。 |

可在已安装的 impeccable/reference 目录按需读 ios.md、android.md、adapt.native.md 或 audit.native.md 的相关检查项。只评审时不执行写入报告的操作。Mobile Native 和 Apple Design 的网页技巧只参考交互意图。原生端使用系统单位、原生控件和对应平台的验证方式。

## 建议交付形式

只出方案时描述页面关系、原生控件、交互状态、错误恢复与无障碍行为。实现时给出实际变更和每个目标的证据。例子是“Android，Compose 本地构建通过。未连接设备，待验证返回手势取消、输入法和 TalkBack”。没有本地构建结果时不要照抄该结论。
