# lab 模块说明

本目录按 `docs/KLineLab_spec.md` 组织，满足以下约束：

- 每个子模块包含 `__init__.py` 与 `base.py`
- 统一使用 `pandas.DataFrame / Series`
- 禁止反向依赖（遵循 spec 依赖顺序）

## 子模块与方法说明

### dataset

文件：`lab/dataset/base.py`、`lab/dataset/service.py`

- `DatasetProvider.get_universe(start, end, market='A') -> list[str]`
  - 抽象接口。返回给定区间和市场的股票池。
- `DatasetProvider.get_kline(symbol, start, end, freq='1d') -> DataFrame`
  - 抽象接口。返回单标的 K 线数据。
- `DatasetProvider.get_panel(symbols, start, end) -> dict[str, DataFrame]`
  - 抽象接口。返回多标的 panel 映射。
- `DatasetProvider.get_window(df, end_date, days) -> DataFrame`
  - 抽象接口。返回指定结束日期向前窗口数据。
- `get_universe(start, end, market='A', api=None) -> list[str]`
  - 服务实现。调用 API 读取股票池，兼容不同返回结构。
- `get_kline(symbol, start, end, freq='1d', api=None) -> DataFrame`
  - 服务实现。获取并标准化单标的 K 线数据（请求参数兼容 `code/symbol`）。
- `get_panel(symbols, start, end, api=None) -> dict[str, DataFrame]`
  - 服务实现。批量拉取并构建 `symbol -> DataFrame`。
- `get_window(df, end_date, days) -> DataFrame`
  - 服务实现。截取 `end_date` 之前（含当天）的末尾 `days` 行。
- `_extract_symbols(payload) -> list[str]`
  - 内部方法。兼容多种股票池返回结构与字段名。
- `_normalize_rows(payload) -> list[dict]`
  - 内部方法。兼容 `list` / `{data:...}` / `{items:...}`。
- `_normalize_kline_columns(df) -> DataFrame`
  - 内部方法。标准化 `date/close` 字段，兼容 `trade_date` 等别名。
- `_to_frame(rows) -> DataFrame`
  - 内部方法。统一 DataFrame 转换、字段标准化、时间排序。

### feature

文件：`lab/feature/base.py`、`lab/feature/service.py`

- `Feature.extract(df) -> dict[str, float]`
  - 抽象接口。单样本特征提取。
- `BasicFeature.extract(df) -> dict[str, float]`
  - 默认实现。计算 `return_1d`、`return_5d`、`volatility_5`、`ma_distance_5`。
- `extract_features(df) -> dict[str, float]`
  - 函数接口。调用默认提取器输出一组特征。
- `extract_batch(samples) -> DataFrame`
  - 批量接口。对样本列表逐个提取并合并成表。
- `_validate_input(df)`
  - 内部方法。校验必需列（当前为 `close`）。
- `_to_float(value) -> float`
  - 内部方法。统一数值转换。

### event

文件：`lab/event/base.py`、`lab/event/finder.py`、`lab/event/window.py`、`lab/event/stats.py`、`lab/event/engine.py`

- `Event.detect(df) -> list[dict[str, Any]]`
  - 抽象接口。输入单标的 DataFrame，输出事件列表。
- `BigMoveEvent.detect(df) -> list[dict]`
  - 事件实现。检测未来窗口涨幅达到阈值的事件。
- `BreakoutEvent.detect(df) -> list[dict]`
  - 事件实现。检测突破前高事件。
- `future_max_return(close, window) -> Series`
  - 窗口函数。计算向前窗口最大收益率。
- `breakout_flag(close, window) -> Series`
  - 窗口函数。计算突破布尔标记。
- `to_frame(events) -> DataFrame`
  - 统计函数。事件列表转表并按日期排序。
- `summary(events) -> dict`
  - 统计函数。输出事件计数与事件类型分布。
- `EventEngine.run(df) -> list[dict]`
  - 编排器。执行一个或多个 detector 并合并结果。
- `EventEngine.run_frame(df) -> DataFrame`
  - 编排器。返回 DataFrame 形式事件结果。
- `EventEngine.run_summary(df) -> dict`
  - 编排器。返回事件摘要统计。
- `run_big_move(df, window=20, pct=0.30) -> list[dict]`
  - 便捷函数。仅运行大涨事件。
- `run_breakout(df, window=20) -> list[dict]`
  - 便捷函数。仅运行突破事件。
- `_validate_frame(df)`
  - 内部方法。校验事件检测必需列。

### stats

文件：`lab/stats/base.py`、`lab/stats/service.py`

- `StatsAnalyzer.run(df) -> Any`
  - 抽象接口。统计分析器统一入口。
- `SummaryAnalyzer.run(df) -> dict`
  - 实现。返回数值列摘要统计。
- `FrequencyAnalyzer.run(df) -> DataFrame`
  - 实现。返回频次统计表。
- `CorrelationAnalyzer.run(df) -> DataFrame`
  - 实现。返回相关系数矩阵。
- `ClusterAnalyzer.run(df) -> DataFrame`
  - 实现。返回聚类后的数据与标签。
- `summary(df) -> dict`
  - 函数接口。数值列描述统计与分位点。
- `freq(df, top_k=10) -> DataFrame`
  - 函数接口。各列 top-k 频次统计。
- `corr(df, method='pearson') -> DataFrame`
  - 函数接口。相关性矩阵。
- `cluster(df, n_clusters=3, random_state=42) -> DataFrame`
  - 函数接口。KMeans 聚类。
- `_numeric_frame(df) -> DataFrame`
  - 内部方法。抽取并校验数值列。

### pattern

文件：`lab/pattern/base.py`、`lab/pattern/service.py`

- `Pattern.run(start, end, symbols=None, **params) -> Any`
  - 抽象接口。高层模式研究编排入口。
- `BigMovePattern.run(start, end, symbols=None, **params) -> dict`
  - 实现。执行股票池加载、事件检测、窗口样本构建、特征提取、结果汇总。
- `run_big_move_pattern(start, end, pct=0.30, window=20, before=20, symbols=None) -> dict`
  - 便捷函数。运行大涨模式研究。
- `run_panel(symbols, start, end) -> dict[str, DataFrame]`
  - 便捷函数。构建 pattern 工作流输入 panel。
- `run_single(symbol, start, end, detector, before=20) -> dict`
  - 便捷函数。单标的事件检测 + 事件前窗口特征提取。

### factor

文件：`lab/factor/base.py`、`lab/factor/service.py`

- `Factor.compute(df) -> Series`
  - 抽象接口。因子计算统一入口。
- `MomentumFactor.compute(df) -> Series`
  - 实现。计算动量因子（N 日收益率）。
- `VolatilityFactor.compute(df) -> Series`
  - 实现。计算波动率因子（滚动收益标准差）。
- `compute_factor(df) -> Series`
  - 规范接口。默认复合因子（`momentum - volatility`）。
- `compute_factor_meta(df) -> dict`
  - 辅助函数。输出特征快照与 close 摘要统计。
- `_validate_input(df)`
  - 内部方法。校验必需列。

### signal

文件：`lab/signal/base.py`、`lab/signal/service.py`

- `Signal.generate(df) -> Series`
  - 抽象接口。信号生成统一入口。
- `ThresholdSignal.generate(df) -> Series`
  - 实现。基于因子阈值的二值信号。
- `RuleSignal.generate(df) -> Series`
  - 实现。结合因子与特征（`ma_distance_5`）的规则信号。
- `generate_signal(df) -> Series`
  - 规范接口。默认信号生成函数。
- `generate_signal_frame(df) -> DataFrame`
  - 辅助函数。返回含 `signal` 列的数据表。
- `summarize_signal(df) -> dict`
  - 辅助函数。输出信号分布与激活比例。
- `_validate_input(df)`
  - 内部方法。校验必需列。

### regime

文件：`lab/regime/base.py`、`lab/regime/service.py`

- `RegimeDetector.detect(df) -> Series`
  - 抽象接口。市场状态识别统一入口。
- `VolatilityRegime.detect(df) -> Series`
  - 实现。按滚动波动率中位数划分 `high_vol/low_vol/unknown`。
- `TrendRegime.detect(df) -> Series`
  - 实现。按均线相对位置划分 `up_trend/down_trend/unknown`。
- `detect_regime(df) -> Series`
  - 规范接口。默认状态识别函数。
- `detect_regime_frame(df) -> DataFrame`
  - 辅助函数。返回附带 `regime` 列的数据表。
- `summarize_regime(df) -> dict`
  - 辅助函数。输出状态分布、close 摘要与特征快照。
- `_validate_input(df)`
  - 内部方法。校验必需列。

### plot

文件：`lab/plot/base.py`、`lab/plot/service.py`

- `Plotter.plot_kline(df)`
  - 抽象接口。K 线/收盘价可视化入口。
- `MatplotlibPlotter.plot_kline(df)`
  - 实现。matplotlib 版本绘图。
- `plot_kline(df, figsize=(10, 4))`
  - 规范接口。绘制 `date-close` 折线图。
- `plot_stats_hist(df, column='close', bins=20)`
  - 辅助函数。绘制列分布直方图。
- `plot_kline_by_symbol(symbol, start, end)`
  - 辅助函数。通过 dataset 拉数并画图。
- `plot_big_move_pattern(start, end, symbol=None, **params)`
  - 辅助函数。运行 pattern 并绘制事件 close 分布。
- `summarize_plot_input(df) -> dict`
  - 辅助函数。绘图前输入摘要。
- `_validate_kline(df)`
  - 内部方法。校验绘图必需列。

### utils

文件：`lab/utils/base.py`、`lab/utils/service.py`

- `Formatter.format(payload) -> str`
  - 抽象接口。通用格式化器。
- `JsonLikeFormatter.format(payload) -> str`
  - 实现。稳定字符串格式化。
- `to_datetime(value) -> Timestamp`
  - 工具函数。统一时间转换。
- `ensure_datetime_column(df, column='date') -> DataFrame`
  - 工具函数。将指定列转换为 datetime。
- `chunked(items, size) -> list[list[Any]]`
  - 工具函数。列表按固定大小分块。
- `safe_float(value, default=nan) -> float`
  - 工具函数。安全浮点转换，失败返回默认值。

## 说明

当前为可执行骨架（skeleton），包含最小可运行实现与基础测试样例，便于后续逐步替换为正式业务逻辑。
