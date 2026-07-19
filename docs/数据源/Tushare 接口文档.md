# Tushare 接口文档

> 本文档整理自 [Tushare Pro 官方文档](https://tushare.pro/document/2) 及项目实际使用情况，用于快速查阅接口参数与调用方式。

---

## 1. 平台说明

| 项目 | 说明 |
|------|------|
| 平台 | Tushare Pro（挖地兔） |
| 官网 | https://tushare.pro |
| 协议 | HTTP RESTful API（Python SDK 封装） |
| 认证 | Token（`https://tushare.pro/weborder/#/login` 注册获取） |
| 积分体系 | 免费用户 2000 积分起可调用大部分行情接口；部分高级接口需单独开通权限 |

---

## 2. 核心接口清单

### 2.1 基础信息

| 接口 | 说明 | 积分 | 频率限制 |
|------|------|------|----------|
| `stock_basic` | A股基础信息（代码、名称、行业、上市日期等） | 2000 | 50次/分钟 |
| `hk_basic` | 港股基础信息 | 2000 | 50次/分钟 |
| `us_basic` | 美股基础信息 | 120试用 / 5000正式 | 50次/分钟 |
| `fund_basic` | 基金基础信息 | 2000 | 50次/分钟 |
| `trade_cal` | 交易日历 | 2000 | 50次/分钟 |

**`stock_basic` 常用字段**：
- `ts_code`：TS 股票代码（如 `600519.SH`、`000001.SZ`）
- `symbol`：股票代码（如 `600519`）
- `name`：股票名称
- `industry`：所属行业
- `market`：市场类型（主板/创业板/科创板/CDR）
- `exchange`：交易所（SSE/SZSE/BSE）
- `list_status`：上市状态（L=上市，D=退市，P=暂停）

### 2.2 行情数据

| 接口 | 说明 | 积分 | 频率限制 |
|------|------|------|----------|
| `daily` | A股日线行情（未复权） | 2000 | 500次/分钟，每次6000条 |
| `fund_daily` | 基金日线行情 | 2000 | 500次/分钟，每次6000条 |
| `hk_daily` | 港股日线行情 | 单独1000元/年 | 500次/分钟，每次6000行 |
| `index_daily` | 指数日线行情 | 2000 | 500次/分钟，每次6000条 |
| `rt_k` | 实时日线（盘中） | 单独200/月 | 50次/分钟，每次全市场 |
| `quotation` | 实时行情（Pro） | 单独开通 | 50次/分钟 |
| `daily_vip` | 日线VIP（单次10000条） | 特色数据权限 | 500次/分钟 |

**`daily` 常用字段**：
- `ts_code`：股票代码
- `trade_date`：交易日期（YYYYMMDD）
- `open` / `high` / `low` / `close`：开高低收
- `pre_close`：昨收价（除权价）
- `change`：涨跌额
- `pct_chg`：涨跌幅（%）
- `vol`：成交量（手）
- `amount`：成交额（千元）
- `ah_vol` / `ah_amount`：盘后成交量 / 成交额（2026-07-06 起新增）

### 2.3 财务数据

| 接口 | 说明 | 积分 |
|------|------|------|
| `income` | 利润表 | 2000 |
| `balancesheet` | 资产负债表 | 2000 |
| `cashflow` | 现金流量表 | 2000 |
| `fina_indicator` | 财务指标数据 | 2000 |
| `forecast` | 业绩预告 | 2000 |
| `express` | 业绩快报 | 2000 |

### 2.4 市场统计与指数

| 接口 | 说明 | 积分 |
|------|------|------|
| `index_daily` | 指数日线 | 2000 |
| `rt_k` | 实时行情统计 | 单独开通 |
| `stk_mins` | 分钟行情 | 单独开通 |

---

## 3. 调用方式

### 3.1 Python SDK

```python
import tushare as ts

# 设置 Token（只需一次）
ts.set_token('your_token_here')

# 初始化 Pro 接口
pro = ts.pro_api()

# 查询日线行情
df = pro.daily(ts_code='000001.SZ', start_date='20240101', end_date='20241231')

# 查询股票基础信息
df = pro.stock_basic(exchange='', list_status='L', fields='ts_code,symbol,name,area,industry,list_date')

# 查询交易日历
df = pro.trade_cal(exchange='', start_date='20240101', end_date='20241231', is_open='1')
```

### 3.2 HTTP RESTful API

Tushare Pro 底层采用 HTTP POST 方式，请求地址：`http://api.tushare.pro`

**请求格式**：
```json
{
  "api_name": "daily",
  "token": "your_token_here",
  "params": {
    "ts_code": "000001.SZ",
    "start_date": "20240101",
    "end_date": "20241231"
  },
  "fields": "ts_code,trade_date,open,high,low,close,vol,amount"
}
```

**响应格式**：
```json
{
  "code": 0,
  "msg": null,
  "data": {
    "fields": ["ts_code", "trade_date", "open", ...],
    "items": [["000001.SZ", "20240101", 10.5, ...], ...]
  }
}
```

### 3.3 股票代码规范

| 市场 | 交易所代码 | 后缀 | 示例 |
|------|------------|------|------|
| 上海证券交易所 | SSE | `.SH` | `600000.SH` |
| 深圳证券交易所 | SZSE | `.SZ` | `000001.SZ` |
| 北京证券交易所 | BSE | `.BJ` | `920001.BJ` |
| 香港证券交易所 | HKEX | `.HK` | `00700.HK` |

---

## 4. 积分与权限

| 积分数 | 每分钟频次 | 每天总量上限 | 可访问接口 |
|--------|------------|--------------|------------|
| 120 | 50 | 8000 | 非复权日线数据（基础） |
| 2000 | 200 | 100000 | 常规数据（日线、财务、基础信息等） |
| 5000 | 500 | 常规数据无上限 | 常规数据无上限 |
| 10000 | 500 | 常规数据无上限，特色数据 300次/分钟 | 盈利预测、每日筹码、券商金股等 |
| 15000 | 500 | 特色数据无总量限制 | 特色数据专属权限 |

**单独开通权限的接口**（与积分无关）：
- 历史/实时分钟行情
- 港股/美股日线
- 新闻资讯、公告信息
- 可转债、集合竞价、券商研报等

---

## 5. 项目中的 Tushare 适配

本项目在 `data_provider/tushare_fetcher.py` 中实现了 Tushare Pro 的轻量级适配，**不依赖官方 tushare SDK**，而是通过直接 HTTP POST 调用 `http://api.tushare.pro`。

**核心适配点**：
- 使用 `_TushareHttpClient` 封装 HTTP 请求，返回 `pd.DataFrame`
- 支持 `__getattr__` 动态调用任意接口（如 `self._api.daily(...)`、`self._api.stock_basic(...)`）
- 内置速率限制（默认 80 次/分钟，免费配额）
- 数据标准化：将 Tushare 返回的 `trade_date`、`vol`、`amount` 等映射为项目统一列名
- 代码转换：支持 A 股、港股、ETF 的 `ts_code` 自动转换

**项目中使用的 Tushare 接口**：
- `daily`：A股日线行情
- `fund_daily`：ETF 基金日线
- `hk_daily`：港股日线
- `index_daily`：指数日线
- `stock_basic`：股票基础信息（获取名称）
- `hk_basic`：港股基础信息
- `fund_basic`：基金基础信息
- `rt_k`：实时行情统计（需单独权限）
- `quotation`：Pro 实时行情（需单独权限）

---

## 6. 常见错误

| 错误码/现象 | 说明 | 处理建议 |
|-------------|------|----------|
| `code: 2002` | Token 无效或权限不足 | 检查 Token 是否正确，积分是否达到要求 |
| `code: 40001` | 接口权限不足 | 确认积分或单独开通该接口权限 |
| `quota` / `limit` | 配额超限 | 降低调用频率，等待配额重置 |
| `timeout` | 请求超时 | 检查网络，增大 timeout 参数 |
| `RemoteDisconnected` | 连接被关闭 | Tushare 上游限流，项目已内置 fallback 机制 |
