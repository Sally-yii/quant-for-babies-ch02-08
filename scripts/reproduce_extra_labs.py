"""Run original extras 3--5 labs and plotting scripts; save executed notebooks.

Usage: python scripts/reproduce_extra_labs.py [--lecture 3]
"""
from pathlib import Path
import argparse, json
import nbformat
from nbclient import NotebookClient
from nbconvert import HTMLExporter
from reproduce import prepare_kernel
from formula_notes import extra_markdown_notes

ROOT = Path(__file__).resolve().parents[1]
LECTURES = {
    3: ('量化因子构建与特征预处理', 'factor_lab.py', 'plot_factors.py', 'factors_processed.csv'),
    4: ('因子有效性检验与基础统计', 'evaluation_lab.py', 'plot_evaluation.py', 'ic_summary.csv'),
    5: ('多因子策略、回测与实证研究', 'backtest_lab.py', 'plot_backtest.py', 'performance_metrics.csv'),
}


def run_lecture(number):
    title, lab, plot, table = LECTURES[number]
    name = f'lecture-{number:02d}'
    setup = f'''from pathlib import Path
import json, subprocess, sys
import pandas as pd
from IPython.display import display, Image
ROOT = next(p for p in (Path.cwd(), *Path.cwd().parents) if (p / 'extras').is_dir())
COURSE = ROOT / 'extras/{name}'
OUT = ROOT / 'results/extras/{name}/lab'
FIGURES = ROOT / 'results/extras/{name}/figures'
OUT.parent.mkdir(parents=True, exist_ok=True)
'''
    lab_code = f'''# 执行未修改的原教程实验脚本；完整源代码在 extras/{name}/{lab}。
command = [sys.executable, str(COURSE / '{lab}'), '--output', str(OUT)]
completed = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, encoding='utf8', timeout=180)
(OUT.parent / 'lab_execution.log').write_text(completed.stdout + completed.stderr, encoding='utf8')
print(completed.stdout)
if completed.returncode:
    raise RuntimeError(completed.stderr)
report = json.loads((OUT / 'quality_report.json').read_text(encoding='utf8'))
assert all(report['checks'].values())
display(pd.DataFrame(list(report['checks'].items()), columns=['检查', '通过']))
'''
    table_code = f'''# 查看主要输出表；其余 CSV 均保存在同讲的 lab 目录。
table = OUT / '{table}'
if table.exists():
    display(pd.read_csv(table).head(15))
else:
    print('实验输出表：', ', '.join(p.name for p in sorted(OUT.glob('*.csv'))))
'''
    plot_code = f'''# 执行原教程绘图脚本，保存 PNG 和 SVG。
command = [sys.executable, str(COURSE / '{plot}'), '--input', str(OUT / 'chart_data.json'), '--output', str(FIGURES)]
completed = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, encoding='utf8', timeout=120)
(OUT.parent / 'plot_execution.log').write_text(completed.stdout + completed.stderr, encoding='utf8')
print(completed.stdout)
if completed.returncode:
    raise RuntimeError(completed.stderr)
for figure in sorted(FIGURES.glob('*.png')):
    print(figure.name)
    display(Image(filename=str(figure)))
'''
    nb = nbformat.v4.new_notebook(cells=[
        nbformat.v4.new_markdown_cell(f'# 番外第 {number} 讲：{title}\n\n原教程核心实验与绘图运行结果；输入为课程固定模拟数据。'),
        nbformat.v4.new_code_cell(setup),
        nbformat.v4.new_markdown_cell('## 核心实验与检查'),
        nbformat.v4.new_markdown_cell(extra_markdown_notes(number, 'core'), metadata={'purpose': 'formula notes', 'lecture': number}),
        nbformat.v4.new_code_cell(lab_code),
        nbformat.v4.new_markdown_cell('## 结果表'),
        nbformat.v4.new_code_cell(table_code),
        nbformat.v4.new_markdown_cell('## 图表'),
        nbformat.v4.new_code_cell(plot_code),
    ], metadata={'kernelspec': {'name': 'reproduction', 'display_name': 'Python reproduction', 'language': 'python'},
                 'reproduction': {'lecture': number, 'mode': 'original offline lab and plotting scripts', 'run_date': '2026-11-14'}})
    destination = ROOT / 'notebooks' / f'extra{number:02d}.executed.ipynb'
    print('BEGIN', number, flush=True)
    try:
        NotebookClient(nb, timeout=240, kernel_name='reproduction', resources={'metadata': {'path': str(ROOT)}}).execute()
    finally:
        nbformat.write(nb, destination)
    body, _ = HTMLExporter(template_name='lab').from_notebook_node(nb)
    (ROOT / 'results/html' / f'extra{number:02d}.html').write_text(body, encoding='utf8')
    output = ROOT / 'results/extras' / name
    report = json.loads((output / 'lab/quality_report.json').read_text(encoding='utf8'))
    status = {'lecture': number, 'lab': f'extras/{name}/{lab}', 'plot': f'extras/{name}/{plot}',
              'notebook': destination.relative_to(ROOT).as_posix(), 'checks_passed': len(report['checks']),
              'all_checks_passed': all(report['checks'].values()), 'png_figures': len(list((output / 'figures').glob('*.png'))),
              'executed_cells': sum(c.cell_type == 'code' and c.execution_count is not None for c in nb.cells), 'errors': []}
    (output / 'execution.json').write_text(json.dumps(status, ensure_ascii=False, indent=2), encoding='utf8')
    print(json.dumps(status, ensure_ascii=False), flush=True)
    return status


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lecture', type=int, choices=[3, 4, 5])
    args = parser.parse_args()
    prepare_kernel()
    for number in ([args.lecture] if args.lecture else LECTURES):
        run_lecture(number)


if __name__ == '__main__':
    main()
