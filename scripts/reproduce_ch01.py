"""Reproduce chapter 1 with unchanged original cells and Markdown explanations.

Uses the repository's saved real market snapshots; no new market download.
Usage: python scripts/reproduce_ch01.py
"""
from pathlib import Path
import hashlib, json, os, re, sys
import nbformat
from nbclient import NotebookClient
from nbconvert import HTMLExporter
from reproduce import prepare_kernel

ROOT = Path(__file__).resolve().parents[1]
NOTES = {
4: r'''### 策略比较：均线、信号与净值

$$
P_t=P_0\prod_{i=1}^{t}(1+r_i),\qquad
\operatorname{MA}_{20}(t)=\frac1{20}\sum_{j=0}^{19}P_{t-j}
$$

$P_t$ 是模拟价格，$r_i$ 是模拟日收益。价格高于均线时生成持有信号；下一天才用这个信号承担收益。

$$
r_t^{\mathrm{strategy}}=\operatorname{signal}_{t-1}r_t,\qquad
\operatorname{NAV}_T=\prod_{t=1}^{T}(1+r_t^{\mathrm{strategy}})
$$

`shift(1)` 避免使用当天收盘后才知道的信号获取当天收益。这里比较固定模拟路径上的规则、随机买卖与买入持有；单次结果不代表策略普遍有效。''',
19: r'''### 模拟股价与移动平均线

$$
r_t\sim\mathcal N(\mu,\sigma^2),\qquad
\operatorname{MA}_k(t)=\frac1k\sum_{j=0}^{k-1}P_{t-j}
$$

$\mu=0.0008$、$\sigma=0.02$ 是模拟参数；MA5 与 MA20 分别使用最近 5、20 个价格，窗口不足时保留缺失。

原代码打印的“最大回撤价格”实际是区间最低价。真正的回撤是净值相对此前峰值的百分比，最大回撤取整段最低值：

$$
\operatorname{DD}_t=\frac{\operatorname{NAV}_t}{\max_{s\le t}\operatorname{NAV}_s}-1,\qquad
\operatorname{MDD}=\min_t\operatorname{DD}_t
$$''',
26: r'''### 随机路径与平方根时间规律

$$
P_t=P_0\prod_{i=1}^{t}(1+r_i),\qquad r_i\sim\mathcal N(0,\sigma^2)
$$

这里生成 50 条独立的离散乘法价格路径。日收益为正态分布，不意味着乘积形成的终点价格也服从正态分布；原单元打印的这条结论不能直接据此成立。

若日收益独立、均值为 0，则该模型的价格标准差为：

$$
\operatorname{Std}(P_t)=P_0\sqrt{(1+\sigma^2)^t-1}
\approx P_0\sigma\sqrt t
$$

平方根时间关系是小波动、较短区间下的近似。图中只有 50 条路径，还存在有限样本误差；该例不是严格的连续时间布朗运动。''',
29: r'''### 概率优势、凯利比例与资金路径

$$
f^*=\frac{bp-q}{b},\qquad q=1-p
$$

$p$ 是设定胜率，$b$ 是净赔率，$f^*$ 是下注比例。胜率 52%、净赔率 1:1 时，$f^*=4\%$。

$$
W_{t+1}=\begin{cases}W_t(1+bf),&\text{win}\\W_t(1-f),&\text{loss}\end{cases}
$$

在已知且稳定的胜率、赔率等假设下，凯利比例优化预期对数增长，不保证每条路径盈利。玩家 A 自身胜率 50% 对应的凯利比例为 0；原代码将玩家 B 的 4% 比例沿用给 A，作为无优势下注的对照。代码还设置了 0.01 元资金下限。''',
33: r'''### 真实行情：OHLCV 与数据口径

`Open/High/Low/Close/Volume` 分别是开盘、最高、最低、收盘和成交量；价格图与成交量图共享日期轴。

本次复现读取仓库已保存的东方财富 AAPL 前复权真实日线快照，最近有效日期为 **2026-11-06**。`yf.download` 在复现环境中重定向到这份快照；这不是本次直接从 Yahoo 下载成功的记录。运行方式与其他章节保持一致。''',
}

SETUP = r'''from pathlib import Path
import os, sys, json
extra = os.environ.get('REPRO_EXTRA_PACKAGES')
if extra: sys.path.insert(0, extra)
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import display
%matplotlib inline
ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / 'scripts'))
import snapshot_adapter as adapter
adapter.install()
OUT = ROOT / 'results/tables/ch01'
OUT.mkdir(parents=True, exist_ok=True)
FIGURES = ROOT / 'results/figures'
FIGURES.mkdir(parents=True, exist_ok=True)
_figure_number = 0
_original_show = plt.show
def _save_and_show(*args, **kwargs):
    global _figure_number
    for _number in plt.get_fignums():
        _figure_number += 1
        plt.figure(_number).savefig(FIGURES / f'ch01_{_figure_number:02d}.png', dpi=130, bbox_inches='tight')
    _original_show(*args, **kwargs)
plt.show = _save_and_show
'''

EXPORTS = {
4: "df.to_csv(OUT / '01_strategy_comparison.csv', index_label='day')\ndisplay(df.filter(like='nav_').tail(1))",
19: "df.to_csv(OUT / '02_simulated_ma.csv', index_label='day')\n_summary = {'minimum_price': float(price.min()), 'maximum_drawdown': float((df['收盘价'] / df['收盘价'].cummax() - 1).min())}\n(OUT / '02_drawdown_check.json').write_text(json.dumps(_summary, ensure_ascii=False, indent=2), encoding='utf8')\nprint('补充核对：', _summary)",
26: "pd.DataFrame(np.array(all_paths).T).to_csv(OUT / '03_random_walk_paths.csv', index_label='day')\npd.DataFrame({'day': time_points, 'sample_price_std': std_at_time, 'sqrt_time_reference': scale * sqrt_time, 'model_exact_price_std': start_price * np.sqrt((1 + daily_volatility**2)**np.array(time_points) - 1)}).to_csv(OUT / '03_random_walk_std.csv', index=False)",
29: "_summary = []\nfor _name, _curves in [('A', curves_A), ('B', curves_B), ('C', curves_C)]:\n    pd.DataFrame(_curves.T).to_csv(OUT / f'04_kelly_{_name}.csv', index_label='round')\n    _final = _curves[:, -1]\n    _summary.append({'player': _name, 'median_final': float(np.median(_final)), 'mean_final': float(np.mean(_final)), 'profit_probability': float(np.mean(_final > initial_capital)), 'minimum_final': float(_final.min()), 'maximum_final': float(_final.max())})\npd.DataFrame(_summary).to_csv(OUT / '04_kelly_summary.csv', index=False)\n(OUT / '04_kelly_parameters.json').write_text(json.dumps({'kelly_fraction': kelly_fraction, 'aggressive_fraction': aggressive_fraction, 'initial_capital': initial_capital}), encoding='utf8')\ndisplay(pd.DataFrame(_summary))",
33: "assert not aapl.empty\naapl.to_csv(OUT / '05_AAPL_6mo.csv', index_label='Date')\n(OUT / 'data_calls.json').write_text(json.dumps(adapter.CALLS, ensure_ascii=False, indent=2), encoding='utf8')",
}


def main():
    prepare_kernel()
    source = ROOT / 'source/ch01.original.ipynb'
    original = nbformat.read(source, as_version=4)
    cells = [nbformat.v4.new_markdown_cell('# 第 1 章：什么是量化金融\n\n先读公式与知识点，再看原始代码和本次运行结果。'),
             nbformat.v4.new_code_cell(SETUP, metadata={'purpose': 'execution setup'})]
    mapping = []
    for index, cell in enumerate(original.cells):
        if cell.cell_type != 'code' or not cell.source.strip():
            continue
        cells.append(nbformat.v4.new_markdown_cell(NOTES[index], metadata={'purpose': 'formula notes', 'upstream_cell_index': index}))
        mapping.append({'original_index': index, 'executed_index': len(cells), 'source_sha256': hashlib.sha256(cell.source.encode()).hexdigest()})
        cells.append(nbformat.v4.new_code_cell(cell.source, metadata={'upstream_cell_index': index}))
        cells.append(nbformat.v4.new_code_cell(EXPORTS[index], metadata={'purpose': 'result export'}))
    snippets = json.loads((ROOT / 'source/ch01_markdown_snippets.json').read_text(encoding='utf8'))
    snippet = next(s for s in snippets if s['language'] == 'python')['source']
    cells.extend([
        nbformat.v4.new_markdown_cell('## 补充：原章 Markdown 中的 MA5 示例\n\n'+r'$$\operatorname{MA}_5(t)=\frac{P_t+P_{t-1}+P_{t-2}+P_{t-3}+P_{t-4}}5$$'+'\n\n先用 1—8 的固定价格表提供输入；前 4 行没有完整窗口，后 4 个均值应为 3、4、5、6。'),
        nbformat.v4.new_code_cell("df = pd.DataFrame({'Close': [1.,2.,3.,4.,5.,6.,7.,8.]})", metadata={'purpose': 'snippet input'}),
        nbformat.v4.new_code_cell(snippet, metadata={'purpose': 'original markdown snippet'}),
        nbformat.v4.new_code_cell("assert df['MA5'].dropna().tolist() == [3.,4.,5.,6.]\ndisplay(df)\ndf.to_csv(OUT / '06_markdown_ma5.csv', index=False)", metadata={'purpose': 'snippet verification'}),
        nbformat.v4.new_markdown_cell('同一节的 C++ 对照源码保存在 [source/ch01_ma5.cpp](../source/ch01_ma5.cpp)。本次运行范围为 Python 原单元及 Python 片段，C++ 对照片段未重新编译。'),
    ])
    notebook = nbformat.v4.new_notebook(cells=cells, metadata={
        'kernelspec': {'name': 'reproduction', 'display_name': 'Python reproduction', 'language': 'python'},
        'reproduction': {'chapter': 1, 'mode': 'declared Eastmoney real snapshot', 'snapshot_as_of': '2026-11-08'},
        'formula_notes': 'separate Markdown before code'})
    destination = ROOT / 'notebooks/ch01.snapshot.ipynb'
    try:
        NotebookClient(notebook, timeout=180, kernel_name='reproduction', resources={'metadata': {'path': str(ROOT)}}).execute()
    finally:
        nbformat.write(notebook, destination)
    status = {'chapter': 1, 'mode': 'snapshot', 'notebook': destination.relative_to(ROOT).as_posix(),
              'original_cells': len(mapping), 'executed_cells': sum(notebook.cells[m['executed_index']].execution_count is not None for m in mapping),
              'markdown_python_snippets_executed': 1, 'cpp_snippet_status': 'source included; not recompiled this run',
              'figures': 5, 'errors': [], 'mapping': mapping}
    (ROOT / 'results/ch01_status.json').write_text(json.dumps(status, ensure_ascii=False, indent=2), encoding='utf8')
    body, _ = HTMLExporter(template_name='lab').from_notebook_node(notebook)
    (ROOT / 'results/html/ch01.html').write_text(body, encoding='utf8')
    code = 'from IPython.display import display\n\n' + '\n\n'.join(f'# %% Original cell {i}\n{c.source}' for i, c in enumerate(original.cells) if c.cell_type == 'code' and c.source.strip())
    (ROOT / 'scripts/ch01_original.py').write_text(code, encoding='utf8')
    print(json.dumps(status, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
