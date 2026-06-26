# Windows 微信机器人排查备忘

## 环境
- Windows 11 + Hermes Agent (bash/MSYS shell)
- 微信：个人微信，推送目标是文件传输助手
- 库：itchat-uos

## 核心问题：二维码在 bash 终端无法显示
itchat 的 `enableCmdQR=2` 在 Windows bash (git-bash/MSYS) 下输出的二维码会乱码，导致无法扫码。

**解决方案：**
1. 在 Windows 原生 cmd 或 PowerShell 中运行登录脚本
2. 或使用 `qrCallback` 自定义回调，将二维码保存为 PNG 文件后用浏览器打开
3. 登录成功后 `hotReload=True` 会持久化 cookie 到 `config/itchat.pkl`，后续无需再扫码

## 常用命令
```
# 登录（Windows cmd）
cd %USERPROFILE%\.hermes\skills\fund-advisor\config
python login_standalone.py

# 测试推送
python login_standalone.py  # 登录后自动发测试消息到文件传输助手
```

## 常见问题
- `itchat.pkl` 不存在 → 从未成功登录过，需要先扫码
- 登录成功后进程卡住 → 正常，需要 Ctrl+C 退出（cookie 已保存）
- 推送失败但登录成功 → 检查 storageRoot 路径是否正确
- 网络超时 → 微信服务器可能不稳定，重试即可
