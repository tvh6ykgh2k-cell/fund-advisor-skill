# Hermes Gateway 微信接入指南

## 配置步骤

1. 运行 `hermes gateway setup`
2. 在平台列表中选择 **12. Weixin / WeChat**
3. 私信授权选 **1**（DM pairing approval，推荐）
4. 群聊处理选 **1**（禁用群聊，推荐）
5. 配置完成后，终端输出一个本地链接
6. 用浏览器打开该链接，用微信扫描二维码
7. 手机上点击确认登录
8. 浏览器页面跳转成功后，运行 `hermes gateway` 启动网关

## 常见问题

### 扫码后一直循环
- 每次运行 `hermes gateway setup` 都会重新扫码
- 配置完成后只需运行 `hermes gateway`（不是 setup）
- 如果 gateway 已在运行，不要再次运行 setup

### Gateway 已安装但仍报错
- 安装向导会自动创建 Windows 计划任务 `Hermes_Gateway`
- 如果手动运行 `hermes gateway run` 报 "already running"，说明 gateway 已在运行
- 用 `hermes gateway status` 检查状态

### 微信身份说明
- iLink 协议接入的是 bot 身份（@im.bot），不是个人微信账号
- 普通微信群通常无法邀请 @im.bot 身份
- 群聊事件可能不会传递给大多数 bot 账号
- 主要工作渠道是私信（DM）

### 插件加载失败
- 可能出现 `Failed to load plugin 'nous': No module named 'hermes_cli.dashboard_auth'`
- 这只是 dashboard 认证插件，不影响微信功能，可以忽略

## 推送机制
- 配置完成后，消息推送通过 Hermes Gateway 的对话机制自动完成
- 不需要额外的微信推送脚本
- 基金投顾技能的 cronjob 会自动通过 gateway 推送分析结果