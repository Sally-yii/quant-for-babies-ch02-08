"""Run pre-course lectures 1--2, including every Python/SQL classroom example.

Usage: python scripts/reproduce_extras.py
REPRO_EXTRA_PACKAGES optionally points to an additional dependency directory.
Lecture 1 has no original executable code: its notebook is a formula supplement.
"""
from pathlib import Path
from html.parser import HTMLParser
import hashlib, json, os, shutil, subprocess, sys
import nbformat
from nbclient import NotebookClient
from nbconvert import HTMLExporter
from formula_notes import extra_markdown_notes

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'source/extras'
OUT = ROOT / 'results/extras'


class Blocks(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks, self.active, self.parts, self.language = [], False, [], ''

    def handle_starttag(self, tag, attrs):
        if tag == 'pre':
            self.active, self.parts, self.language = True, [], ''
        if tag == 'code' and self.active:
            self.language = dict(attrs).get('class', '').replace('language-', '')

    def handle_data(self, data):
        if self.active:
            self.parts.append(data)

    def handle_endtag(self, tag):
        if tag == 'pre' and self.active:
            self.blocks.append({'index': len(self.blocks), 'language': self.language,
                                'source': ''.join(self.parts)})
            self.active = False


def execute(name, cells, cwd):
    nb = nbformat.v4.new_notebook(cells=cells, metadata={
        'kernelspec': {'name': 'reproduction', 'display_name': 'Python reproduction', 'language': 'python'}})
    path = ROOT / 'notebooks' / f'{name}.ipynb'
    try:
        NotebookClient(nb, timeout=150, kernel_name='reproduction',
                       resources={'metadata': {'path': str(cwd)}}).execute()
    finally:
        nbformat.write(nb, path)
    body, _ = HTMLExporter(template_name='lab').from_notebook_node(nb)
    (ROOT / 'results/html' / f'{name}.html').write_text(body, encoding='utf8')
    return {'notebook': path.relative_to(ROOT).as_posix(),
            'executed_cells': sum(c.cell_type == 'code' and c.execution_count is not None for c in nb.cells),
            'errors': [o for c in nb.cells for o in c.get('outputs', []) if o.output_type == 'error']}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    from reproduce import prepare_kernel
    prepare_kernel()
    env = os.environ.copy()
    env['PYTHONIOENCODING'] = 'utf-8'
    if env.get('REPRO_EXTRA_PACKAGES'):
        env['PYTHONPATH'] = env['REPRO_EXTRA_PACKAGES']
    lab = OUT / 'lecture-02/lab'
    command = [sys.executable, str(SOURCE / 'lecture-02/lab.py'), '--output', str(lab)]
    result = subprocess.run(command, env=env, text=True, encoding='utf8', capture_output=True, timeout=120)
    (OUT / 'lecture-02/lab_execution.log').write_text(result.stdout + result.stderr, encoding='utf8')
    if result.returncode:
        raise RuntimeError(result.stderr)
    snapshot = OUT / 'lecture-02/pingan-snapshot-01'
    if not snapshot.exists():
        collected = subprocess.run([sys.executable, str(SOURCE / 'lecture-02/collect_akshare.py'),
            '--symbol', '601318', '--start', '20250620', '--end', '20250704', '--output', str(snapshot)],
            env=env, text=True, encoding='utf8', capture_output=True, timeout=180)
        (OUT / 'lecture-02/collector_execution.log').write_text(collected.stdout + collected.stderr, encoding='utf8')
        if collected.returncode:
            raise RuntimeError(collected.stderr)
    market_manifest = json.loads((snapshot / 'manifest.json').read_text(encoding='utf8'))
    for name, meta in market_manifest['files'].items():
        assert hashlib.sha256((snapshot / name).read_bytes()).hexdigest() == meta['sha256']
    parser = Blocks()
    parser.feed((SOURCE / 'lecture-02/index.html').read_text(encoding='utf8'))
    (SOURCE / 'lecture-02/code_blocks.json').write_text(json.dumps(parser.blocks, ensure_ascii=False, indent=2), encoding='utf8')
    runtime = ROOT / '.cache/extras-02'
    (runtime / 'work/lecture-02-run').mkdir(parents=True, exist_ok=True)
    shutil.copy2(lab / 'research_simulated.sqlite', runtime / 'work/lecture-02-run/research_simulated.sqlite')
    setup = '''from pathlib import Path
import os, sys, json, sqlite3, shutil, hashlib
extra = os.environ.get('REPRO_EXTRA_PACKAGES')
if extra: sys.path.insert(0, extra)
import pandas as pd
from IPython.display import display
ROOT = next(p for p in (Path.cwd(), *Path.cwd().parents) if (p / 'source/extras').is_dir())
TABLES = ROOT / 'results/extras/lecture-02/examples'
TABLES.mkdir(parents=True, exist_ok=True)
RUNTIME = ROOT / '.cache/extras-02'
(RUNTIME / 'work/lecture-02-run').mkdir(parents=True, exist_ok=True)
shutil.copy2(ROOT / 'results/extras/lecture-02/lab/research_simulated.sqlite', RUNTIME / 'work/lecture-02-run/research_simulated.sqlite')
os.chdir(RUNTIME)
# 采集脚本已真实联网成功；课堂短例回放该次快照，避免反复请求触发限流。
import akshare as ak
def _classroom_snapshot(symbol, period, start_date, end_date, adjust):
    assert (symbol, period, start_date, end_date, adjust) == ('601318', 'daily', '20250620', '20250704', '')
    return pd.read_csv(ROOT / 'results/extras/lecture-02/pingan-snapshot-01/601318_raw.csv', parse_dates=['日期'])
ak.stock_zh_a_hist = _classroom_snapshot
con = sqlite3.connect('work/lecture-02-run/research_simulated.sqlite')
sql_outputs = []
_table_hashes = {}
'''
    cells = [nbformat.v4.new_markdown_cell('# 番外第二讲：Python、pandas 与 SQL 运行结果'),
             nbformat.v4.new_code_cell(setup, metadata={'purpose': 'execution setup'})]
    mapping = []
    for block in parser.blocks:
        i, language, source = block['index'], block['language'], block['source']
        item = {'block': i, 'language': language, 'source_sha256': hashlib.sha256(source.encode()).hexdigest()}
        if language == 'shell':
            item['status'] = 'environment commands; Python environment, lab and collector executed separately'
            mapping.append(item)
            continue
        cells.append(nbformat.v4.new_markdown_cell(f'### 代码块 {i + 1} · {language}'))
        if i == 13:
            cells.append(nbformat.v4.new_code_cell("# 前一示例按原文关闭了连接；SQL 实操重新打开同一个实验库。\ncon = sqlite3.connect('work/lecture-02-run/research_simulated.sqlite')", metadata={'purpose': 'execution setup'}))
        notes = extra_markdown_notes(2, i)
        if notes:
            cells.append(nbformat.v4.new_markdown_cell(notes, metadata={'purpose': 'formula notes', 'upstream_block': i}))
        if language == 'python':
            item['notebook_cell'] = len(cells)
            cells.append(nbformat.v4.new_code_cell(source, metadata={'upstream_block': i}))
            export = f'''for _name in ('prices','raw','df','candidate','clean','summary','result','rejected','exact_rejects','conflict_rejects'):
    _value = globals().get(_name)
    if isinstance(_value, (pd.DataFrame, pd.Series)):
        _csv = _value.to_csv(index=True)
        _sha = hashlib.sha256(_csv.encode()).hexdigest()
        if _table_hashes.get(_name) != _sha:
            (TABLES / f'block{i:02d}_{{_name}}.csv').write_text(_csv, encoding='utf8')
            _table_hashes[_name] = _sha
        if _name in ('prices','df','clean','summary','result'): display(_value.head())
'''
            cells.append(nbformat.v4.new_code_cell(export, metadata={'purpose': 'result export'}))
        elif language == 'sql':
            code = f'''_sql_source = {source!r}
_pending = ''
for _line in _sql_source.splitlines(True):
    _pending += _line
    if sqlite3.complete_statement(_pending):
        _cursor = con.execute(_pending)
        if _cursor.description:
            _table = pd.DataFrame(_cursor.fetchall(), columns=[v[0] for v in _cursor.description])
            display(_table)
            _table.to_csv(TABLES / f'block{i:02d}_sql_{{len(sql_outputs):02d}}.csv', index=False)
            sql_outputs.append({{'block': {i}, 'query': _pending, 'rows': len(_table), 'values': json.loads(_table.to_json(orient='records', force_ascii=False))}})
        _pending = ''
assert not _pending.strip()
con.commit()
'''
            item['notebook_cell'] = len(cells)
            cells.append(nbformat.v4.new_code_cell(code, metadata={'upstream_block': i, 'original_sql': source}))
        else:
            raise ValueError(language)
        item['status'] = 'executed'
        mapping.append(item)
    cells.append(nbformat.v4.new_code_cell("(TABLES / 'sql_results.json').write_text(json.dumps(sql_outputs, ensure_ascii=False, indent=2), encoding='utf8')\ncon.close()"))
    print('Running all lecture-02 classroom examples', flush=True)
    second = execute('extra02.executed', cells, runtime)
    shutil.copy2(runtime / 'work/pingan_raw_example.csv', OUT / 'lecture-02/examples/pingan_raw_example.csv')
    python_code = '"""Notebook 导出的完整执行代码。先运行 scripts/reproduce_extras.py 建立实验输入。"""\n' + '\n\n'.join('# %%\n' + c.source for c in cells if c.cell_type == 'code')
    (ROOT / 'scripts/extra02_examples.py').write_text(python_code, encoding='utf8')
    (OUT / 'lecture-02/classroom_queries.sql').write_text('\n\n'.join(b['source'] for b in parser.blocks if b['language'] == 'sql'), encoding='utf8')
    first_code = [
        '''import numpy as np
import pandas as pd
from IPython.display import display
# 补充代码：依据第一讲课堂数字编写，数据均为模拟。
# r_t = P_t / P_(t-1) - 1；累计收益 = 连乘(1+r_t) - 1。
prices = pd.Series([100., 105., 102.9], name='price')
returns = prices.pct_change()
display(pd.DataFrame({'price': prices, 'return': returns}))
print('累计收益:', (1 + returns.dropna()).prod() - 1)
assert np.isclose((1 + returns.dropna()).prod() - 1, .029)
print('+20% 后 -20%:', 1.2 * .8 - 1)
assert np.isclose(1.2 * .8 - 1, -.04)''',
        '''# 简单相对收益是收益差，不能直接称作模型 Alpha。
strategy_return, benchmark_return = .12, .16
print('简单相对收益（百分点）:', (strategy_return - benchmark_return) * 100)
assert np.isclose(strategy_return - benchmark_return, -.04)''',
        '''# 第一讲的五只模拟股票：X 是已知动量，Y 是事后收益标签。
factor = pd.DataFrame({'symbol': list('ABCDE'),
    'momentum20': [.15,.10,.04,-.03,-.08], 'future20': [.08,.05,.01,-.02,-.06]})
display(factor)
print('模拟横截面秩相关:', factor.momentum20.rank().corr(factor.future20.rank()))
assert np.isclose(factor.momentum20.rank().corr(factor.future20.rank()), 1.)''',
        '''# 等权目标权重 w_i = 1/N。分数只使用课件给出的模拟值。
scores = pd.Series({'E':1.6,'A':1.2,'C':.9,'I':.7,'G':.4,'D':.1,'J':0.,'F':-.2,'B':-.5,'H':-.9})
selected = scores.nlargest(3)
portfolio = pd.DataFrame({'score': selected, 'weight': 1 / len(selected)})
display(portfolio)
assert portfolio.index.tolist() == ['E','A','C']
assert np.isclose(portfolio.weight.sum(), 1.)''',
        '''# NAV_t = NAV_(t-1) * (1+r_t)，初始净值设为 1。
nav = pd.concat([pd.Series([1.]), (1 + returns.dropna()).cumprod()], ignore_index=True)
drawdown = nav / nav.cummax() - 1
display(pd.DataFrame({'nav': nav, 'drawdown': drawdown}))
assert np.isclose(nav.iloc[-1], 1.029)
assert np.isclose(drawdown.min(), -.02)'''
    ]
    first_cells = [nbformat.v4.new_markdown_cell('# 番外第一讲：课堂公式实操\n\n原课件没有 Python 代码。以下是依据课堂模拟数字编写的补充演示。')]
    for i, code in enumerate(first_code):
        first_cells.append(nbformat.v4.new_markdown_cell('### ' + ['价格收益与复利','相对收益','因子与未来收益','Top N 等权持仓','净值与回撤'][i]))
        first_cells.append(nbformat.v4.new_markdown_cell(extra_markdown_notes(1, i), metadata={'purpose': 'formula notes', 'formula_block': i}))
        code = '\n'.join(line for line in code.splitlines() if not line.startswith('#'))
        first_code[i] = code
        first_cells.append(nbformat.v4.new_code_cell(code))
    first = execute('extra01.formulas', first_cells, ROOT)
    (ROOT / 'scripts/extra01_formulas.py').write_text('\n\n'.join(first_code), encoding='utf8')
    status = {'lecture01': first, 'lecture02': second, 'classroom_blocks': mapping,
              'market_data_mode': 'Collector ran native AkShare successfully; classroom block 4 replays that immutable real snapshot after endpoint rate limiting.',
              'market_snapshot': market_manifest,
              'python_blocks': sum(b['language'] == 'python' for b in parser.blocks),
              'sql_blocks': sum(b['language'] == 'sql' for b in parser.blocks),
              'lab_report': json.loads((lab / 'quality_report.json').read_text(encoding='utf8'))}
    (OUT / 'execution.json').write_text(json.dumps(status, ensure_ascii=False, indent=2), encoding='utf8')
    print(json.dumps({'lecture01': first, 'lecture02': second,
                      'python_blocks': status['python_blocks'], 'sql_blocks': status['sql_blocks']}, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
