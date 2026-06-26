#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""市场热度分析引擎 - 简化版（仅使用腾讯数据）"""

import json
import os
import sys
import datetime
import requests
import re

HERE = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(HERE)
CONFIG_DIR = os.path.join(BASE_DIR, 'config')
CACHE_DIR = os.path.join(CONFIG_DIR, 'cache')

# 阈值配置
THRESHOLDS = {
    "sector_overheat_pct": 2.0,
    "sector_cool_pct": -1.5,
}

# 行业映射 - 从配置文件动态加载
def load_sector_map():
    config_path = os.path.join(CONFIG_DIR, 'portfolio.json')
    if os.path.exists(config_path):
        with open(config_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data.get('sector_map', {})
    return {}

SECTOR_MAP = load_sector_map()

def fetch_sector_data():
    """获取行业板块数据（通过腾讯财经API，用个股代表板块）"""
    sectors = []
    stock_representatives = {
        "半导体": ["sh688981", "sh603501"],
        "电子": ["sz002475", "sz002241"],
        "计算机": ["sh600588", "sh688111"],
        "通信": ["sz000063"],
        "新能源": ["sz300750"],
        "医药": ["sh600276"],
        "消费": ["sh600519", "sz000858"],
        "金融": ["sh600036", "sh601318"],
    }
    
    for sector, stocks in stock_representatives.items():
        total_change = 0
        count = 0
        for stock in stocks:
            url = f"http://qt.gtimg.cn/q={stock}"
            try:
                resp = requests.get(url, timeout=3)
                resp.encoding = 'gbk'
                parts = resp.text.split('~')
                if len(parts) > 31 and parts[31]:
                    change = float(parts[31])
                    total_change += change
                    count += 1
            except:
                pass
        if count > 0:
            sectors.append({
                "name": sector,
                "change_pct": total_change / count / 100,
            })
    return sectors

def fetch_fund_nav(code):
    """获取基金净值"""
    try:
        url = f"https://fundgz.1234567.com.cn/js/{code}.js"
        resp = requests.get(url, timeout=5)
        text = resp.text.strip()
        match = re.search(r'\{.*\}', text)
        if match:
            data = json.loads(match.group())
            return {
                "name": data.get("name", ""),
                "nav": float(data.get("dwjz", 0)),
                "estimate": float(data.get("gsz", 0)) if data.get("gsz") else 0,
                "estimate_pct": float(data.get("gzzzl", 0)) / 100 if data.get("gzzzl") else 0,
                "date": data.get("jzrq", ""),
                "time": data.get("gztime", ""),
            }
    except:
        pass
    return None

def analyze():
    """主分析流程"""
    print(f"=== 市场热度分析 [{datetime.date.today()}] ===")
    
    # 1. 获取行业板块数据
    sectors = fetch_sector_data()
    print(f"\n行业板块数据: {len(sectors)} 个")
    for s in sectors:
        pct = s["change_pct"]
        icon = "🔴" if pct > 0 else "🟢" if pct < 0 else "⚪"
        print(f"  {icon} {s['name']}: {pct*100:.2f}%")
    
    # 2. 检查持仓基金
    print("\n=== 持仓基金状态 ===")
    holdings = {}
    for code, info in SECTOR_MAP.items():
        fund_data = fetch_fund_nav(code)
        if fund_data:
            holdings[code] = fund_data
            print(f"  {code} {fund_data['name']}:")
            print(f"    净值: {fund_data['nav']} ({fund_data['date']})")
            print(f"    估算: {fund_data['estimate']} ({fund_data['estimate_pct']*100:.2f}%)")
    
    # 3. 信号判断
    print("\n=== 信号判断 ===")
    signals = []
    
    for sector in sectors:
        pct = sector["change_pct"]
        if pct > THRESHOLDS["sector_overheat_pct"]:
            signals.append({
                "type": "过热",
                "sector": sector["name"],
                "pct": pct,
                "action": "建议关注减仓",
            })
        elif pct < THRESHOLDS["sector_cool_pct"]:
            signals.append({
                "type": "过冷",
                "sector": sector["name"],
                "pct": pct,
                "action": "建议关注加仓",
            })
    
    if signals:
        print("")
        print(f"⚠️ 发现 {len(signals)} 个避险信号:")
        for sig in signals:
            if sig['type'] == "过热":
                pct_str = f"{sig['pct']*100:.2f}%"
                print(f"  🔴 卖出信号: {sig['sector']} +{pct_str}")
                print(f"     建议: 考虑减仓/止盈")
            else:
                pct_str = f"{sig['pct']*100:.2f}%"
                print(f"  🟢 买入信号: {sig['sector']} {pct_str}")
                print(f"     建议: 考虑加仓/抄底")
    else:
        print("")
        print("✅ 暂无避险信号，持仓正常")
    
    return holdings, signals

if __name__ == "__main__":
    analyze()
