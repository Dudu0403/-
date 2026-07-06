"""
期货价格抓取模块
使用 AKShare 获取上期所（SHFE）主力合约行情
数据最终来源：上海期货交易所

策略：
  1. 优先获取 1 分钟实时行情（日内数据，最新价）
  2. 若实时数据非当日，使用日线结算价（节假日/收盘后）
"""

import akshare as ak
from datetime import datetime, timezone, timedelta

# 北京时间 (UTC+8)
BEIJING_TZ = timezone(timedelta(hours=8))


def _now_beijing() -> str:
    """返回当前北京时间日期 YYYY-MM-DD"""
    return datetime.now(BEIJING_TZ).strftime("%Y-%m-%d")


def fetch_futures_price(code: str) -> float:
    """
    获取期货主力合约最新价（上期所数据）

    Args:
        code: 合约代码，如 "RB0"（螺纹钢连续）、"HC0"（热卷连续）

    Returns:
        最新价（float）

    Raises:
        ValueError: 无法获取有效行情数据

    Data sources:
        1. 优先：Sina 1分钟K线实时行情（AKShare 封装）
        2. 备选：日线结算价（节假日或无日内数据时）
    """
    today_str = _now_beijing()

    # ── 方案1：1分钟实时行情 ──
    try:
        df_minute = ak.futures_zh_minute_sina(symbol=code, period='1')
        if df_minute is not None and not df_minute.empty:
            latest = df_minute.iloc[-1]
            bar_date = str(latest['datetime'])[:10]

            if bar_date == today_str:
                return float(latest['close'])
            # 数据非当日 → 用日线更可靠
    except Exception:
        pass

    # ── 方案2：日线结算价（备选） ──
    df_daily = ak.futures_zh_daily_sina(symbol=code)
    if df_daily is None or df_daily.empty:
        raise ValueError(f"无法获取 {code} 的行情数据")

    latest_day = df_daily.iloc[-1]
    # 使用收盘价（close），备选结算价（settle）
    price = latest_day.get('close') or latest_day.get('settle')
    return float(price)


def fetch_rebar_price() -> float:
    """获取螺纹钢主力合约最新价"""
    return fetch_futures_price("RB0")


def fetch_hot_coil_price() -> float:
    """获取热卷主力合约最新价"""
    return fetch_futures_price("HC0")


if __name__ == "__main__":
    try:
        rb = fetch_rebar_price()
        hc = fetch_hot_coil_price()
        print(f"螺纹钢主力: {rb}")
        print(f"热卷主力:   {hc}")
        print(f"卷螺差:     {hc - rb}")
    except Exception as e:
        print(f"获取失败: {e}")
