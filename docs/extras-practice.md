<a id="pre-course"></a>
# 番外实操：代码说明与结果

| 讲 | 实操背景 | 代码与运行结果 |
|---|---|---|
| 第一讲：量化研究流程 | 收益与复利、因子和未来收益、Top N 等权、净值与回撤。原课件没有 Python 代码，以下是按课堂模拟数字编写的补充演示。 | [Notebook](../notebooks/extra01.formulas.ipynb) · [Python](../scripts/extra01_formulas.py) · [HTML](../results/html/extra01.formulas.html) |
| 第二讲：金融数据工程 | 先采集行情，再检查、清洗、构建历史特征和 SQLite 数据库；核对 pandas 与 SQL 的结果。 | [Notebook](../notebooks/extra02.executed.ipynb) · [完整示例代码](../scripts/extra02_examples.py) · [HTML](../results/html/extra02.executed.html) |

第二讲课件的全部 **12 段 Python 和 8 段 SQL** 已执行。表内编号对应原课件第几块代码；环境安装命令由本次 Python 环境代替。

| 原课件代码块 | 用途 | 结果入口 |
|---|---|---|
| 3 | Python 入门：建表、整列计算、查看维度 | [运行 Notebook](../notebooks/extra02.executed.ipynb) |
| 5—6 | AkShare 采集，字段转换，成交量从手转换为股 | [真实原始快照](../results/extras/lecture-02/pingan-snapshot-01/) |
| 7 | 读取 CSV，核对类型、缺失与日期范围 | [逐段输出表](../results/extras/lecture-02/examples/) |
| 8—9 | 识别完全重复、冲突键，检查 OHLC 和数值有效性 | [逐段输出表](../results/extras/lecture-02/examples/) |
| 10—12 | groupby、上一观测收益、MA5/MA20、历史信号 | [逐段输出表](../results/extras/lecture-02/examples/) |
| 13、16 | 连接 SQLite，用 pandas 和参数化查询读取行情 | [运行 Notebook](../notebooks/extra02.executed.ipynb) |
| 14—15、17—21、24 | 建表与索引，SELECT、GROUP BY、JOIN、LAG 和最新行查询 | [SQL 原文](../results/extras/lecture-02/classroom_queries.sql) · [查询结果](../results/extras/lecture-02/examples/sql_results.json) |
| 23 | 主键、排序、组内滞后与均线边界验收 | [运行 Notebook](../notebooks/extra02.executed.ipynb) |

完整实验：[原版 lab.py](../source/extras/lecture-02/lab.py) → [原始表](../results/extras/lecture-02/lab/raw_simulated.csv) → [清洗表](../results/extras/lecture-02/lab/clean_simulated.csv) / [隔离表](../results/extras/lecture-02/lab/quarantine_simulated.csv) → [特征表](../results/extras/lecture-02/lab/features_simulated.csv) → [SQLite 数据库](../results/extras/lecture-02/lab/research_simulated.sqlite)。81 条模拟原始记录分为 73 条干净记录、8 条隔离记录，[10 项质量检查](../results/extras/lecture-02/lab/quality_report.json)全部通过。

真实行情：[原版采集脚本](../source/extras/lecture-02/collect_akshare.py)已直接联网获取中国平安 2025-06-20 至 2025-07-04 的原始价与后复权数据，各 11 行。随后接口限流，课堂采集短例回放这一批已保存的真实快照；采集参数、时间与校验值见 [manifest](../results/extras/lecture-02/pingan-snapshot-01/manifest.json)。

重跑两讲：`python scripts/reproduce_extras.py`。已保存行情会被校验后复用；完整执行记录见 [execution.json](../results/extras/execution.json)。

<a id="extra-03"></a>
## 第 3 讲：因子构建与特征预处理

计算 MOM20、VOL20、TURN20，按日期进行 MAD、Z-score 和方向处理。

| 内容 | 入口 |
|---|---|
| 完整实验 | [factor_lab.py](../extras/lecture-03/factor_lab.py) |
| 课件逐段 Python | [classroom_examples.py](../extras/lecture-03/classroom_examples.py)；部分片段依赖前文变量 |
| 绘图 | [plot_factors.py](../extras/lecture-03/plot_factors.py) |
| 已执行结果与图表 | [Notebook](../notebooks/extra03.executed.ipynb) · [HTML](../results/html/extra03.html) |
| 全部结果表 | [lab/](../results/extras/lecture-03/lab/) |
| 单独图表 | [figures/](../results/extras/lecture-03/figures/) |
| 质量检查 | [quality_report.json](../results/extras/lecture-03/lab/quality_report.json) |

<a id="extra-04"></a>
## 第 4 讲：因子有效性检验与基础统计

构建未来收益标签，计算 Rank IC、ICIR 和五分组收益，检查时间切分。

| 内容 | 入口 |
|---|---|
| 完整实验 | [evaluation_lab.py](../extras/lecture-04/evaluation_lab.py) |
| 课件逐段 Python | [classroom_examples.py](../extras/lecture-04/classroom_examples.py)；部分片段依赖前文变量 |
| 绘图 | [plot_evaluation.py](../extras/lecture-04/plot_evaluation.py) |
| 已执行结果与图表 | [Notebook](../notebooks/extra04.executed.ipynb) · [HTML](../results/html/extra04.html) |
| 全部结果表 | [lab/](../results/extras/lecture-04/lab/) |
| 单独图表 | [figures/](../results/extras/lecture-04/figures/) |
| 质量检查 | [quality_report.json](../results/extras/lecture-04/lab/quality_report.json) |

<a id="extra-05"></a>
## 第 5 讲：多因子策略与回测

将因子得分转为目标持仓，模拟下一期开盘成交、费用、净值和回撤。

| 内容 | 入口 |
|---|---|
| 完整实验 | [backtest_lab.py](../extras/lecture-05/backtest_lab.py) |
| 课件逐段 Python | [classroom_examples.py](../extras/lecture-05/classroom_examples.py)；部分片段依赖前文变量 |
| 绘图 | [plot_backtest.py](../extras/lecture-05/plot_backtest.py) |
| 已执行结果与图表 | [Notebook](../notebooks/extra05.executed.ipynb) · [HTML](../results/html/extra05.html) |
| 全部结果表 | [lab/](../results/extras/lecture-05/lab/) |
| 单独图表 | [figures/](../results/extras/lecture-05/figures/) |
| 质量检查 | [quality_report.json](../results/extras/lecture-05/lab/quality_report.json) |

[返回仓库首页](../README.md)
