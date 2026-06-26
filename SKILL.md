---
name: fund-advisor
description: >-
  智能基金投顾技能。基于郑希投资方法（景气度投资、ROE低位弹性、全球视野+中国比较优势），
  结合市场实时数据，为用户提供基金推荐、持仓管理、买卖信号提醒服务。
  触发场景：用户问"推荐基金"、"现在买什么"、"我的持仓怎么样"、"该卖了"、"市场热度"等。
  功能：(1) 根据市场热度+郑希方法推荐基金；(2) 管理用户持仓，记录买入卖出；
  (3) 市场过热/过冷时通过微信推送买卖信号；(4) 给基金打分评估。
  非投资建议，仅供研究学习。
version: 1.0
---

# 基金投顾 Skill

基于郑希投资框架的智能基金推荐与持仓管理系统。

## 核心能力

### 1. 市场热度分析 + 避险提醒
当用户说"分析市场"、"市场热度"、"有没有信号"时：
- 运行 `python "<本skill目录>/scripts/market_analyzer.py"`
- 抓取行业板块涨幅数据（腾讯财经API），判断过热/过冷
- 分析持仓基金净值及估算涨跌幅
- 匹配用户持仓基金对应板块，生成买卖信号
- 通过微信推送给用户

**阈值（可配置）：**
- 板块单日涨幅 > 2% → 过热信号，建议卖出/减仓
- 板块单日跌幅 > 1.5% → 过冷信号，建议买入/加仓

### 2. 基金推荐
当用户说"推荐基金"、"现在买什么"时：
- 使用 `scripts/recommend.py` 扫描全市场基金
- 基于郑希六维评分框架打分
- 返回 Top N 推荐，附带推荐理由

### 3. 持仓管理
当用户说"我买了XX"、"记录持仓"、"我的基金"时：
- 使用 `scripts/portfolio.py` 管理持仓
- 记录：基金代码、名称、买入日期、买入净值、持有份额、目标价/止盈止损、所属板块
- 支持添加、删除、查看持仓
- 支持标记定投基金（daily_invest: true + daily_amount）

### 4. 基金评分
- 使用郑希框架给任意基金打分
- 六维评分：景气方向(25)、ROE弹性(20)、全球视野(15)、流动性(10)、集中度(15)、业绩印证(15)
- 总分100分，评级：高度契合(80+)、较契合(60-79)、部分契合(40-59)、不契合(<40)

## 使用方法

### 分析市场热度
```
python "C:\Users\82087\AppData\Local\Python\pythoncore-3.14-64\python.exe" "<本skill目录>/scripts/market_analyzer.py"
```

### 推荐基金
```
python "<本skill目录>/scripts/recommend.py" recommend --top 5 --min-score 60
```

### 管理持仓
```
python "<本skill目录>/scripts/portfolio.py" list
python "<本skill目录>/scripts/portfolio.py" add --code 025208 --date 2026-06-26 --nav 3.2092
python "<本skill目录>/scripts/portfolio.py" remove --code 025208
```

### 给基金打分
```
python "<本skill目录>/scripts/recommend.py" score 025208
```

### 每日自动检查（含微信推送）
```
python "<本skill目录>/scripts/daily_check.py"
```

## 数据源
- **行业板块数据**：腾讯财经API（`qt.gtimg.cn`），用代表性个股的平均涨跌幅估算板块表现。个股映射见 `references/sector_mapping.md`。
- **基金净值/持仓**：天天基金公开API（`fundgz.1234567.com.cn/js/{code}.js`）
- **基金列表**：全市场约2.7万只基金（来自 zhengxi-views 的 `references/all_funds/fund_list.json`）
- **投资方法**：郑希公开观点（`references/method.md`）

## 数据源注意事项
- 腾讯板块API返回的涨跌幅是**基点**（1基点=0.01%），解析时必须除以100
- 东方财富API（`push2.eastmoney.com`）在VPN环境下常被阻断（502/ProxyError），已切换至腾讯财经数据源
- akshare 底层也是请求东方财富，同样会失败
- 如果腾讯API也超时，检查是否是网络代理问题，可尝试 `proxies=None` 参数
- **重要**：market_analyzer.py 中所有腾讯API请求必须加 `proxies=None` 参数，否则在代理环境下会超时卡死

## 微信接入
- 使用 `hermes gateway setup` → 选 12. Weixin/WeChat → 扫码登录
- 私信授权选 1（DM pairing approval），群聊选 1（禁用）
- 配置完成后运行 `hermes gateway` 启动网关
- 微信通过 iLink 协议接入（@im.bot 身份），不是个人微信账号
- 推送消息通过 Hermes Gateway 的对话机制发送，不需要单独的微信推送脚本

## 推送渠道配置
- **微信**：`hermes gateway setup` → 选 12. Weixin/WeChat → 扫码登录 → 私信授权选1 → 群聊选1 → `hermes gateway`
- **Discord Webhook**（推荐）：在 Discord 频道设置 → 集成 → Webhooks → 新建 Webhook → 复制 URL → 在 `~/.hermes/config.yaml` 中添加 `channels.discord.webhook_url: <webhook_url>` → `hermes gateway restart`
- **推送优先级**：Discord Webhook 优先（无频率限制），微信备用
- **Cron 推送注意**：Discord Webhook 推送使用 `deliver='local'`，由脚本内部调用 `requests.post()` 完成推送。不要使用 `deliver='origin'` 或 `deliver='all'`，因为 Discord 不是 Hermes 注册的消息平台。

## 微信推送注意事项
- iLink 微信接口有**发送频率限制**（rate limited），短时间内多次推送会被限流
- cronjob 推送失败常见错误：`iLink sendmessage rate limited: ret=-2`
- 解决：每天只推送一次，内容精简，两次推送间隔至少几分钟
- 如果推送失败，可让用户在对话中直接问"基金日报"来获取分析结果

## 脚本说明
- `scripts/portfolio.py` — 持仓管理（add/list/remove/check/set-threshold）
- `scripts/recommend.py` — 推荐引擎 + 基金打分（recommend/score）
- `scripts/market_analyzer.py` — 市场热度分析 + 信号检测（腾讯数据源）
- `scripts/daily_check.py` — 每日自动检查（市场+持仓+微信推送）
- `scripts/wechat_push.py` — 微信推送模块（需先通过 hermes gateway 完成接入）
- `references/sector_mapping.md` — 行业板块与代表个股映射表
- `references/wechat-iLink-rate-limit.md` — iLink 微信限流问题与 Discord 替代方案
- `references/discord-setup.md` — Discord 推送渠道配置步骤（Webhook 方式）
- `references/discord-webhook-guide.md` — Discord Webhook 配置与使用详解

## 注意事项
- 本技能提供的推荐和评分仅供参考，不构成投资建议
- 基金数据为季度快照，非实时
- 腾讯行业板块API返回的是**基点**（1基点=0.01%），解析时需除以100
- 东方财富API（`push2.eastmoney.com`）在VPN环境下可能被阻断，已切换至腾讯财经数据源
- 持仓录入通过 `config/portfolio.json` 管理
- 定投基金通过 `daily_invest: true` + `daily_amount` 字段标记