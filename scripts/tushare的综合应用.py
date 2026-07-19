#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tushare 综合应用示例脚本

展示本项目如何通过 Tushare Pro 获取：
1. 交易日历
2. 股票基础信息 / 股票列表
3. A股日线行情
4. 实时行情
5. 主要指数行情
6. 市场涨跌统计

使用方法：
    python scripts/tushare的综合应用.py
"""
from __future__ import annotations

import os
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

# 确保项目根目录在 sys.path 中
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import get_config


def check_token() -> str | None:
    """检查 TUSHARE_TOKEN 是否配置。"""
    token = os.getenv("TUSHARE_TOKEN", "").strip()
    if not token:
        config = get_config()
        token = (getattr(config, "tushare_token", None) or "").strip()
    return token or None


def build_client(token: str):
    """使用项目内置的轻量级 HTTP 客户端，避免强依赖 tushare SDK。"""
    from data_provider.tushare_fetcher import _TushareHttpClient

    return _TushareHttpClient(token=token, timeout=30, api_url="http://api.tushare.pro")


def demo_trade_cal(api) -> None:
    print("\n=== 1. 交易日历 ===")
    df = api.trade_cal(
        exchange="",
        start_date="20250101",
        end_date="20250201",
        is_open="1",
        fields="exchange,cal_date,is_open,pretrade_date",
    )
    print(df.head(10).to_string(index=False))
    print(f"共 {len(df)} 个交易日")


def demo_stock_basic(api) -> None:
    print("\n=== 2. 股票基础信息 ===")
    df = api.stock_basic(
        exchange="",
        list_status="L",
        fields="ts_code,symbol,name,industry,area,market,list_date",
    )
    print(df.head(10).to_string(index=False))
    print(f"共 {len(df)} 只股票")


def demo_daily(api) -> None:
    print("\n=== 3. A股日线行情 ===")
    end_date = datetime.now().strftime("%Y%m%d")
    start_date = (datetime.now() - timedelta(days=30)).strftime("%Y%m%d")
    df = api.daily(
        ts_code="600519.SH",
        start_date=start_date,
        end_date=end_date,
        fields="ts_code,trade_date,open,high,low,close,pre_close,change,pct_chg,vol,amount",
    )
    print(df.head(10).to_string(index=False))
    print(f"共 {len(df)} 条日线数据")


def demo_index_daily(api) -> None:
    print("\n=== 4. 主要指数日线 ===")
    end_date = datetime.now().strftime("%Y%m%d")
    start_date = (datetime.now() - timedelta(days=30)).strftime("%Y%m%d")
    indices = {
        "000001.SH": "上证指数",
        "399001.SZ": "深证成指",
        "399006.SZ": "创业板指",
    }
    for ts_code, name in indices.items():
        df = api.index_daily(
            ts_code=ts_code,
            start_date=start_date,
            end_date=end_date,
            fields="ts_code,trade_date,open,high,low,close,pre_close,change,pct_chg,vol,amount",
        )
        if df is not None and not df.empty:
            print(f"\n{name} ({ts_code}):")
            print(df.head(5).to_string(index=False))
        else:
            print(f"\n{name}: 无数据（可能是积分不足或非交易日）")


def demo_market_stats(api) -> None:
    print("\n=== 5. 市场涨跌统计（近一个交易日） ===")
    end_date = datetime.now().strftime("%Y%m%d")
    start_date = (datetime.now() - timedelta(days=10)).strftime("%Y%m%d")
    df = api.daily(
        ts_code="3*.SZ,6*.SH,0*.SZ,92*.BJ",
        start_date=start_date,
        end_date=end_date,
        fields="ts_code,trade_date,open,high,low,close,pre_close,change,pct_chg,vol,amount",
    )
    if df is not None and not df.empty:
        latest_date = df["trade_date"].max()
        latest_df = df[df["trade_date"] == latest_date]
        up = (latest_df["pct_chg"] > 0).sum()
        down = (latest_df["pct_chg"] < 0).sum()
        flat = (latest_df["pct_chg"] == 0).sum()
        print(f"日期: {latest_date}")
        print(f"上涨: {up} | 下跌: {down} | 平盘: {flat}")
    else:
        print("未获取到市场统计数据")


def demo_realtime_quote(api) -> None:
    print("\n=== 6. 实时行情（Pro 接口，需单独权限） ===")
    try:
        df = api.quotation(ts_code="600519.SH")
        if df is not None and not df.empty:
            print(df.head(1).to_string(index=False))
        else:
            print("实时行情接口无数据（可能是积分不足或不在交易时间）")
    except Exception as e:
        print(f"实时行情接口调用失败（正常现象，免费用户通常无权限）: {e}")


def main() -> int:
    token = check_token()
    if not token:
        print("未检测到 TUSHARE_TOKEN。")
        print("请在 .env 中配置 TUSHARE_TOKEN，或在项目根目录 key.txt 中保存 Key 后由脚本自动读取。")
        print("\n配置示例：")
        print("  TUSHARE_TOKEN=your_token_here")
        print("\n获取 Token：https://tushare.pro/weborder/#/login")
        print("\n以下为代码示例（未真实调用）：")
        print("""
from data_provider.tushare_fetcher import _TushareHttpClient

api = _TushareHttpClient(token='your_token_here')

# 交易日历
df = api.trade_cal(exchange='', start_date='20250101', end_date='20250201', is_open='1')

# 股票列表
df = api.stock_basic(exchange='', list_status='L', fields='ts_code,symbol,name,industry,area,market')

# 日线行情
df = api.daily(ts_code='600519.SH', start_date='20250101', end_date='20251231')

# 指数行情
df = api.index_daily(ts_code='000001.SH', start_date='20250101', end_date='20251231')

# 实时行情（需权限）
df = api.quotation(ts_code='600519.SH')
""")
        return 0

    print(f"TUSHARE_TOKEN 已检测到（长度 {len(token)} 字符）")
    api = build_client(token)

    try:
        demo_trade_cal(api)
        demo_stock_basic(api)
        demo_daily(api)
        demo_index_daily(api)
        demo_market_stats(api)
        demo_realtime_quote(api)
        print("\n[Tushare 综合应用] 全部演示完成")
        return 0
    except Exception as e:
        print(f"\n[Tushare 综合应用] 执行失败: {e}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
