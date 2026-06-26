#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""基金持仓管理脚本"""

import json
import os
import sys
import argparse
import datetime
import requests

HERE = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(HERE)
CONFIG_DIR = os.path.join(BASE_DIR, 'config')
PORTFOLIO_FILE = os.path.join(CONFIG_DIR, 'portfolio.json')

DEFAULT_THRESHOLD = 5.0  # 涨跌幅阈值 %

def load_portfolio():
    """加载持仓数据"""
    if os.path.exists(PORTFOLIO_FILE):
        with open(PORTFOLIO_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"threshold": DEFAULT_THRESHOLD, "holdings": {}}

def save_portfolio(data):
    """保存持仓数据"""
    os.makedirs(CONFIG_DIR, exist_ok=True)
    with open(PORTFOLIO_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def fetch_fund_nav(code):
    """获取基金最新净值"""
    url = f"https://fundgz.1234567.com.cn/js/{code}.js"
    try:
        resp = requests.get(url, timeout=10)
        if resp.status_code == 200:
            # 解析 jsonpgz({...}) 格式
            import re
            text = resp.text.strip()
            if text.startswith('jsonpgz('):
                match = re.search(r'\{.*\}', text)
                if match:
                    return json.loads(match.group())
    except:
        pass
    return None

def fetch_fund_history(code, days=30):
    """获取基金历史净值"""
    url = f"https://api.fund.eastmoney.com/f10/lsjz?fundCode={code}&pageIndex=1&pageSize={days}"
    headers = {
        'Referer': 'https://fundf10.eastmoney.com/',
        'User-Agent': 'Mozilla/5.0'
    }
    try:
        resp = requests.get(url, headers=headers, timeout=10)
        data = resp.json()
        return data.get('Data', {}).get('LSJZList', [])
    except:
        return []

def add_holding(code, name="", buy_date="", buy_nav=0, shares=0, target_price=0, stop_loss=0):
    """添加持仓"""
    data = load_portfolio()
    
    # 如果没提供名称，尝试获取
    if not name:
        nav_data = fetch_fund_nav(code)
        if nav_data:
            name = nav_data.get('name', '')
    
    # 获取最新净值
    latest_nav = buy_nav
    if nav_data := fetch_fund_nav(code):
        latest_nav = float(nav_data.get('dwjz', 0))
    
    holding = {
        "code": code,
        "name": name,
        "buy_date": buy_date or datetime.date.today().isoformat(),
        "buy_nav": buy_nav or latest_nav,
        "shares": shares,
        "latest_nav": latest_nav,
        "target_price": target_price,
        "stop_loss": stop_loss,
    }
    
    data["holdings"][code] = holding
    save_portfolio(data)
    print(f"已添加持仓: {code} {name} (买入净值: {buy_nav or latest_nav})")
    return holding

def remove_holding(code):
    """移除持仓"""
    data = load_portfolio()
    if code in data["holdings"]:
        name = data["holdings"][code].get("name", code)
        del data["holdings"][code]
        save_portfolio(data)
        print(f"已移除持仓: {code} {name}")
    else:
        print(f"未找到持仓: {code}")

def list_holdings():
    """列出所有持仓"""
    data = load_portfolio()
    holdings = data.get("holdings", {})
    threshold = data.get("threshold", DEFAULT_THRESHOLD)
    
    if not holdings:
        print("暂无持仓。使用 'add' 命令添加。")
        return
    
    print(f"持仓列表 (涨跌阈值: ±{threshold}%):")
    print("-" * 80)
    
    for code, h in holdings.items():
        latest = float(h.get("latest_nav", 0))
        buy = float(h.get("buy_nav", 0))
        
        # 获取最新净值（实时更新）
        nav_data = fetch_fund_nav(code)
        if nav_data:
            latest = float(nav_data.get("dwjz", latest))
            h["latest_nav"] = latest
        
        change_pct = ((latest - buy) / buy * 100) if buy > 0 else 0
        
        status = ""
        if abs(change_pct) >= threshold:
            status = " ⚠️ 超过阈值!"
        if h.get("target_price") and latest >= h["target_price"]:
            status += " 🎯 达到目标价!"
        if h.get("stop_loss") and latest <= h["stop_loss"]:
            status += " 🛑 触及止损!"
            
        print(f"  {code} {h.get('name', '')}")
        print(f"    买入: {buy:.4f} | 最新: {latest:.4f} | 涨跌: {change_pct:+.2f}%{status}")
        print(f"    日期: {h.get('buy_date', '')} | 目标: {h.get('target_price', '未设')} | 止损: {h.get('stop_loss', '未设')}")
        print()
    
    save_portfolio(data)  # 更新最新净值

def check_alerts():
    """检查提醒"""
    data = load_portfolio()
    holdings = data.get("holdings", {})
    threshold = data.get("threshold", DEFAULT_THRESHOLD)
    alerts = []
    
    for code, h in holdings.items():
        latest = float(h.get("latest_nav", 0))
        buy = float(h.get("buy_nav", 0))
        change_pct = ((latest - buy) / buy * 100) if buy > 0 else 0
        
        # 更新最新净值
        nav_data = fetch_fund_nav(code)
        if nav_data:
            latest = float(nav_data.get("dwjz", latest))
            h["latest_nav"] = latest
            change_pct = ((latest - buy) / buy * 100) if buy > 0 else 0
        
        if abs(change_pct) >= threshold:
            alerts.append(f"⚠️ {code} {h.get('name', '')}: 涨跌幅 {change_pct:+.2f}% 超过阈值 ±{threshold}%")
        if h.get("target_price") and latest >= float(h["target_price"]):
            alerts.append(f"🎯 {code} {h.get('name', '')}: 净值 {latest:.4f} 已达到目标价 {h['target_price']}")
        if h.get("stop_loss") and latest <= float(h["stop_loss"]):
            alerts.append(f"🛑 {code} {h.get('name', '')}: 净值 {latest:.4f} 已触及止损价 {h['stop_loss']}")
    
    if alerts:
        print("\n".join(alerts))
    else:
        print("暂无提醒。")
    
    save_portfolio(data)
    return alerts

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="基金持仓管理")
    sub = parser.add_subparsers(dest="command")
    
    # add
    add_p = sub.add_parser("add", help="添加持仓")
    add_p.add_argument("--code", required=True, help="基金代码")
    add_p.add_argument("--name", default="", help="基金名称")
    add_p.add_argument("--date", default="", help="买入日期 YYYY-MM-DD")
    add_p.add_argument("--nav", type=float, default=0, help="买入净值")
    add_p.add_argument("--shares", type=float, default=0, help="持有份额")
    add_p.add_argument("--target", type=float, default=0, help="目标价")
    add_p.add_argument("--stop-loss", type=float, default=0, help="止损价")
    
    # remove
    rm_p = sub.add_parser("remove", help="移除持仓")
    rm_p.add_argument("--code", required=True, help="基金代码")
    
    # list
    sub.add_parser("list", help="列出持仓")
    
    # check
    sub.add_parser("check", help="检查提醒")
    
    # set-threshold
    st_p = sub.add_parser("set-threshold", help="设置涨跌阈值")
    st_p.add_argument("--value", type=float, default=DEFAULT_THRESHOLD, help="阈值 percent")
    
    args = parser.parse_args()
    
    if args.command == "add":
        add_holding(args.code, args.name, args.date, args.nav, args.shares, args.target, args.stop_loss)
    elif args.command == "remove":
        remove_holding(args.code)
    elif args.command == "list":
        list_holdings()
    elif args.command == "check":
        alerts = check_alerts()
        sys.exit(1 if alerts else 0)  # exit 1 if alerts
    elif args.command == "set-threshold":
        data = load_portfolio()
        data["threshold"] = args.value
        save_portfolio(data)
        print(f"涨跌阈值设置为: ±{args.value}%")
    else:
        parser.print_help()
