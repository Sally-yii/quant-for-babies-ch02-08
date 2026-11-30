# Quant-for-babies：代码与实操

按原教程顺序整理课程内容、实操背景和代码入口。第 1—8 章与番外第 1—5 讲的代码、课件和运行结果集中在这里；背景说明集中在本 README，重要公式、变量含义和知识点放在 Notebook 对应代码块之前的 Markdown 单元中。

[主线课程](#chapter-index) · [番外五讲](#pre-course) · [直接看运行结果](notebooks/README.md) · [查找文件](#files)

## 目录

- [教程内容概述](#course-overview)
- [第 1—8 章：代码与实操目录](#chapter-index)
  - [第 1 章：什么是量化金融](#chapter-01) · [背景](#ch01-background) · [代码块](#ch01-blocks) · [结果](#ch01-results)
  - [第 2 章：你的第一个量化实验](#chapter-02) · [背景](#ch02-background) · [代码块](#ch02-blocks) · [结果](#ch02-results)
  - [第 3 章：移动平均线策略](#chapter-03) · [背景](#ch03-background) · [代码块](#ch03-blocks) · [结果](#ch03-results)
  - [第 4 章：策略回测](#chapter-04) · [背景](#ch04-background) · [代码块](#ch04-blocks) · [结果](#ch04-results)
  - [第 5 章：理解波动率](#chapter-05) · [背景](#ch05-background) · [代码块](#ch05-blocks) · [结果](#ch05-results)
  - [第 6 章：夏普比率与 Beta](#chapter-06) · [背景](#ch06-background) · [代码块](#ch06-blocks) · [结果](#ch06-results)
  - [第 7 章：最大回撤与仓位管理](#chapter-07) · [背景](#ch07-background) · [代码块](#ch07-blocks) · [结果](#ch07-results)
  - [第 8 章：多标的组合与相关性](#chapter-08) · [背景](#ch08-background) · [代码块](#ch08-blocks) · [结果](#ch08-results)
- [番外第 1—5 讲：前期培训](#pre-course)
- [补充实操](#extra-practice)
- [文件位置与重跑](#files)
- [数据与计算口径](#data-notes)

<a id="course-overview"></a>
## 教程内容概述

原教程：[ThreshoLdnnis/Quant-for-babies](https://github.com/ThreshoLdnnis/Quant-for-babies)。主线从数据和收益率出发，经过交易规则与回测，再进入风险度量、仓位和组合。

| 阶段 | 章节 | 核心内容 | 入口 |
|---|---|---|---|
| 量化入门 | 1 · 什么是量化金融 | 用数据检验想法；随机模拟；第一次获取行情 | [本仓库实操](#chapter-01) |
| 量化入门 | 2 · 你的第一个量化实验 | OHLCV、日收益、累计收益与分布 | [本仓库实操](#chapter-02) |
| 量化入门 | 3 · 移动平均线策略 | 均线、交叉、买卖信号 | [本仓库实操](#chapter-03) |
| 量化入门 | 4 · 策略回测 | 持仓、收益、净值、胜率与回撤 | [本仓库实操](#chapter-04) |
| 风险与组合 | 5 · 理解波动率 | 收益波动、标准差、年化和多票比较 | [本仓库实操](#chapter-05) |
| 风险与组合 | 6 · 夏普比率与 Beta | 风险调整收益与相对基准的敏感度 | [本仓库实操](#chapter-06) |
| 风险与组合 | 7 · 最大回撤与仓位管理 | 历史高点回落、仓位与净值路径 | [本仓库实操](#chapter-07) |
| 风险与组合 | 8 · 多标的组合与相关性 | 共同样本、相关性、等权组合与基准 | [本仓库实操](#chapter-08) |


番外五讲从研究流程、数据工程延伸到因子、有效性检验和策略回测，见[番外实操目录](#pre-course)。

后续规划包括 AI 预测、XGBoost、LSTM、Transformer、多因子选股和 AI 量化系统；以[原教程规划](https://github.com/ThreshoLdnnis/Quant-for-babies/blob/main/docs/ROADMAP.md)为准。

<a id="chapter-index"></a>
## 第 1—8 章：代码与实操目录

点击章节查看背景；点击“代码块”查看每段代码的用途；点击“运行结果”直接看已执行的 Notebook。

| 章 | 代码块说明 | 完整代码 | 运行结果 |
|---|---|---|---|
| [第 1 章 · 什么是量化金融](#chapter-01) | [查看](#ch01-blocks) | [Python](scripts/ch01_original.py) | [Notebook](notebooks/ch01.snapshot.ipynb) |
| [第 2 章 · 你的第一个量化实验](#chapter-02) | [查看](#ch02-blocks) | [Python](scripts/ch02_original.py) | [Notebook](notebooks/ch02.snapshot.ipynb) |
| [第 3 章 · 移动平均线策略](#chapter-03) | [查看](#ch03-blocks) | [Python](scripts/ch03_original.py) | [Notebook](notebooks/ch03.snapshot.ipynb) |
| [第 4 章 · 策略回测](#chapter-04) | [查看](#ch04-blocks) | [Python](scripts/ch04_original.py) | [Notebook](notebooks/ch04.snapshot.ipynb) |
| [第 5 章 · 理解波动率](#chapter-05) | [查看](#ch05-blocks) | [Python](scripts/ch05_original.py) | [Notebook](notebooks/ch05.snapshot.ipynb) |
| [第 6 章 · 夏普比率与 Beta](#chapter-06) | [查看](#ch06-blocks) | [Python](scripts/ch06_original.py) | [Notebook](notebooks/ch06.snapshot.ipynb) |
| [第 7 章 · 最大回撤与仓位管理](#chapter-07) | [查看](#ch07-blocks) | [Python](scripts/ch07_original.py) | [Notebook](notebooks/ch07.snapshot.ipynb) |
| [第 8 章 · 多标的组合与相关性](#chapter-08) | [查看](#ch08-blocks) | [Python](scripts/ch08_original.py) | [Notebook](notebooks/ch08.snapshot.ipynb) |


<a id="pre-course"></a>
## 番外第 1—5 讲：前期培训

[番外完整目录](extras/README.md) · [逐段代码与实操说明](docs/extras-practice.md)

| 讲 | 实操背景 | 代码 | 运行结果 |
|---|---|---|---|
| 1 · 量化研究流程 | 研究问题、收益与复利、因子、Top N 等权与净值。 | [公式补充](scripts/extra01_formulas.py) · [课件](extras/lecture-01/index.html) | [Notebook](notebooks/extra01.formulas.ipynb) |
| 2 · Python、pandas 与 SQL 数据工程 | 采集行情，清洗重复与异常，计算历史特征，用 SQLite/SQL 核对结果。 | [完整实验](extras/lecture-02/lab.py) · [行情采集](extras/lecture-02/collect_akshare.py) · [课件](extras/lecture-02/index.html) | [Notebook](notebooks/extra02.executed.ipynb) |
| 3 · 因子构建与特征预处理 | 计算 MOM20、VOL20、TURN20，按日期进行 MAD、Z-score 和方向处理。 | [完整实验](extras/lecture-03/factor_lab.py) · [绘图](extras/lecture-03/plot_factors.py) · [课件](extras/lecture-03/index.html) | [Notebook](notebooks/extra03.executed.ipynb) |
| 4 · 因子有效性检验与基础统计 | 构建未来收益标签，计算 Rank IC、ICIR 和五分组收益，检查时间切分。 | [完整实验](extras/lecture-04/evaluation_lab.py) · [绘图](extras/lecture-04/plot_evaluation.py) · [课件](extras/lecture-04/index.html) | [Notebook](notebooks/extra04.executed.ipynb) |
| 5 · 多因子策略与回测 | 将因子得分转为目标持仓，模拟下一期开盘成交、费用、净值和回撤。 | [完整实验](extras/lecture-05/backtest_lab.py) · [绘图](extras/lecture-05/plot_backtest.py) · [课件](extras/lecture-05/index.html) | [Notebook](notebooks/extra05.executed.ipynb) |

第一讲为补充公式演示；第二讲含完整 Python/SQL 示例与清洗实验；第三至五讲已运行原版核心实验和绘图。原课件、全部代码片段、依赖与打包脚本均已收录。第三至五讲输入为固定模拟数据，结果表和图表见 [results/extras/](results/extras/)。

<a id="chapter-01"></a>
## 第 1 章：什么是量化金融

<a id="ch01-background"></a>
### 实操背景

把投资想法写成可以检验的规则。先用模拟市场比较策略，再认识随机路径、复利和仓位，最后读取真实行情。每个重要代码块前都有 Markdown 公式、变量含义和知识点。

<a id="ch01-blocks"></a>
### 代码块说明

| 代码块 | 实操用途 |
|---|---|
| [01 · 策略比较](scripts/ch01_original.py#L4-L59) | 用同一条模拟行情比较均线规则、随机买卖与买入持有；信号滞后一日再记收益。 |
| [02 · 模拟股价与均线](scripts/ch01_original.py#L63-L99) | 固定随机种子生成 120 个价格，计算 MA5/MA20；区分最低价与最大回撤。 |
| [03 · 随机路径与时间规律](scripts/ch01_original.py#L103-L179) | 模拟 50 条价格路径，观察终点分布及价格标准差随时间变化。 |
| [04 · 概率优势与凯利比例](scripts/ch01_original.py#L183-L272) | 比较无优势、有优势适度仓位和有优势重仓的资金路径；解释 4% 的来源。 |
| [05 · 真实 AAPL 行情](scripts/ch01_original.py#L276-L308) | 读取本仓库六个月真实日线快照，展示最后五行、收盘价与成交量。 |

原章 Markdown 中的 MA5 Python 示例也已执行；[C++ 对照片段](source/ch01_ma5.cpp)保留源码，本次未重新编译。原章中的统计表述与模拟边界在 Notebook 代码块前说明。

<a id="ch01-results"></a>
### 运行结果

[代码、公式与全部输出](notebooks/ch01.snapshot.ipynb) · [HTML 报告](results/html/ch01.html) · [42 项核验](results/ch01_verification.json) · [随机游走交互演示](interactive/brownian-random-walk.html)

表格：[三种策略](results/tables/ch01/01_strategy_comparison.csv) · [模拟均线](results/tables/ch01/02_simulated_ma.csv) · [50 条价格路径](results/tables/ch01/03_random_walk_paths.csv) · [凯利汇总](results/tables/ch01/04_kelly_summary.csv) · [AAPL 行情](results/tables/ch01/05_AAPL_6mo.csv) · [MA5 示例](results/tables/ch01/06_markdown_ma5.csv)。

图表：[策略比较](results/figures/ch01_01.png) · [模拟均线](results/figures/ch01_02.png) · [随机路径](results/figures/ch01_03.png) · [凯利仓位](results/figures/ch01_04.png) · [AAPL](results/figures/ch01_05.png)。

[返回章节目录](#chapter-index)

<a id="chapter-02"></a>
## 第 2 章：你的第一个量化实验

<a id="ch02-background"></a>
### 实操背景

先把股票日线读成可分析的表格，再把价格变化转换为收益率。围绕 AAPL 认识 OHLCV，最后用 AAPL、TSLA、NVDA 比较收益分布和波动。

<a id="ch02-blocks"></a>
### 代码块说明

每个名称都链接到完整 Python 文件中的对应行。

| 代码块 | 实操用途 |
|---|---|
| [01 · 环境准备](scripts/ch02_original.py#L4-L16) | 导入 NumPy、pandas、Matplotlib 和 yfinance，设置中文字体。 |
| [02 · 获取 AAPL 日线](scripts/ch02_original.py#L20-L30) | 下载约一年行情、删除缺失行，查看数据形状和前五行。 |
| [03 · 收盘价与成交量](scripts/ch02_original.py#L34-L51) | 绘制价格折线和成交量柱状图，先观察行情的整体变化。 |
| [04 · 最近八天 OHLC](scripts/ch02_original.py#L55-L83) | 把每日开盘、最高、最低和收盘画出来，理解一根日线包含什么。 |
| [05 · 手算收益率](scripts/ch02_original.py#L87-L91) | 用 100→110 的例子计算 10%，对应收益率公式。 |
| [06 · 批量计算日收益](scripts/ch02_original.py#L95-L106) | 使用 pct_change()，并将最后一天的结果与手算值核对。 |
| [07 · 日收益曲线与分布](scripts/ch02_original.py#L110-L136) | 用时间曲线看波动发生的时间，用直方图看常见涨跌幅。 |
| [08 · 累计收益](scripts/ch02_original.py#L140-L153) | 连乘每日 1+r，画出这段样本累计涨跌。 |
| [09 · 三只股票波动统计](scripts/ch02_original.py#L157-L175) | 获取 AAPL、TSLA、NVDA 的收益，按日标准差比较波动。 |
| [10 · 三票收益与波动图](scripts/ch02_original.py#L179-L203) | 将三条收益序列和标准差柱状图放在一起比较。 |
| [11 · 三票收益直方图](scripts/ch02_original.py#L207-L219) | 使用并排直方图观察不同股票收益分布的宽度与尾部。 |

<a id="ch02-results"></a>
### 运行结果

[代码与全部输出](notebooks/ch02.snapshot.ipynb) · [HTML 报告](results/html/ch02.html)


表格：[日线行情](results/tables/ch02/cell005_aapl.csv) · [收盘价与日收益](results/tables/ch02/cell011_df.csv) · [波动率排名](results/tables/ch02/cell016_vol.csv) · [累计收益序列](results/tables/ch02/cell014_cum_return.csv)。


图表：[价格与成交量](results/figures/ch02_01.png) · [日收益与直方图](results/figures/ch02_03.png) · [三票收益分布](results/figures/ch02_06.png)。


[返回章节目录](#chapter-index)


<a id="chapter-03"></a>
## 第 3 章：移动平均线策略

<a id="ch03-background"></a>
### 实操背景

先用模拟行情区分趋势与噪声，再计算 MA5/MA20，检测交叉并生成持仓信号。原章提供美股和 A 股两套数据分支；本次两段均执行，后续原始图使用后运行的茅台（600519）分支。

<a id="ch03-blocks"></a>
### 代码块说明

每个名称都链接到完整 Python 文件中的对应行。

| 代码块 | 实操用途 |
|---|---|
| [01 · 环境与参数](scripts/ch03_original.py#L4-L20) | 导入库，设定股票代码和行情长度。 |
| [02 · 模拟市场状态](scripts/ch03_original.py#L24-L50) | 生成上涨、下跌和横盘三段行情，给趋势与噪声建立直观对照。 |
| [03 · 价格与 MA20](scripts/ch03_original.py#L54-L67) | 在模拟价格上计算 20 日均线，比较原始走势与平滑结果。 |
| [04 · 美股数据分支](scripts/ch03_original.py#L71-L81) | 获取 AAPL 收盘价，计算 MA5 与 MA20。 |
| [05 · A 股数据分支](scripts/ch03_original.py#L85-L133) | 依次尝试 AkShare 数据接口，整理茅台行情并计算两条均线。 |
| [06 · 价格与双均线](scripts/ch03_original.py#L136-L147) | 把收盘价、MA5、MA20 画在同一张图上。 |
| [07 · 交叉检测](scripts/ch03_original.py#L151-L162) | 根据两条均线的差识别金叉和死叉，列出最近发生日期。 |
| [08 · 标注交叉位置](scripts/ch03_original.py#L166-L188) | 在均线图上标出交叉点，并给两线之间的区域着色。 |
| [09 · 形成交易规则](scripts/ch03_original.py#L192-L204) | 将 MA5>MA20 转成 0/1 信号，标记买卖动作和持有天数。 |
| [10 · 买卖点与仓位图](scripts/ch03_original.py#L208-L240) | 将价格、买卖标记及持仓状态合并显示。 |
| [11 · 最近六个月放大](scripts/ch03_original.py#L244-L263) | 截取最近一段行情，查看均线和信号的细节。 |

<a id="ch03-results"></a>
### 运行结果

[代码与全部输出](notebooks/ch03.snapshot.ipynb) · [HTML 报告](results/html/ch03.html)


表格：[完整均线和信号表](results/tables/ch03/cell017_df.csv)。


图表：[模拟市场状态](results/figures/ch03_01.png) · [金叉与死叉](results/figures/ch03_04.png) · [买卖点与持仓](results/figures/ch03_05.png)。


[返回章节目录](#chapter-index)


<a id="chapter-04"></a>
## 第 4 章：策略回测

<a id="ch04-background"></a>
### 实操背景

把双均线信号转换为每日仓位和策略收益，再与 AAPL 买入持有及 SPY 基准比较。原例使用两年样本，不计交易成本；日收益按滞后仓位记账。

<a id="ch04-blocks"></a>
### 代码块说明

每个名称都链接到完整 Python 文件中的对应行。

| 代码块 | 实操用途 |
|---|---|
| [01 · 环境与回测参数](scripts/ch04_original.py#L4-L20) | 指定 AAPL、SPY 和两年样本。 |
| [02 · 建立仓位与动作](scripts/ch04_original.py#L24-L46) | 计算均线和信号，用 shift(1) 生成仓位，再识别仓位变化。 |
| [03 · 展示持仓时间](scripts/ch04_original.py#L50-L73) | 将价格、均线和实际使用的持仓状态画在一起。 |
| [04 · 计算收益和净值](scripts/ch04_original.py#L77-L104) | 计算策略收益，接入 SPY，并生成策略、持有、大盘三条净值。 |
| [05 · 三条净值对比](scripts/ch04_original.py#L108-L125) | 直接比较同一段样本中三种方法的累计表现。 |
| [06 · 最近十二个月放大](scripts/ch04_original.py#L129-L142) | 观察回测最后一年的局部表现。 |
| [07 · 交易回合与胜率](scripts/ch04_original.py#L146-L180) | 按买入到卖出的完整回合统计盈亏，列出交易记录。 |
| [08 · 最大回撤](scripts/ch04_original.py#L184-L207) | 计算净值相对历史峰值的跌幅，展示策略回撤曲线。 |

<a id="ch04-results"></a>
### 运行结果

[代码与全部输出](notebooks/ch04.snapshot.ipynb) · [HTML 报告](results/html/ch04.html)


表格：[持仓、日收益与三条净值](results/tables/ch04/cell009_df.csv) · [调仓动作表](results/tables/ch04/cell006_trades.csv)。


图表：[三条净值](results/figures/ch04_02.png) · [策略回撤](results/figures/ch04_04.png)。


[返回章节目录](#chapter-index)


<a id="chapter-05"></a>
## 第 5 章：理解波动率

<a id="ch05-background"></a>
### 实操背景

从“最终涨幅相同、持有路径不同”的例子出发，用日收益标准差衡量波动，再做年化、多标的比较和净值模拟。

<a id="ch05-blocks"></a>
### 代码块说明

每个名称都链接到完整 Python 文件中的对应行。

| 代码块 | 实操用途 |
|---|---|
| [01 · 环境与取价函数](scripts/ch05_original.py#L4-L29) | 设置年化交易日数，并兼容单标的和多标的取价格式。 |
| [02 · 相同终点的两条路径](scripts/ch05_original.py#L32-L58) | 构造平稳和剧烈波动的价格路径，对比最终涨幅。 |
| [03 · 路径与回落区域](scripts/ch05_original.py#L61-L84) | 分开展示两只模拟股票，并标出从高点回落的区域。 |
| [04 · AAPL 收益分布](scripts/ch05_original.py#L87-L115) | 计算真实行情的日收益和累计收益，绘制收益直方图。 |
| [05 · 标准差衡量波动](scripts/ch05_original.py#L118-L135) | 比较玩具路径和 AAPL 的日收益标准差。 |
| [06 · 三票年化波动](scripts/ch05_original.py#L138-L180) | 计算 AAPL、TSLA、NVDA 的日波动和年化波动并排序。 |
| [07 · 不同波动的净值模拟](scripts/ch05_original.py#L183-L228) | 设定相同日均值、不同波动，模拟净值与回撤。 |
| [08 · 风险收益散点](scripts/ch05_original.py#L231-L277) | 比较八只标的与两个虚构选项的收益、波动位置。 |
| [09 · 记录个人选择](scripts/ch05_original.py#L280-L285) | 保留可自行填写的选择及理由变量。 |
| [10 · 挑战代码](scripts/ch05_original.py#L288-L322) | 计算 AMD 波动，加入 MSFT 比较并绘图，再对候选标的排名。 |

<a id="ch05-results"></a>
### 运行结果

[代码与全部输出](notebooks/ch05.snapshot.ipynb) · [HTML 报告](results/html/ch05.html)


表格：[三票波动率表](results/tables/ch05/cell022_vol_table.csv) · [八只股票的收益序列](results/tables/ch05/cell030_exp_rets.csv)。


图表：[相同终点、不同路径](results/figures/ch05_01.png) · [三票年化波动](results/figures/ch05_04.png) · [风险收益散点](results/figures/ch05_06.png)。


[返回章节目录](#chapter-index)


<a id="chapter-06"></a>
## 第 6 章：夏普比率与 Beta

<a id="ch06-background"></a>
### 实操背景

原始收益较高时，还要比较承担的波动和相对大盘的暴露。本章以 SPY 为基准，在约三年共同样本上计算收益、波动、近似 Sharpe 和 Beta；无风险年利率设为 4%。

<a id="ch06-blocks"></a>
### 代码块说明

每个名称都链接到完整 Python 文件中的对应行。

| 代码块 | 实操用途 |
|---|---|
| [01 · 定义指标函数](scripts/ch06_original.py#L4-L52) | 封装年化收益、年化波动、近似 Sharpe 和两种 Beta 算法。 |
| [02 · 下载并计算指标](scripts/ch06_original.py#L56-L122) | 对齐十只标的，生成收益、波动和 Sharpe 汇总表。 |
| [03 · 风险收益散点](scripts/ch06_original.py#L126-L174) | 用横轴波动、纵轴收益展示十只标的的位置。 |
| [04 · Beta 双算法核对](scripts/ch06_original.py#L178-L195) | 分别使用 NumPy 和 pandas 计算相对 SPY 的 Beta。 |
| [05 · 收益分布统计](scripts/ch06_original.py#L199-L207) | 用 statistics 查看 AAPL 的均值、中位数、标准差与极端日收益。 |

<a id="ch06-results"></a>
### 运行结果

[代码与全部输出](notebooks/ch06.snapshot.ipynb) · [HTML 报告](results/html/ch06.html)

[原 AkShare 接口联网运行版本](notebooks/ch06.native.ipynb)


表格：[收益、波动与近似 Sharpe](results/tables/ch06/cell005_metrics.csv) · [Beta 对照](results/tables/ch06/cell009_beta_df.csv)。


图表：[十只标的风险收益散点](results/figures/ch06_01.png)。


[返回章节目录](#chapter-index)


<a id="chapter-07"></a>
## 第 7 章：最大回撤与仓位管理

<a id="ch07-background"></a>
### 实操背景

从历史峰值出发观察净值跌幅，并用同一双均线规则比较满仓、半仓和买入持有。原例的现金仓位不计利息。

<a id="ch07-blocks"></a>
### 代码块说明

每个名称都链接到完整 Python 文件中的对应行。

| 代码块 | 实操用途 |
|---|---|
| [01 · 定义净值与回撤函数](scripts/ch07_original.py#L4-L59) | 准备行情读取、收益连乘、回撤序列和最大回撤函数。 |
| [02 · 计算买入持有回撤](scripts/ch07_original.py#L62-L80) | 读取 AAPL，计算净值、最深回撤及其日期。 |
| [03 · 净值与水下曲线](scripts/ch07_original.py#L84-L114) | 将净值、历史高点和回撤曲线放在同一组图中。 |
| [04 · 满仓与半仓](scripts/ch07_original.py#L118-L142) | 计算 MA5/20 策略收益，比较 100% 和 50% 暴露下的净值与回撤。 |
| [05 · 三种仓位路径](scripts/ch07_original.py#L146-L167) | 绘制满仓、半仓及买入持有的净值对照。 |

<a id="ch07-results"></a>
### 运行结果

[代码与全部输出](notebooks/ch07.snapshot.ipynb) · [HTML 报告](results/html/ch07.html)

[原 AkShare 接口联网运行版本](notebooks/ch07.native.ipynb)


表格：[策略与仓位净值](results/tables/ch07/cell010_df.csv) · [买入持有净值](results/tables/ch07/cell006_equity.csv) · [买入持有回撤](results/tables/ch07/cell006_drawdown.csv)。


图表：[净值与水下曲线](results/figures/ch07_01.png) · [仓位净值对比](results/figures/ch07_02.png)。


[返回章节目录](#chapter-index)


<a id="chapter-08"></a>
## 第 8 章：多标的组合与相关性

<a id="ch08-background"></a>
### 实操背景

先按共同交易日对齐 AAPL、MSFT、JPM、XLE、SPY，再计算收益相关性。四只成分逐日等权组合与 SPY 比较，观察分散化如何改变波动与净值。

<a id="ch08-blocks"></a>
### 代码块说明

每个名称都链接到完整 Python 文件中的对应行。

| 代码块 | 实操用途 |
|---|---|
| [01 · 定义组合工具](scripts/ch08_original.py#L4-L71) | 准备批量取价、年化波动、等权收益和净值函数。 |
| [02 · 构建共同样本](scripts/ch08_original.py#L75-L87) | 把五只标的整理为价格宽表，再计算日收益表。 |
| [03 · 相关性矩阵](scripts/ch08_original.py#L91-L101) | 计算 Pearson 相关系数，并找出最低相关的一对。 |
| [04 · 相关性热力图](scripts/ch08_original.py#L105-L134) | 将矩阵数值转换为颜色，观察共同变动的强弱。 |
| [05 · 单票与组合波动](scripts/ch08_original.py#L138-L166) | 计算四只成分及等权组合的年化波动，并画柱状图。 |
| [06 · 组合与 SPY 净值](scripts/ch08_original.py#L170-L195) | 连乘组合日收益，与 SPY 的净值路径比较。 |

<a id="ch08-results"></a>
### 运行结果

[代码与全部输出](notebooks/ch08.snapshot.ipynb) · [HTML 报告](results/html/ch08.html)

[原 AkShare 接口联网运行版本](notebooks/ch08.native.ipynb)


表格：[相关性矩阵](results/tables/ch08/cell008_corr.csv) · [单票和组合年化波动](results/tables/ch08/cell014_comp.csv) · [组合净值](results/tables/ch08/cell017_equity_port.csv) · [SPY 净值](results/tables/ch08/cell017_equity_spy.csv)。


图表：[相关性热力图](results/figures/ch08_01.png) · [单票与组合波动](results/figures/ch08_02.png) · [组合与 SPY 净值](results/figures/ch08_03.png)。


[返回章节目录](#chapter-index)


<a id="extra-practice"></a>
## 补充实操

完整代码：[scripts/exercises.py](scripts/exercises.py)。输出在 [results/exercises/](results/exercises/)。

| 实操 | 背景与用途 | 结果 |
|---|---|---|
| 换公司看波动 | 用 KO 替换比较对象，重做收益分布与波动比较 | [波动表](results/exercises/ch02_new_company_volatility.csv) · [直方图](results/exercises/ch02_histograms.png) |
| 更换均线参数 | 在 TSLA 上对比 MA5/20 与 MA10/30 的调仓次数 | [次数对比](results/exercises/ch03_signal_frequency.csv) · [信号图](results/exercises/ch03_TSLA_signals.png) |
| 更换样本窗口 | 对比 NVDA 一年、两年、五年下的策略、持有与基准 | [窗口对比](results/exercises/ch04_NVDA_sample_windows.csv) |
| 指标计算口径 | 对照原章近似 Sharpe、常用超额收益算法、CAGR 与 Beta | [指标表](results/exercises/ch06_sharpe_beta_comparison.csv) · [前三名](results/exercises/ch06_top3.csv) |
| 仓位与恢复时间 | 比较 MA10/30 的满仓和 30% 仓位，观察回撤恢复 | [仓位表](results/exercises/ch07_MA10_30_positions.csv) · [恢复记录](results/exercises/ch07_recovery.csv) |
| 组合权重与协方差 | 比较两票、三票和四票组合，并核对组合波动公式 | [权重对比](results/exercises/ch08_weights.csv) · [公式核对](results/exercises/ch08_covariance_check.csv) |
| 再平衡方式 | 比较每日恢复等权与最初等权后不调整的净值 | [净值对比](results/exercises/ch08_rebalance_vs_buyhold.csv) |

<a id="files"></a>
## 文件位置与重跑

| 要找的内容 | 位置 |
|---|---|
| 代码和输出放在一起 | [notebooks/](notebooks/)；优先打开对应章的 `.snapshot.ipynb` |
| 番外五讲完整代码与课件 | [extras/](extras/README.md) |
| 各章完整 Python 代码 | [scripts/](scripts/) 中的 `ch01_original.py` 至 `ch08_original.py` |
| 单独图表 | [results/figures/](results/figures/) |
| 番外结果表、数据库与图表 | [results/extras/](results/extras/) |
| 每格产生的结果表 | [results/tables/](results/tables/) |
| 行情输入数据 | [data/](data/) |
| 原教程 Notebook | [source/](source/) |
| 原章交互演示 | [interactive/](interactive/)；下载后本地打开 |

GitHub 可以预览 Notebook。HTML 报告需下载后用浏览器打开；要看结果不必重新运行代码。

如需本地重跑，在仓库根目录执行：

```shell
python -m pip install -r requirements.txt
python scripts/reproduce_ch01.py
python scripts/reproduce.py
python scripts/reproduce_extras.py
python scripts/reproduce_extra_labs.py
```

只跑一章、运行补充实操或核对结果：

```shell
python scripts/reproduce.py --chapter 4
python scripts/exercises.py
python scripts/verify_ch01.py
python scripts/verify.py
python scripts/verify_extras.py
python scripts/verify_extra_labs.py
```

主线课程默认执行器使用已保存的行情快照。各章独立 `.py` 文件保留原数据接口；带 `.native.ipynb` 的文件保存第 6—8 章直接联网运行的结果。

<a id="data-notes"></a>
## 数据与计算口径

- 默认结果使用东方财富前复权快照，数据截至 2026-11-06；参数和原始响应见 [data/provenance.json](data/provenance.json)。Yahoo 原接口本次受限，记录见 [接口测试](results/provider_probes.json)。
- 原章近似 Sharpe、收益年化、信号滞后和成交记账口径保留，补充实操提供了部分对照。第 8 章逐日平均收益对应每日恢复等权。
- 番外完整来源版本及原文件校验值见 [extras/upstream.json](extras/upstream.json)。
- 原教程与代码来源为 [Quant-for-babies](https://github.com/ThreshoLdnnis/Quant-for-babies)，许可见 [LICENSE](LICENSE)。来源版本见 [source/upstream.json](source/upstream.json)。
