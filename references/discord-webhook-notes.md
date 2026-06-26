# Discord Webhook 推送实战笔记

## 关键发现

### 1. Discord Bot Token 不能用于 Gateway 推送
Hermes Gateway 的 `gateway/platforms/` 目录下没有 `discord.py` 平台适配器。配置 `channels.discord.bot_token` 无效，gateway 启动时不会加载 Discord。

### 2. 唯一可行方案：Webhook
Webhook 是单向推送，不需要长连接，配置简单：
1. Discord 频道设置 → 集成 → Webhooks → 新建
2. 复制 URL 到 `config.yaml`
3. 重启 gateway
4. 脚本内用 `requests.post()` 发送

### 3. Cron 任务推送模式
```python
import requests
webhook_url = "https://discord.com/api/webhooks/..."
payload = {"content": "消息内容"}
requests.post(webhook_url, json=payload)
# 返回 204 = 成功
```
Cron 任务必须设置 `deliver='local'`，因为 Discord 不是 Hermes 注册平台，`deliver='origin'` 无法投递。

### 4. 双向聊天不可行
Discord 只能收推送，不能收消息。双向对话需通过当前会话（CLI/微信）进行。

## 相关配置
- config.yaml 路径: `~/.hermes/config.yaml`
- Gateway 重启: `hermes gateway restart`
- 测试发送: Python `requests.post(webhook_url, json={"content": "test"})`