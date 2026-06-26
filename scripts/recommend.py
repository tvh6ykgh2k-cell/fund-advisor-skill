#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""基金推荐引擎 - 基于郑希投资方法"""

import json
import os
import sys
import argparse
import datetime
import requests

HERE = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(HERE)

def fetch_fund_list():
    """获取全市场基金列表"""
    fund_list_path = os.path.expanduser('~/.agents/skills/zhengxi-views/references/all_funds/fund_list.json')
    if os.path.exists(fund_list_path):
        with open(fund_list_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

def fetch_fund_detail(code):
    """获取基金详细信息"""
    nav_url = f"https://fundgz.1234567.com.cn/js/{code}.js"
    try:
        resp = requests.get(nav_url, timeout=10)
        if resp.status_code == 200:
            text = resp.text.strip()
            if text.startswith('jsonpgz('):
                # Extract JSON object using regex
                idx_open = text.index('{')
                idx_close = text.rindex('}')
                json_str = text[idx_open:idx_close+1]
                return json.loads(json_str)
    except Exception:
        pass
    return None

def fetch_fund_history(code, days=60):
    """获取基金历史净值"""
    url = f"https://api.fund.eastmoney.com/f10/lsjz?fundCode={code}&pageIndex=1&pageSize={days}"
    headers = {'Referer': 'https://fundf10.eastmoney.com/', 'User-Agent': 'Mozilla/5.0'}
    try:
        resp = requests.get(url, headers=headers, timeout=10)
        data = resp.json()
        return data.get('Data', {}).get('LSJZList', [])
    except:
        return []

def score_fund(code, name=""):
    """给基金打分（郑希框架）"""
    detail = fetch_fund_detail(code)
    if not detail:
        return {"code": code, "name": name, "error": "无法获取基金数据"}
    
    name = detail.get('name', name)
    dwjz = float(detail.get('dwjz', 0))
    
    # 获取历史净值计算收益
    history = fetch_fund_history(code, days=60)
    
    scores = {}
    reasons = {}
    
    # 1. 景气方向 (25分) - 需要分析持仓，这里简化处理
    # 实际应该分析前十大重仓股的行业
    scores["景气方向"] = 15  # 默认中等
    reasons["景气方向"] = "需要分析持仓行业（简化版：默认中等）"
    
    # 2. ROE弹性 (20分)
    scores["ROE弹性"] = 12
    reasons["ROE弹性"] = "需要个股ROE数据（简化版：默认中等）"
    
    # 3. 全球视野 (15分)
    scores["全球视野"] = 10
    reasons["全球视野"] = "需要分析投资方向（简化版：默认中等）"
    
    # 4. 流动性 (10分)
    scores["流动性"] = 8
    reasons["流动性"] = "需要成交量数据（简化版：默认良好）"
    
    # 5. 集中度 (15分)
    scores["集中度"] = 10
    reasons["集中度"] = "需要持仓集中度数据（简化版：默认中等）"
    
    # 6. 业绩印证 (15分) - 基于历史净值计算
    total_score = sum(scores.values())
    
    # 计算近期收益
    if history and len(history) >= 2:
        latest = float(history[0]['DWJZ']) if 'DWJZ' in history[0] else dwjz
        oldest = float(history[-1]['DWJZ']) if 'DWJZ' in history[-1] else 0
        if oldest > 0:
            recent_return = (latest - oldest) / oldest * 100
            scores["业绩印证"] = min(15, max(0, 7 + recent_return / 10))
            reasons["业绩印证"] = f"近{len(history)}日收益 {recent_return:+.2f}%"
    
    total_score = sum(scores.values())
    
    # 评级
    if total_score >= 80:
        rating = "高度契合"
    elif total_score >= 60:
        rating = "较契合"
    elif total_score >= 40:
        rating = "部分契合"
    else:
        rating = "不契合"
    
    return {
        "code": code,
        "name": name,
        "dwjz": dwjz,
        "scores": scores,
        "reasons": reasons,
        "total": round(total_score, 1),
        "rating": rating,
    }

def recommend(top_n=5, min_score=50):
    """推荐基金"""
    # 获取基金列表
    fund_list = fetch_fund_list()
    if not fund_list:
        print("无法获取基金列表，请先安装 zhengxi-views skill 的 fund_list.json")
        return []
    
    # 筛选混合型和股票型（排除纯债、货币基金）
    candidates = []
    for f in fund_list:
        if isinstance(f, dict):
            fund_type = f.get('type', '')
            if '混合' in fund_type or '股票' in fund_type:
                candidates.append(f)
        elif isinstance(f, list) and len(f) >= 3:
            # 列表格式: [code, name, type, ...]
            fund_type = f[2] if len(f) > 2 else ''
            if '混合' in fund_type or '股票' in fund_type:
                candidates.append({"code": f[0], "name": f[1], "type": fund_type})
    
    print(f"候选基金数量: {len(candidates)}")
    
    # 采样打分（全量打分太慢，采样前N个）
    sample_size = min(200, len(candidates))
    sampled = candidates[:sample_size]
    
    results = []
    for i, fund in enumerate(sampled):
        code = fund.get('code', fund[0] if isinstance(fund, list) else '')
        name = fund.get('name', fund[1] if isinstance(fund, list) else '')
        
        if not code:
            continue
            
        result = score_fund(code, name)
        if "error" not in result and result.get("total", 0) >= min_score:
            results.append(result)
        
        if (i + 1) % 50 == 0:
            print(f"已处理 {i+1}/{sample_size}...")
    
    # 按总分排序
    results.sort(key=lambda x: x.get("total", 0), reverse=True)
    
    return results[:top_n]

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="基金推荐引擎")
    sub = parser.add_subparsers(dest="command")
    
    # recommend
    rec_p = sub.add_parser("recommend", help="推荐基金")
    rec_p.add_argument("--top", type=int, default=5, help="返回数量")
    rec_p.add_argument("--min-score", type=float, default=50, help="最低分数")
    
    # score
    sc_p = sub.add_parser("score", help="给基金打分")
    sc_p.add_argument("code", help="基金代码")
    
    args = parser.parse_args()
    
    if args.command == "recommend":
        results = recommend(args.top, args.min_score)
        if results:
            print(f"\n推荐 Top {len(results)} 基金:")
            print("=" * 80)
            for i, r in enumerate(results, 1):
                print(f"{i}. {r['code']} {r['name']}")
                print(f"   净值: {r.get('dwjz', 'N/A')}")
                print(f"   总分: {r['total']}/100 ({r['rating']})")
                print(f"   评分:")
                for k, v in r.get('scores', {}).items():
                    print(f"     {k}: {v}")
                print(f"   理由: {r.get('reasons', {})}")
                print()
        else:
            print("未找到符合条件的基金")
    
    elif args.command == "score":
        result = score_fund(args.code)
        if "error" in result:
            print(f"错误: {result['error']}")
        else:
            print(f"{result['code']} {result['name']}")
            print(f"总分: {result['total']}/100 ({result['rating']})")
            for k, v in result.get('scores', {}).items():
                print(f"  {k}: {v}")
            for k, v in result.get('reasons', {}).items():
                print(f"  [{k}] {v}")
    
    else:
        parser.print_help()
