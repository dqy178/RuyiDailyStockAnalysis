# Tushare 在本项目的应用

## 1. 项目中的定位

Tushare 在 RuyiDailyStockAnalysis 项目中作为**付费/高积分备用数据源**存在，优先级策略如下：

| TUSHARE_TOKEN 状态 | 优先级 | 说明 |
|--------------------|--------|------|
| 已配置且 API 初始化成功 | **-1（最高）** | 优于 EfinanceFetcher，优先使用 |
| 未配置或初始化失败 | 2（默认） | 与 PytdxFetcher 同级，低于 Efinance/Tencent/Akshare |

项目默认数据源优先级（未配置 Tushare）：
1. EfinanceFetcher (P0)
2. TencentFetcher (P0)
3. AkshareFetcher (P1)
4. PytdxFetcher (P2)
5. TushareFetcher (P2)
6. BaostockFetcher (P3)
7. YfinanceFetcher (P4)

配置 `TUSHARE_TOKEN` 后，TushareFetcher 自动提升为 Priority -1，成为首选数据源。

---

## 2. 核心源码路径

| 能力 | 路径 | 说明 |
|------|------|------|
| 数据源实现 | `data_provider/tushare_fetcher.py` | TushareFetcher 类，继承 BaseFetcher |
| HTTP 客户端 | `data_provider/tushare_fetcher.py:75` | `_TushareHttpClient`，直接 POST `http://api.tushare.pro` |
| 数据获取入口 | `data_provider/tushare_fetcher.py:441` | `_fetch_raw()`，根据股票类型选择 `daily` / `fund_daily` / `hk_daily` |
| 数据标准化 | `data_provider/tushare_fetcher.py:517` | `_normalize_data()`，列名映射与单位换算 |
| 股票名称 | `data_provider/tushare_fetcher.py:566` | `get_stock_name()`，调用 `stock_basic` |
| 股票列表 | `data_provider/tushare_fetcher.py:629` | `get_stock_list()`，调用 `stock_basic` 获取全量 A 股 |
| 实时行情 | `data_provider/tushare_fetcher.py:670` | `get_realtime_quote()`，优先 Pro `quotation`，降级旧版 `ts.get_realtime_quotes` |
| 主要指数 | `data_provider/tushare_fetcher.py:778` | `get_main_indices()`，调用 `index_daily` |
| 市场统计 | `data_provider/tushare_fetcher.py:849` | `get_market_stats()`，调用 `rt_k` 或 `daily` + `stock_basic` |
| 配置入口 | `src/config.py:721` | `tushare_token: Optional[str]` |
| 自动注入优先级 | `src/config.py:2647` | `_resolve_realtime_source_priority_with_tushare_injection()` |

---

## 3. 实际使用的接口与参数

### 3.1 日线行情

```python
# A股日线
df = self._api.daily(
    ts_code='600519.SH',
    start_date='20240101',
    end_date='20241231'
)

# ETF日线
df = self._api.fund_daily(
    ts_code='510300.SH',
    start_date='20240101',
    end_date='20241231'
)

# 港股日线
df = self._api.hk_daily(
    ts_code='00700.HK',
    start_date='20240101',
    end_date='20241231'
)
```

**字段映射**：
- `trade_date` → `date`（YYYYMMDD → datetime）
- `vol` → `volume`（A股：手 → 股，×100；港股：保持原样）
- `amount` → `amount`（A股：千元 → 元，×1000；港股：保持原样）

### 3.2 基础信息

```python
# A股基础信息
df = self._api.stock_basic(
    ts_code='600519.SH',
    fields='ts_code,name'
)

# 港股基础信息
df = self._api.hk_basic(
    ts_code='00700.HK',
    fields='ts_code,name'
)

# ETF基础信息
df = self._api.fund_basic(
    ts_code='510300.SH',
    fields='ts_code,name'
)

# 全量A股列表
df = self._api.stock_basic(
    exchange='',
    list_status='L',
    fields='ts_code,name,industry,area,market'
)
```

### 3.3 实时行情

```python
# Pro实时行情（需单独权限）
df = self._api.quotation(ts_code='600519.SH')

# 降级：旧版实时接口
import tushare as ts
df = ts.get_realtime_quotes('600519')
```

### 3.4 指数行情

```python
# 指数日线
df = self._api.index_daily(
    ts_code='000001.SH',
    start_date='20240101',
    end_date='20241231'
)
```

支持的指数映射：
- `000001.SH` → 上证指数
- `399001.SZ` → 深证成指
- `399006.SZ` → 创业板指
- `000688.SH` → 科创50
- `000016.SH` → 上证50
- `000300.SH` → 沪深300

### 3.5 市场统计

```python
# 盘中实时统计（需 rt_k 权限）
df = self._call_api_with_rate_limit(
    "rt_k",
    ts_code='3*.SZ,6*.SH,0*.SZ,92*.BJ'
)

# 收盘后统计
df = self._call_api_with_rate_limit(
    "daily",
    ts_code='3*.SZ,6*.SH,0*.SZ,92*.BJ',
    start_date='20240101',
    end_date='20240101'
)
```

---

## 4. 流控策略

TushareFetcher 实现了内置流控，防止超出免费配额：

1. **每分钟计数器**：跟踪当前分钟内的 API 调用次数
2. **自动休眠**：超过 `rate_limit_per_minute`（默认 80）时，强制等待到下一分钟
3. **指数退避重试**：使用 `tenacity` 实现失败重试，退避间隔指数增长
4. **动态优先级**：检测到 `TUSHARE_TOKEN` 且 API 初始化成功时，自动将优先级提升为 -1

```python
# 速率限制检查逻辑（简化）
def _check_rate_limit(self):
    current_time = time.time()
    if current_time - self._minute_start >= 60:
        self._minute_start = current_time
        self._call_count = 0
    if self._call_count >= self.rate_limit_per_minute:
        sleep_time = 60 - (current_time - self._minute_start)
        time.sleep(max(0, sleep_time))
        self._minute_start = time.time()
        self._call_count = 0
```

---

## 5. 配置方式

### 5.1 环境变量

在 `.env` 中配置：

```env
TUSHARE_TOKEN=your_tushare_token_here
TUSHARE_PRIORITY=2
```

- `TUSHARE_TOKEN`：必填，从 [Tushare Pro](https://tushare.pro/weborder/#/login) 获取
- `TUSHARE_PRIORITY`：可选，默认 2；配置 Token 后自动提升为 -1

### 5.2 自动注入逻辑

当 `TUSHARE_TOKEN` 配置且 `REALTIME_SOURCE_PRIORITY` 未显式设置时，系统自动将 `tushare` 注入到实时行情优先级列表首位：

```python
# src/config.py:2647
if tushare_token:
    resolved = f'tushare,{default_priority}'
    logger.info(f"TUSHARE_TOKEN detected, auto-injecting tushare into realtime priority: {resolved}")
```

---

## 6. 与其他数据源的关系

Tushare 在项目数据源架构中属于**高质量付费备用源**：

- **优势**：数据质量高、接口稳定、覆盖 A 股/港股/美股/基金/指数
- **限制**：需要积分/付费、有调用频率限制、部分高级接口需单独开通
- **Fallback 策略**：当 Tushare 调用失败（限流、网络、权限）时，自动降级到下一个优先级的数据源（Efinance/Tencent/Akshare 等）

**典型调用链**：
1. 用户发起股票分析请求
2. `DataFetcherManager` 按优先级尝试数据源
3. 若配置了 `TUSHARE_TOKEN`，TushareFetcher 优先被调用
4. TushareFetcher 调用 `daily` / `fund_daily` / `hk_daily` 获取数据
5. 若 Tushare 失败（超时、限流、权限），自动切换到 TencentFetcher
6. 标准化后的数据进入分析流程

---

## 7. 使用示例脚本

项目提供了以下 Tushare 相关脚本：

| 脚本 | 说明 |
|------|------|
| `scripts/fetch_tushare_stock_list.py` | 从 Tushare 获取 A股/港股/美股列表，保存为 CSV |
| `scripts/refresh_stock_index.py` | 刷新股票自动补全索引（默认使用 Tushare 作为基础来源） |
| `scripts/tushare的综合应用.py` | 综合应用示例（日线、实时、指数、市场统计） |

---

## 8. 注意事项

1. **Token 安全**：`TUSHARE_TOKEN` 属于敏感信息，应存储在 `.env` 中，禁止提交到 Git
2. **积分管理**：免费用户 2000 积分约可调用 10 万次常规接口；高频使用建议关注配额
3. **单位差异**：Tushare 的 `vol` 单位为手（×100 转股），`amount` 单位为千元（×1000 转元），项目已自动换算
4. **港股限制**：Tushare 免费用户可能无法获取港股实时行情，项目已内置降级逻辑
5. **网络稳定性**：Tushare 上游接口偶发断连，项目已通过 retry + fallback 机制缓解
