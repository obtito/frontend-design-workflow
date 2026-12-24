# 微信小程序

## 先确认宿主和源码

- 核对 project.config.json 的 miniprogramRoot、app.json 的页面、分包与 tabBar、页面 JSON、基础库和渲染方式。参考相邻页面、公共组件和主题。原生使用 WXML、WXSS、JS 或 TS 与 JSON。Taro、uni-app 先确认微信目标、源码目录和编译脚本，修改源组件及源配置。产物目录只用于检查。
- 设计时先画清入口、主操作、返回目标和中断恢复。微信内网页、其他平台小程序和微信小程序分别处理。发现其他小程序宿主时沿用该宿主 API，不能直接套 wx 接口。
- 对照[微信小程序设计指南](https://developers.weixin.qq.com/miniprogram/design/)和项目实际组件，延续微信的导航、弹窗和授权习惯。品牌个性优先放在内容、颜色和图像上。

## 页面与系统控件

优先使用系统导航。已有自定义导航时，通过 [wx.getWindowInfo](https://developers.weixin.qq.com/miniprogram/dev/api/base/system/wx.getWindowInfo.html) 及 [wx.getMenuButtonBoundingClientRect](https://developers.weixin.qq.com/miniprogram/dev/api/ui/menu/wx.getMenuButtonBoundingClientRect.html) 取得实际窗口和右上角胶囊范围。按同一坐标系处理状态栏、标题、返回按钮和胶囊。长标题须留出两侧空间，顶栏截断时在正文提供完整名称。API 不可用或数值异常时遵循项目兼容策略，别把某台设备的顶部高度写成常量。

WXSS 中 rpx 随窗口宽度变化。API 返回的 px 不要直接当 rpx。底部安全区和键盘抬升要避免重复计算，关注原生 tabBar 与自定义底栏的区别。固定操作栏应给末条数据留足可滚动空间。混用 map、video、canvas 和弹层时，在项目实际渲染方式下核对遮盖与触摸穿透。

## 状态和路由

| 情况 | 处理方式 | 验收反例 |
| --- | --- | --- |
| 列表进详情 | 普通详情用项目已有的入栈导航，返回恢复筛选、滚动和刚修改的条目 | 返回后列表跳到顶部或重复插入 |
| 分享或扫码直达 | 校验路由参数，独立加载所需数据，处理无效、过期、无权限和空栈。无上一页时给可用的首页或列表入口 | 只调 navigateBack 导致用户被困在详情 |
| 底部标签切换 | 已注册 tabBar 目的地使用 switchTab，参数通过项目状态或目标页刷新处理。普通页面按路由栈选择 navigateTo、redirectTo 等 | 向 tabBar 页面使用普通入栈，或指望 switchTab URL 携带查询参数 |
| 切后台再回来 | 区分 onLoad 初始化和 onShow 恢复，刷新易失数据，取消过期响应。清理定时器及监听，保留草稿 | 每次 onShow 都重新提交或弹出授权 |
| 手机输入 | 检查 input 的 adjust-position、cursor-spacing 和键盘高度事件已有处理，选择一套避让方式。处理拼音、粘贴、取消、失焦与重新聚焦 | 自动顶起和自定义位移叠加，操作栏跳两次 |
| 权限或网络失败 | 解释用途，再响应用户动作调用能力。拒绝时给手动替代与可选设置路径。明确区分失败和结果未知 | 反复请求或把超时当成功 |

分享前核对页面路径与最少必要参数，避免暴露个人信息或把链接参数当成授权。读屏下核对操作名称、选中状态、错误提示和顺序。长按、滑动删除和自绘图表需要可见的等效入口。

## 验收路径

1. 实现任务检查配置路径、分包、组件注册、事件绑定、数据更新和页面生命周期。按项目已有脚本构建微信目标。只规划时把下列验证列为待测。
2. 在微信开发者工具中打开正确工程根目录，检查编译错误，分别从列表、分享链接及无效参数启动。覆盖长标题、小屏、授权拒绝、切后台、接口失败、重试和回退。使用测试数据或模拟服务。
3. 有可用测试设备时在 iOS 和 Android 微信分别核对胶囊、输入法、滚动、原生组件覆盖、读屏与安全区。仅做了工具预览时标明平台和缺口。测试不需要发布、上传体验版或发送真实分享。

查阅[页面路由](https://developers.weixin.qq.com/miniprogram/dev/framework/app-service/route.html)、[页面生命周期](https://developers.weixin.qq.com/miniprogram/dev/reference/api/Page.html)、[输入框](https://developers.weixin.qq.com/miniprogram/dev/component/input.html)、[授权](https://developers.weixin.qq.com/miniprogram/dev/framework/open-ability/authorize.html)和[官方类型声明](https://github.com/wechat-miniprogram/api-typings)。按项目目标基础库复核能力。
