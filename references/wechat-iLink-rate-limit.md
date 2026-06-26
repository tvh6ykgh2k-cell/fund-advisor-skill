# iLink 微信推送限流问题

## 现象
cronjob 推送微信消息时报错：`delivery error: Weixin send failed: iLink sendmessage rate limited: ret=-2 errcode=None errmsg=rate limited`

## 原因
iLink 协议（@im.bot 身份）有严格的发送频率限制，短时间内多次推送会被限流。

## 解决方案
1. **首选 Discord** — 无频率限制，配置简单
2. **微信每天只推一次** — 内容精简，避免长消息
3. **推送间隔** — 两次推送至少间隔几分钟
4. **降级方案** — 用户主动问"基金日报"时直接回复

## 配置 Discord 替代
在 `~/.hermes/config.yaml` 中添加：
```yaml
channels:
  discord:
    bot_token: <your-bot-token>
```
然后 `hermes gateway restart`。
