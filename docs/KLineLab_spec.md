# KLineLab Lab 层模块规范（Codex执行规范）

## 1. 目标

定义目录：

```text
KLineLab/lab/
```

下所有模块的职责、依赖关系、接口规范。

本规范用于：

```text
CodeX / AI coding agent 自动生成代码
保证模块解耦
保证依赖方向正确
保证后续可扩展 pattern / factor / signal / regime
```

所有生成的代码必须遵守本规范。

## 2. 总依赖顺序（必须遵守）

```text
api → dataset → feature → event → stats → pattern → factor → signal → regime → plot
```

规则：

```text
上层可以依赖下层
下层禁止依赖上层
pattern 不允许调用 api
feature 不允许调用 dataset
stats 不允许请求数据
dataset 不允许计算指标
```

统一数据格式：

```text
K线数据 → pandas.DataFrame
多股票 → dict[str, DataFrame]
特征 → dict / DataFrame
样本 → list[DataFrame]
时间序列 → Series
```

## 3. 目录结构

```text
lab/

    dataset/
    feature/
    event/
    stats/
    pattern/
    factor/
    signal/
    regime/
    plot/
    utils/
```

每个模块必须包含：

```text
__init__.py
base.py
```

允许增加其它文件。

## 4. dataset 模块

### 职责

```text
加载数据
生成股票池
生成窗口
生成panel
组织数据
```

dataset 不允许计算指标。

### 允许依赖

```text
api.client
utils
pandas
```

### 禁止依赖

```text
feature
event
pattern
stats
```

### 接口规范

#### 股票池

```python
def get_universe(
    start: str,
    end: str,
    market: str = "A",
) -> list[str]:
    ...
```

#### K线

```python
def get_kline(
    symbol: str,
    start: str,
    end: str,
    freq: str = "1d",
) -> pd.DataFrame:
    ...
```

#### panel

```python
def get_panel(
    symbols: list[str],
    start: str,
    end: str,
) -> dict[str, pd.DataFrame]:
    ...
```

#### 时间窗口

```python
def get_window(
    df: pd.DataFrame,
    end_date,
    days: int,
) -> pd.DataFrame:
    ...
```

## 5. feature 模块

### 职责

```text
提取特征
技术指标
量价指标
趋势指标
波动率
形态指标
```

feature 不允许请求API。

### 允许依赖

```text
pandas
numpy
utils
```

### 禁止依赖

```text
dataset
event
pattern
api
stats
```

### 接口

```python
class Feature:

    def extract(
        self,
        df: pd.DataFrame,
    ) -> dict:
        raise NotImplementedError
```

```python
def extract_features(
    df: pd.DataFrame,
) -> dict:
    ...
```

```python
def extract_batch(
    samples: list[pd.DataFrame],
) -> pd.DataFrame:
    ...
```

## 6. event 模块

### 职责

```text
事件检测
涨停
大涨
突破
放量
连板
新高
```

### 允许依赖

```text
dataset
feature
utils
pandas
```

### 禁止依赖

```text
pattern
stats
signal
```

### 接口

```python
class Event:

    def detect(
        self,
        df: pd.DataFrame,
    ) -> list:
        raise NotImplementedError
```

示例：

```python
class BigMoveEvent(Event):

    def __init__(self, window: int, pct: float):
        ...

    def detect(self, df):
        ...
```

## 7. stats 模块

### 职责

```text
统计分析
均值
频率
分布
相关性
分组
聚类
```

stats 必须是纯计算模块。

### 允许依赖

```text
pandas
numpy
sklearn
```

### 禁止依赖

```text
dataset
event
pattern
api
```

### 接口

```python
def summary(df: pd.DataFrame) -> dict:
    ...
```

```python
def freq(df: pd.DataFrame) -> pd.DataFrame:
    ...
```

```python
def corr(df: pd.DataFrame) -> pd.DataFrame:
    ...
```

```python
def cluster(df: pd.DataFrame):
    ...
```

## 8. pattern 模块

### 职责

```text
模式研究
事件研究
窗口分析
特征统计
模式挖掘
```

pattern 是高层 orchestrator。

### 允许依赖

```text
dataset
event
feature
stats
utils
```

### 禁止依赖

```text
api
```

### 接口

```python
class Pattern:

    def run(
        self,
        start: str,
        end: str,
        symbols: list[str] | None = None,
        **params,
    ):
        raise NotImplementedError
```

示例

```python
class BigMovePattern(Pattern):

    def run(
        self,
        start,
        end,
        pct,
        window,
        before,
    ):
        ...
```

## 9. factor 模块

### 职责

```text
因子计算
alpha
技术因子
统计因子
```

### 允许依赖

```text
dataset
feature
stats
```

### 接口

```python
def compute_factor(
    df: pd.DataFrame,
) -> pd.Series:
    ...
```

## 10. signal 模块

### 职责

```text
交易信号
买卖规则
策略条件
```

### 允许依赖

```text
factor
feature
dataset
```

### 接口

```python
def generate_signal(
    df: pd.DataFrame,
) -> pd.Series:
    ...
```

## 11. regime 模块

### 职责

```text
市场状态
趋势
牛熊
波动率
周期
```

### 允许依赖

```text
dataset
feature
stats
```

### 接口

```python
def detect_regime(
    df: pd.DataFrame,
) -> pd.Series:
    ...
```

## 12. plot 模块

### 职责

```text
可视化
K线图
统计图
pattern图
```

### 允许依赖

```text
pattern
stats
dataset
matplotlib
```

### 接口

```python
def plot_kline(df):
    ...
```

## 13. utils 模块

### 职责

```text
工具函数
日期处理
日志
配置
通用方法
```

无限制。

## 14. Codex生成代码规则

生成代码时必须遵守：

```text
1. 严格按依赖顺序
2. 禁止反向 import
3. 使用 pandas DataFrame
4. 每个模块必须有 base.py
5. 所有函数必须有 type hint
6. dataset 是唯一允许访问 api 的模块
7. pattern 不允许访问 api
8. stats 不允许访问 dataset
9. feature 不允许访问 api
```
