#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""微信推送模块 - 通过个人微信文件传输助手发送消息"""

import itchat
import time
import json
import os
import threading

CONFIG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'config')
WECHAT_STATE_FILE = os.path.join(CONFIG_DIR, 'wechat_state.json')

@itchat.msg_register(itchat.content.TEXT)
def text_msg(msg):
    """接收消息回调（防止超时断开）"""
    return msg

def login_wechat():
    """登录微信"""
    # 检查是否有缓存的登录状态
    if os.path.exists(WECHAT_STATE_FILE):
        with open(WECHAT_STATE_FILE, 'r', encoding='utf-8') as f:
            state = json.load(f)
        if state.get('logged_in'):
            print("检测到已有登录状态，尝试恢复...")
    
    print("正在登录微信...请在手机上扫码确认")
    itchat.auto_login(
        hotReload=True,
        enableCmdQR=2,
        picDir=WECHAT_STATE_FILE.replace('.json', '.png')
    )
    
    # 保存登录状态
    with open(WECHAT_STATE_FILE, 'w', encoding='utf-8') as f:
        json.dump({'logged_in': True, 'time': time.time()}, f)
    
    print("微信登录成功！")
    return True

def send_to_self(message):
    """发送消息到自己（文件传输助手）"""
    try:
        itchat.send(message, 'filehelper')
        print(f"[微信推送] 已发送: {message[:50]}...")
        return True
    except Exception as e:
        print(f"[微信推送] 发送失败: {e}")
        return False

def send_market_alert(sector, signal_type, reason, current_val, threshold):
    """发送市场预警"""
    emoji_map = {
        'sell': '🔴',
        'buy': '🟢',
        'watch': '🟡',
    }
    emoji = emoji_map.get(signal_type, '⚠️')
    action_map = {
        'sell': '建议抛售',
        'buy': '建议买入',
        'watch': '建议关注',
    }
    action = action_map.get(signal_type, '注意')
    
    message = f"""{emoji} 市场信号: {sector}

{action}
原因: {reason}
当前值: {current_val}
阈值: {threshold}

请及时查看并决策。
（本消息由基金投顾系统自动发送）"""
    
    return send_to_self(message)

def send_buy_signal(fund_code, fund_name, reason, nav, target_amount=""):
    """发送买入信号"""
    message = f"""🟢 买入信号: {fund_code} {fund_name}

推荐理由: {reason}
当前净值: {nav}
{f"建议金额: {target_amount}" if target_amount else ""}

请及时查看并决策。
（本消息由基金投顾系统自动发送）"""
    
    return send_to_self(message)

def send_sell_signal(fund_code, fund_name, reason, nav, profit_pct=""):
    """发送卖出信号"""
    message = f"""🔴 卖出信号: {fund_code} {fund_name}

卖出理由: {reason}
当前净值: {nav}
{f"收益率: {profit_pct}" if profit_pct else ""}

请及时查看并决策。
（本消息由基金投顾系统自动发送）"""
    
    return send_to_self(message)

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "login":
        login_wechat()
    elif len(sys.argv) > 1 and sys.argv[1] == "test":
        login_wechat()
        send_to_self("测试消息：基金投顾系统正常运行")
    else:
        print("用法:")
        print("  python wechat_push.py login   - 登录微信")
        print("  python wechat_push.py test    - 登录后发送测试消息")
