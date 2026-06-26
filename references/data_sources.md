# 数据源与API解析备忘

## 天天基金净值API
- URL: `https://fundgz.1234567.com.cn/js/{code}.js`
- 返回格式: `jsonpgz({...});` — 不是纯JSON
- 解析方法: 用正则提取 `{...}` 块，不要字符串切片
```python
import re, json
text = resp.text.strip()
match = re.search(r'\{.*\}', text)
data = json.loads(match.group())
```

## 东方财富行业板块数据
- URL: `http://push2.eastmoney.com/api/qt/clist/get`
- 参数: `pn=1 pz=50 po=1 np=1 fid=f3 fields=f1,f2,f3,f4,f12,f13,f14`
- 返回: f14=行业名, f3=涨跌幅, f62=换手率
- 注意: 涨跌幅值需要除以100

## 东方财富涨跌停统计
- URL: `http://push2.eastmoney.com/api/qt/kamt.rtmin/get`
- 参数: `fields1=f1,f2,f3,f4,f5,f6 fields2=f51,f52,f53,f54,f55,f56`
- 返回字段: `sUpNum`(上涨家数), `sDownNum`(下跌家数), `sNoChangeNum`(平盘)
- 注意: 此接口有时返回502，需容错处理

## 全市场基金列表
- 来源: zhengxi-views skill 的 `references/all_funds/fund_list.json`
- 格式: 数组，每项为 `[代码, 名称, 类型, 拼音, ...]`
- 类型字段含"混合"/"股票"的为可分析对象

## 南水（GitHub镜像）
- 国内访问GitHub失败时使用: `https://ghproxy.net/https://github.com/...`
- 适用于 git clone 和 npx skills install

## Python 3.14 argparse 坑
- help 字符串中的 `%` 字符会导致 `ValueError`
- 解决方法: 避免在 help= 中使用 `%`，改用 `percent` 等文字

## 微信推送（itchat-uos）
- 安装: `pip install itchat-uos`
- 登录: `itchat.auto_login(hotReload=True)` — 自动恢复登录态
- 发消息: `itchat.send(msg, 'filehelper')` — 发送到文件传输助手
- 首次需手机扫码，之后热重载自动登录
- 需要注册消息回调防止超时: `@itchat.msg_register(TEXT)`
