# Discord Webhook 推送指南

## 为什么用 Webhook 而不是 Bot Token

Hermes Gateway **不支持** Discord 作为原生消息平台。`gateway/platforms/` 目录下没有 `discord.py`，所以配置 `bot_token` 无效。

**唯一可行的推送方式：Discord Webhook。**

## 配置步骤

### 1. 创建 Webhook
1. 打开 Discord 服务器 → 右键点击目标频道（如 #常规）→ 频道设置⚙️
2. 左侧菜单选择 **集成** → **Webhooks**
3. 点击 **新建 Webhook**
4. 命名（如 "Hermes Agent"）
5. 复制 **Webhook URL**（格式：`https://discord.com/api/webhooks/<id>/<token>`）

### 2. 在 Hermes 配置中添加
编辑 `~/.hermes/config.yaml`，添加：
```yaml
channels:
  discord:
    webhook_url: https://discord.com/api/webhooks/<id>/<token>
```

### 3. 重启 Gateway
```bash
hermes gateway restart
```

## 在 cronjob 中使用

在 cronjob 的 prompt 中直接调用 Python 脚本推送：

```python
import requests

webhook_url = "https://discord.com/api/webhooks/<id>/<token>"
payload = {"content": "你的消息内容"}
requests.post(webhook_url, json=payload)
```

## 注意事项
- Webhook URL 是敏感信息，不要泄露
- Discord Webhook 无发送频率限制（相比微信 iLink 友好得多）
- 每次推送最多 2000 字符，超长需分段
- 可以自定义用户名和头像（在 payload 中添加 `username` 和 `avatar_url` 字段）