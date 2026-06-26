#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""每日市场检查 + 信号推送"""

import json
import os
import sys
import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(HERE)

def main():
    print(f"=== 每日基金投顾检查 [{datetime.date.today().isoformat()}] ===\n")
    
    # 1. 运行市场分析
    from market_analyzer import run_analysis
    relevant_signals = run_analysis()
    
    # 2. 如果有信号，推送微信
    if relevant_signals:
        print(f"\n发现 {len(relevant_signals)} 个持仓相关信号，尝试推送微信...")
        try:
            from wechat_push import login_wechat, send_market_alert
            
            login_wechat()
            
            for sig in relevant_signals:
                signal_type = sig.get("signal", "watch")
                fund_code = sig.get("fund_code", "")
                fund_name = sig.get("fund_name", "")
                
                # 构建推送消息
                from wechat_push import send_buy_signal, send_sell_signal
                if signal_type == "sell":
                    send_sell_signal(fund_code, fund_name, sig["reason"], "待查")
                elif signal_type == "buy":
                    send_buy_signal(fund_code, fund_name, sig["reason"], "待查")
                else:
                    send_market_alert(sig.get("sector", ""), signal_type, sig["reason"], "N/A", "N/A")
            
            print("微信推送完成")
        except Exception as e:
            print(f"微信推送失败: {e}")
    else:
        print("\n✅ 暂无持仓相关信号，无需推送")
    
    print("\n=== 检查完成 ===")

if __name__ == "__main__":
    main()
