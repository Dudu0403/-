"""
期货价格抓取模块
使用新浪财经免费 API 获取上期所主力合约行情
"""

import requests
import re


def fetch_futures_price(code: str) -> float:
    """
    从新浪财经获取期货主力合约最新价

    Args:
        code: 合约代码，如 "RB0"（螺纹钢连续）、"HC0"（热卷连续）

    Returns:
        最新价（float），失败时抛出异常

    API 说明：
        新浪财经期货行情 API:
        GET https://hq.sinajs.cn/list=<code>
        返回格式: var hq_str_<code>="名称,开盘,最高,最低,昨收,买价,卖价,最新价,...";
    """
    url = f"https://hq.sinajs.cn/list={code}"
    headers = {
        "Referer": "https://finance.sina.com.cn",
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
    }

    resp = requests.get(url, headers=headers, timeout=10)
    resp.encoding = "gbk"
    resp.raise_for_status()

    # 解析返回的 JS 变量
    # 格式: var hq_str_RB0="螺纹钢连续,3360,3361,3340,3350,...";
    match = re.search(r'hq_str_\w+="([^"]+)"', resp.text)
    if not match:
        raise ValueError(f"无法解析行情数据: {resp.text[:200]}")

    fields = match.group(1).split(",")
    # 新浪期货行情：字段索引3为最新价（当前价）
    if len(fields) < 10:
        raise ValueError(f"数据字段不足: {fields}")

    latest = float(fields[3])
    return latest


def fetch_rebar_price() -> float:
    """获取螺纹钢主力合约最新价"""
    return fetch_futures_price("RB0")


def fetch_hot_coil_price() -> float:
    """获取热卷主力合约最新价"""
    return fetch_futures_price("HC0")


if __name__ == "__main__":
    # 测试
    try:
        rb = fetch_rebar_price()
        hc = fetch_hot_coil_price()
        print(f"螺纹钢主力: {rb}")
        print(f"热卷主力: {hc}")
        print(f"卷螺差: {hc - rb}")
    except Exception as e:
        print(f"获取失败: {e}")
