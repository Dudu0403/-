#!/usr/bin/env python3
"""
螺纹钢基差跟踪 — 主程序
抓取期货行情并写入飞书多维表格
"""
import sys
from datetime import datetime, timezone, timedelta

from scripts.fetch_futures import fetch_rebar_price, fetch_hot_coil_price
from scripts.feishu_writer import write_futures_data

# 北京时间 (UTC+8)
BEIJING_TZ = timezone(timedelta(hours=8))


def now_beijing() -> datetime:
    """返回当前北京时间（带时区信息）"""
    return datetime.now(BEIJING_TZ)


def get_time_point() -> str:
    """根据当前北京时间判断属于哪个采集点

    期货交易时间：
      上午 9:00 ~ 11:30，下午 13:30 ~ 15:00
    采集窗口：
      11:00~11:35 → "11:30"
      14:55~15:xx → "15:00"
    """
    now = now_beijing()
    hour = now.hour
    minute = now.minute

    if hour == 11 and minute <= 35:
        return "11:30"
    elif hour == 15 or (hour == 14 and minute >= 55):
        return "15:00"
    else:
        # 非采集时间，按最近的采集点处理
        return "11:30" if hour < 13 else "15:00"


def main():
    start = now_beijing()
    print(f"=== 螺纹钢基差采集 === {start.isoformat()} ===")

    try:
        # 1. 抓取期货价格
        print("正在获取螺纹钢主力合约价格...")
        rebar = fetch_rebar_price()
        print(f"  螺纹钢: {rebar}")

        print("正在获取热卷主力合约价格...")
        hc = fetch_hot_coil_price()
        print(f"  热卷: {hc}")
        print(f"  卷螺差: {hc - rebar}")

        # 2. 写入飞书（使用北京时间）
        today = start.strftime("%Y-%m-%d")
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
