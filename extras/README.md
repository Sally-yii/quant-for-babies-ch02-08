# 番外五讲：代码、课件与运行结果

[返回仓库首页](../README.md) · [逐段代码与实操说明](../docs/extras-practice.md)

| 讲 | 内容 | 完整代码与课件 | 已执行结果 |
|---|---|---|---|
| 1 · 量化研究流程 | 研究问题、收益与复利、因子、Top N 等权与净值。 | [公式补充](../scripts/extra01_formulas.py) · [课件](lecture-01/index.html) | [Notebook](../notebooks/extra01.formulas.ipynb) |
| 2 · Python、pandas 与 SQL 数据工程 | 采集行情，清洗重复与异常，计算历史特征，用 SQLite/SQL 核对结果。 | [实验](lecture-02/lab.py) · [真实行情采集](lecture-02/collect_akshare.py) · [课件代码片段](../scripts/extra02_examples.py) · [课件](lecture-02/index.html) | [Notebook](../notebooks/extra02.executed.ipynb) |
| 3 · 因子构建与特征预处理 | 计算 MOM20、VOL20、TURN20，按日期进行 MAD、Z-score 和方向处理。 | [实验](lecture-03/factor_lab.py) · [绘图](lecture-03/plot_factors.py) · [课件代码片段](lecture-03/classroom_examples.py) · [课件](lecture-03/index.html) | [Notebook](../notebooks/extra03.executed.ipynb) |
| 4 · 因子有效性检验与基础统计 | 构建未来收益标签，计算 Rank IC、ICIR 和五分组收益，检查时间切分。 | [实验](lecture-04/evaluation_lab.py) · [绘图](lecture-04/plot_evaluation.py) · [课件代码片段](lecture-04/classroom_examples.py) · [课件](lecture-04/index.html) | [Notebook](../notebooks/extra04.executed.ipynb) |
| 5 · 多因子策略与回测 | 将因子得分转为目标持仓，模拟下一期开盘成交、费用、净值和回撤。 | [实验](lecture-05/backtest_lab.py) · [绘图](lecture-05/plot_backtest.py) · [课件代码片段](lecture-05/classroom_examples.py) · [课件](lecture-05/index.html) | [Notebook](../notebooks/extra05.executed.ipynb) |

第一讲原课件没有可执行代码，公式补充使用课件模拟数字。第二讲包含模拟清洗实验与已采集的真实行情；第三至五讲使用课程固定模拟数据。课件全部 HTML 示例已收录，第三至五讲本次实际运行范围为完整核心实验和绘图脚本。

## 文件怎么找

- `lecture-01/` 至 `lecture-05/`：原课件、实验、绘图、样式和交互源文件。
- 各讲 `code_blocks.json`：课件中的全部 Python/SQL 片段；第三至五讲另导出 `classroom_examples.py`。
- [results/extras/](../results/extras/)：CSV、JSON、SQLite 和 PNG/SVG 图表。
- [scripts/](../scripts/README.md)：复现入口；`build_lecture02_standalone.py` 至 `build_lecture05_standalone.py` 用于重新打包课件。

## 本地运行

在仓库根目录执行：

```shell
python -m pip install -r requirements.txt
python scripts/reproduce_extras.py
python scripts/reproduce_extra_labs.py
```

第一条复现命令运行第 1—2 讲，第二条运行第 3—5 讲。已有真实行情快照会被校验后复用。

课件下载后用浏览器打开；GitHub 的 HTML 文件页显示源代码。也可在根目录运行 `python -m http.server 8000 --bind 127.0.0.1`，再访问 `http://127.0.0.1:8000/extras/lecture-03/` 等路径。

原始文件与来源版本：[upstream.json](upstream.json)。
