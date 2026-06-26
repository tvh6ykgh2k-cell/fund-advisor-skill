# Discord 推送渠道配置

## 配置步骤

### 1. 在 Discord 开发者门户创建 Bot
1. 打开 https://discord.com/developers/applications
2. 创建 Application（或选用已有的）
3. 左侧菜单 → **Bot** → 复制 **Token**（格式类似 `MTUy...`）

### 2. 邀请 Bot 到服务器
1. 在开发者门户 → **OAuth2** → **URL Generator**
2. Scopes 勾选 **bot**
3. Bot Permissions 勾选 **Send Messages**
4. 复制生成的链接，浏览器打开，选择目标服务器授权

### 3. 在 Hermes 配置文件中添加 Bot Token
编辑 `~/.hermes/config.yaml`，添加：
```yaml
channels:
  discord:
    bot_token: <你的bot_token>
```

### 4. 重启 Gateway
```bash
hermes gateway restart
```

## 验证配置
```bash
hermes send --list
```
应列出可用的 Discord 频道。

## 发送测试消息
```bash
hermes send --to discord:#频道名 "测试消息"
```

## 注意事项
- Bot Token 是敏感信息，不要泄露
- 首次配置后需要 `hermes gateway restart` 才能生效
- 频道格式：`#频道名`（中文频道名直接写中文名）
- 如果 `hermes send --list` 显示"No messaging platforms configured"，检查 config.yaml 格式是否正确