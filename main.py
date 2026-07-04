#!/usr/bin/env python3
"""
螺纹钢基差跟踪 — 主程序
抓取期货行情并写入飞书多维表格
"""
import os
import sys
from datetime import datetime
from scripts.fetch_futures import fetch_rebar_price, fetch_hot_coil_price
from scripts.feishu_writer import write_futures_data

# 支持从环境变量读取配置（GitHub Actions 中使用）
if os.getenv("FEISHU_APP_ID"):
    import scripts.config as config
    config.FEISHU_APP_ID = os.environ["FEISHU_APP_ID"]
    config.FEISHU_APP_SECRET = os.environ["FEISHU_APP_SECRET"]
    config.FEISHU_APP_TOKEN = os.environ["FEISHU_APP_TOKEN"]
    config.FEISHU_TABLE_ID = os.environ["FEISHU_TABLE_ID"]


def get_time_point() -> str:
    """根据当前时间判断属于哪个采集点"""
    hour = datetime.now().hour
    minute = datetime.now().minute
    if hour == 11:
        return "11:30"
    elif hour == 15:
        return "15:00"
    elif hour == 14 and minute >= 55:
        return "15:00"
    elif hour == 11 and minute <= 35:
        return "11:30"
    else:
        # 非采集时间，按最近的采集点处理
        if hour < 13:
            return "11:30"
        else:
            return "15:00"


def main():
    print(f"=== 螺纹钢基差采集 === {datetime.now().isoformat()} ===")

    try:
        # 1. 抓取期货价格
        print("正在获取螺纹钢主力合约价格...")
        rebar = fetch_rebar_price()
        print(f"  螺纹钢: {rebar}")

        print("正在获取热卷主力合约价格...")
        hc = fetch_hot_coil_price()
        print(f"  热卷: {hc}")
        print(f"  卷螺差: {hc - rebar}")

        # 2. 写入飞书
        today = datetime.now().strftime("%Y-%m-%d")
        time_point = get_time_point()
        print(f"正在写入飞书 ({today} {time_point})...")

        result = write_futures_data(today, time_point, rebar, hc)
        print(f"  写入成功! record_id: {result.get('data', {}).get('record', {}).get('record_id', 'N/A')}")

    except Exception as e:
        print(f"❌ 采集失败: {e}", file=sys.stderr)
        sys.exit(1)

    print("=== 完成 ===")


if __name__ == "__main__":
    main()
