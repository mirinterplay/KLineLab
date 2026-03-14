下面给出 **整理后的完整正式文档版 KLineLab 设计说明**，在你提供的规范基础上补充：

* API client 层
* feature / factor / dataset 扩展
* 输出规范
* 模块边界
* 扩展能力
* 与 Alpha / Backtest 的接口关系
* 更严格的目录结构规范

该文档可作为 **KLineLab v1 设计规范 / README / 架构文档**。

---

# KLineLab — 数据分析与事件研究模块设计文档

---

## 1. 模块概述

KLineLab 是 KLine 系统中的数据分析与研究模块，用于基于 KLineDB 中的行情数据进行统计分析、事件研究、模式挖掘和探索性研究。

KLineLab 的定位是：

> Research Layer / Quant Lab / Feature Engine

KLineLab 不负责：

* 数据采集
* 数据存储
* 调度
* 交易执行

所有数据必须通过 KLineDB API 获取。

主要用途：

* 市场统计分析
* 事件驱动研究（Event Study）
* 模式挖掘（Pattern Mining）
* 市场状态分析（Regime Analysis）
* 信号探索
* 因子研究
* 特征提取
* 数据集构建
* 实验性分析

该模块用于研究和分析，不用于生产交易。

---

## 2. 在 KLine 系统中的位置

```
KLineDB（采集 + 存储 + API）
        ↓
KLineLab / KLineAlpha / KLineBacktest
        ↓
KLineDash
```

依赖规则：

| 规则                 | 说明            |
| ------------------ | ------------- |
| KLineLab → KLineDB | 通过 API        |
| 禁止直接访问 DB          | 必须 API        |
| 禁止采集               | Collector 不允许 |
| 禁止交易               | 不包含 engine    |
| 禁止调度               | scheduler 不允许 |

依赖方向：

```
KLineLab → KLineDB
KLineAlpha → KLineLab
KLineBacktest → KLineAlpha
KLineDash → all
```

---

## 3. 设计原则

KLineLab 必须满足：

* 只读
* 可复现
* 可扩展
* API 驱动
* 研究优先
* 不耦合 DB
* 不耦合交易

原则：

```
Data via API
Compute in Lab
Output to files
```

---

## 4. 模块职责

KLineLab 包含以下研究方向：

### 4.1 stats — 市场统计

用于市场整体统计：

* 收益率分布
* 波动率统计
* 最大回撤
* 涨停 / 跌停
* 连涨连跌
* 牛熊周期
* 横截面统计

示例：

* 不同年份收益分布
* 不同行业波动率
* 连板概率
* 指数波动统计

---

### 4.2 event — 事件研究

基于未来事件回溯。

流程：

```
定义未来事件
↓
找到事件日
↓
向前回看
↓
计算特征
↓
统计分布
```

示例：

* 未来10天涨幅 ≥ 30%
* 涨停前特征
* 连板前特征
* 突破前特征
* 暴跌前特征

典型研究：

```
future_return >= 30%
lookback = 20
features = [vol, range, trend]
```

---

### 4.3 pattern — 模式挖掘

用于发现形态规律：

* 横盘
* 趋势
* 反转
* 放量
* 缩量
* 波动收敛
* 突破

示例：

* 窄幅震荡后上涨
* 缩量后突破
* 高位横盘

---

### 4.4 regime — 市场状态

用于识别市场环境：

* 牛 / 熊
* 高波动 / 低波动
* 趋势 / 震荡
* 风格切换

示例：

* 熊市特征
* 高波动阶段
* 小盘股周期

---

### 4.5 feature — 特征提取

用于提供 Alpha / Backtest 输入。

示例：

* return_5d
* volatility_20
* volume_ratio
* range
* ma_distance
* drawdown
* breakout_feature

输出：

```
date symbol feature
```

---

### 4.6 factor — 因子研究

用于因子评估：

* IC
* 分组
* 分层
* 中性化
* 因子回测

示例：

* momentum factor
* volatility factor
* volume factor

---

### 4.7 dataset — 数据集构建

用于 ML / 因子研究

功能：

* label
* align
* split
* panel
* sample

---

### 4.8 signal — 信号探索

用于发现规则：

* 条件信号
* 扫描信号
* 信号统计

---

### 4.9 notebooks / scripts

用于实验

* Notebook
* 临时脚本
* 快速分析

不要求稳定接口。

---

## 5. 数据访问规则

必须通过 API。

示例：

```python
from kline_api import KLineAPI

api = KLineAPI()

df = api.get_kline(
    symbol="000001",
    start="2010-01-01",
    end="2024-01-01"
)
```

禁止：

```
mysql.connect
sqlalchemy
cursor.execute
collector
scheduler
```

KLineLab 是只读模块。

---

## 6. API Client 层

必须封装 API。

```
api/
    client.py
    cache.py
```

示例：

```python
from lab.api import client

api = client.get_api()
```

原因：

* 缓存
* 统一接口
* 切换数据源
* 减少 HTTP

---

## 7. Event Study 标准流程

```
查找事件
↓
窗口回看
↓
计算特征
↓
统计
↓
输出
```

示例：

```
future 20d return ≥ 30%
lookback 20
calc features
stats
```

输出：

```
mean
std
quantile
hist
```

---

## 8. 输出规范

允许输出：

* csv
* parquet
* json
* dataframe
* plot

目录：

```
output/

    stats/
    event/
    pattern/
    feature/
    factor/
    dataset/
```

必须可复现。

---

## 9. 推荐目录结构

```
KLineLab/
    api/
        client.py
        cache.py


    lab/
        stats/
        event/
        pattern/
        regime/
        feature/
        factor/
        dataset/
        signal/

        plot/
        utils/

    notebooks/

    scripts/

    config/
        settings.py

    output/

    tests/
```

子目录示例：

```
lab/event/
    engine.py
    finder.py
    window.py
    stats.py
```

```
lab/feature/
    price.py
    volume.py
    volatility.py
```

```
lab/stats/
    returns.py
    volatility.py
    drawdown.py
```

### 9.1 各目录环境说明

为保证模块边界清晰，目录按运行环境划分如下：

* `api/`：Python 运行时库环境。统一封装 KLineDB API 访问（HTTP、鉴权、缓存），不放研究业务逻辑。
* `config/`：配置环境。通过环境变量 + 默认值管理 API 地址、Token、超时、缓存 TTL。
* `lab/`：研究计算环境。核心研究代码所在目录，只能通过 `api/` 取数，禁止直接访问数据库。
* `lab/stats/`：统计分析环境。
* `lab/event/`：事件研究环境。
* `lab/pattern/`：形态挖掘环境。
* `lab/regime/`：市场状态分析环境。
* `lab/feature/`：特征提取环境，向 Alpha/Backtest 提供输入特征。
* `lab/factor/`：因子研究环境（IC、分组、分层、中性化等）。
* `lab/dataset/`：数据集构建环境（label、align、split、panel）。
* `lab/signal/`：信号探索环境（规则、扫描、统计）。
* `lab/plot/`：绘图与可视化输出环境。
* `lab/utils/`：通用工具环境（日期、对齐、校验、IO 辅助等）。
* `notebooks/`：交互实验环境（Jupyter）。用于快速探索，不要求稳定接口。
* `scripts/`：命令行执行环境。提供批量运行入口，负责编排并调用 `lab/`。
* `output/`：结果落盘环境（运行时可写）。统一存放 csv/parquet/json/plot 等结果。
* `tests/`：测试环境。建议使用 pytest；优先 mock API，保证可复现与可回归。
* `docs/`：文档环境。存放架构说明、约束规范、设计决策记录。

---

## 10. 与其它模块关系

| 模块            | 作用 |
| ------------- | -- |
| KLineDB       | 数据 |
| KLineLab      | 研究 |
| KLineAlpha    | 因子 |
| KLineBacktest | 回测 |
| KLineDash     | 展示 |

依赖：

```
Lab → DB
Alpha → Lab
Backtest → Alpha
Dash → all
```

---

## 11. 编码规范

必须：

* Python
* API only
* no DB
* no collector
* no scheduler
* no trade engine
* 可复现
* 可缓存

建议：

* pandas
* numpy
* parquet
* matplotlib

---

## 12. 模块目标

KLineLab 支持：

* 长期量化研究
* 事件研究
* 因子发现
* 模式发现
* Alpha 输入
* Backtest 输入
* ML 数据集

KLineLab 是：

```
KLine 系统的研究核心模块
```

---

## 13. 开发者快速索引（Lab API）

本节用于快速定位 `lab/` 各子模块的核心入口方法，详细说明见 `lab/README.md`。

### 13.1 dataset（数据组织层）

- `get_universe(start, end, market='A') -> list[str]`
- `get_kline(symbol, start, end, freq='1d') -> DataFrame`
- `get_panel(symbols, start, end) -> dict[str, DataFrame]`
- `get_window(df, end_date, days) -> DataFrame`

说明：`dataset` 是 Lab 层唯一允许访问 `api` 的模块。

兼容性说明：
- 股票池接口按顺序兼容 `/universe`、`/symbols`、`/stocks`。
- 股票代码字段兼容 `symbol/ts_code/code/ticker/stock_code/sec_code`。
- K线请求参数兼容 `code` 与 `symbol`（优先 `code`，失败回退 `symbol`）。
- K线时间字段兼容 `date/trade_date/datetime/time/timestamp/ts/dt` 并标准化为 `date`。
- K线收盘字段兼容 `close/close_price/closePrice/adj_close/adjClose/c` 并标准化为 `close`。

### 13.2 feature（特征提取层）

- `Feature.extract(df) -> dict[str, float]`
- `extract_features(df) -> dict[str, float]`
- `extract_batch(samples) -> DataFrame`

### 13.3 event（事件检测层）

- `Event.detect(df) -> list[dict]`
- `BigMoveEvent.detect(df) -> list[dict]`
- `BreakoutEvent.detect(df) -> list[dict]`
- `EventEngine.run(df) -> list[dict]`
- `run_big_move(df, window=20, pct=0.30) -> list[dict]`
- `run_breakout(df, window=20) -> list[dict]`

### 13.4 stats（统计计算层）

- `summary(df) -> dict`
- `freq(df, top_k=10) -> DataFrame`
- `corr(df, method='pearson') -> DataFrame`
- `cluster(df, n_clusters=3, random_state=42) -> DataFrame`

### 13.5 pattern（高层编排层）

- `Pattern.run(start, end, symbols=None, **params)`
- `BigMovePattern.run(start, end, symbols=None, **params) -> dict`
- `run_big_move_pattern(...) -> dict`
- `run_panel(symbols, start, end) -> dict[str, DataFrame]`
- `run_single(symbol, start, end, detector, before=20) -> dict`

### 13.6 factor（因子计算层）

- `Factor.compute(df) -> Series`
- `MomentumFactor.compute(df) -> Series`
- `VolatilityFactor.compute(df) -> Series`
- `compute_factor(df) -> Series`

### 13.7 signal（信号生成层）

- `Signal.generate(df) -> Series`
- `ThresholdSignal.generate(df) -> Series`
- `RuleSignal.generate(df) -> Series`
- `generate_signal(df) -> Series`

### 13.8 regime（市场状态层）

- `RegimeDetector.detect(df) -> Series`
- `VolatilityRegime.detect(df) -> Series`
- `TrendRegime.detect(df) -> Series`
- `detect_regime(df) -> Series`

### 13.9 plot（可视化层）

- `Plotter.plot_kline(df)`
- `plot_kline(df, figsize=(10, 4))`
- `plot_stats_hist(df, column='close', bins=20)`
- `plot_big_move_pattern(start, end, symbol=None, **params)`

### 13.10 utils（通用工具层）

- `to_datetime(value) -> Timestamp`
- `ensure_datetime_column(df, column='date') -> DataFrame`
- `chunked(items, size) -> list[list[Any]]`
- `safe_float(value, default=nan) -> float`


### 13.11 scripts（命令行编排层）

- `python -m scripts.run_big_move_pattern --start ... --end ...`
- 关键参数：
  - `--window`：未来涨幅计算窗口（默认 5）
  - `--pct`：未来涨幅阈值（默认 0.30）
  - `--before`：事件前回看交易日（默认 20）
  - `--symbols`：逗号分隔股票池（可选）
  - `--symbols-file`：txt/csv 股票池文件（可选）
  - `--progress-step`：每 N 只股票打印一次进度（可选）
  - `--quiet`：关闭中间日志（可选）

输出：
- `events.csv`
- `features.csv`
- `pattern.json`

