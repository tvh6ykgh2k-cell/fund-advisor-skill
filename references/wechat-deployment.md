# 微信推送部署备忘（Windows 环境）

## 关键问题

### 多 Python 解释器
用户机器上有三个 Python：
- `C:\Users\82087\AppData\Local\Python\pythoncore-3.14-64\python.exe` — 独立安装
- `F:\Python\python.exe` — 在 PATH 中（cmd 默认用这个）
- `E:\hermes-agent\venv\Scripts\python.exe` — Hermes venv

**pip install 默认装到 Hermes venv**，但用户在 cmd 里运行脚本用的是 PATH 中的 Python。
→ 必须用完整路径安装: `<python_path> -m pip install itchat-uos`

### itchat-uos 兼容性
- `auto_login()` 不支持 `storageRoot` 参数（会 TypeError）
- QR 码在终端输出会乱码（UTF-8 二进制）
- subprocess 中 auto_login 阻塞，无法在 execute_code 中完成
- **正确流程**: 用户自己在 cmd 中运行 `python login_standalone.py`，扫码

### 持久化
- itchat 使用 `hotReload=True` 后会在当前工作目录生成 `itchat.pkl`
- 首次必须扫码，之后自动恢复登录（除非手动退出微信）

## 安装步骤（一次性）
```
cd %USERPROFILE%\.hermes\skills\fund-advisor\config
C:\Users\82087\AppData\Local\Python\pythoncore-3.14-64\python.exe -m pip install itchat-uos qrcode[pil] -i https://pypi.tuna.tsinghua.edu.cn/simple
C:\Users\82087\AppData\Local\Python\pythoncore-3.14-64\python.exe login_standalone.py
```

## 后续使用
扫码登录后，itchat.pkl 会持久化。之后运行 market_analyzer.py 时自动登录并推送消息，无需重复扫码。
