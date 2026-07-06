"""
飞书多维表格写入模块
"""
import json
import os
import requests
from datetime import datetime, timezone, timedelta

# 优先从环境变量读取（GitHub Actions），否则从 config.py 读取（本地开发）
FEISHU_APP_ID = os.environ.get("FEISHU_APP_ID") or ""
FEISHU_APP_SECRET = os.environ.get("FEISHU_APP_SECRET") or ""
FEISHU_APP_TOKEN = os.environ.get("FEISHU_APP_TOKEN") or ""
FEISHU_TABLE_ID = os.environ.get("FEISHU_TABLE_ID") or ""

if not FEISHU_APP_ID:
    try:
        from scripts.config import (
            FEISHU_APP_ID as _ID,
            FEISHU_APP_SECRET as _SECRET,
            FEISHU_APP_TOKEN as _TOKEN,
            FEISHU_TABLE_ID as _TABLE,
        )
        FEISHU_APP_ID = _ID
        FEISHU_APP_SECRET = _SECRET
        FEISHU_APP_TOKEN = _TOKEN
        FEISHU_TABLE_ID = _TABLE
    except (ImportError, ModuleNotFoundError):
        raise RuntimeError(
            "飞书凭证未配置！请在 GitHub 仓库 Settings → Secrets and variables → Actions 中设置：\n"
            "  FEISHU_APP_ID\n  FEISHU_APP_SECRET\n  FEISHU_APP_TOKEN\n  FEISHU_TABLE_ID\n"
            "或在本地创建 scripts/config.py（参考 config.py.example）"
        )

# 飞书开放 API 基础地址
BASE_URL = "https://open.feishu.cn/open-apis"

# 北京时间 (UTC+8)
BEIJING_TZ = timezone(timedelta(hours=8))


def _date_to_timestamp(date_str: str) -> int:
    """将 YYYY-MM-DD 日期字符串转为北京时间午夜的 Unix 时间戳（秒）"""
    dt = datetime.strptime(date_str, "%Y-%m-%d")
    dt_beijing = dt.replace(tzinfo=BEIJING_TZ)
    return int(dt_beijing.timestamp())


def get_tenant_token() -> str:
    """
    获取飞书 tenant_access_token（2小时有效）
    """
    url = f"{BASE_URL}/auth/v3/tenant_access_token/internal"
    payload = {
        "app_id": FEISHU_APP_ID,
        "app_secret": FEISHU_APP_SECRET,
    }
    resp = requests.post(url, json=payload, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    if data.get("code") != 0:
        raise RuntimeError(f"获取 token 失败: {data}")
    return data["tenant_access_token"]


def write_futures_data(
    date: str,
    time_point: str,
    rebar_price: float,
    hc_price: float,
) -> dict:
    """
    向飞书多维表格新增一条记录

    Args:
        date: 日期字符串 "YYYY-MM-DD"
        time_point: "11:30" 或 "15:00"
        rebar_price: 螺纹钢主力合约价格
        hc_price: 热卷主力合约价格

    Returns:
        API 响应 JSON
    """
    token = get_tenant_token()
    url = f"{BASE_URL}/bitable/v1/apps/{FEISHU_APP_TOKEN}/tables/{FEISHU_TABLE_ID}/records"

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    payload = {
        "fields": {
            "日期": _date_to_timestamp(date),  # Unix 时间戳（秒）
            "时间点": time_point,
            "螺纹期货": rebar_price,
            "热卷期货": hc_price,
        }
    }

    resp = requests.post(url, headers=headers, json=payload, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    if data.get("code") != 0:
        raise RuntimeError(f"写入飞书失败: {data}")
    return data


if __name__ == "__main__":
    # 测试
    from datetime import date
    today = date.today().isoformat()
    result = write_futures_data(today, "11:30", 3360, 3530)
    print(f"写入成功: {result}")
