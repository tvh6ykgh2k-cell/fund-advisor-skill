# 基金数据 API 备忘

## 天天基金净值 API
- URL: `https://fundgz.1234567.com.cn/js/{fundcode}.js`
- 返回格式: `jsonpgz({...});`
- **解析方法:** 用 `text.index('{')` 和 `text.rindex('}')` 提取 JSON 对象
- **不要用** `text[10:-1]` 切片（会截断内容）

```python
import re, json
resp = requests.get(f"https://fundgz.1234567.com.cn/js/{code}.js")
match = re.search(r'\{.*\}', resp.text)
data = json.loads(match.group())
```

## 东方财富行业板块 API
- URL: `http://push2.eastmoney.com/api/qt/clist/get`
- 参数: `fid=f3` (按涨跌幅排序), `po=1` (降序)
- 返回: `{"data":{"diff":[{"f14":"行业名","f3":涨跌幅,"f62":"成交额"}]}}`

## 全市场基金列表
- 来源: zhengxi-views 的 `references/all_funds/fund_list.json`
- 格式: JSON 数组，每项包含代码/名称/类型/拼音
- 约 2.7 万只基金

## 东方财富基金历史净值
- URL: `https://api.fund.eastmoney.com/f10/lsjz`
- 参数: `fundCode={代码}&pageIndex=1&pageSize=30`
- Headers 需要 `Referer: https://fundf10.eastmoney.com/`
