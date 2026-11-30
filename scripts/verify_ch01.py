"""Verify chapter 1 source coverage, saved simulations and real snapshot input."""
from pathlib import Path
import hashlib, json
import nbformat
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tables/ch01'
checks = []


def check(name, condition):
    assert condition, name
    checks.append(name)


data = (ROOT / 'source/ch01.original.ipynb').read_bytes()
check('pinned original source Git blob', hashlib.sha1(f'blob {len(data)}\0'.encode() + data).hexdigest() == 'f794e996f0ab232dd185dc2f61b61f80d990b0b9')
original = nbformat.reads(data.decode('utf8'), as_version=4)
nb = nbformat.read(ROOT / 'notebooks/ch01.snapshot.ipynb', as_version=4)
status = json.loads((ROOT / 'results/ch01_status.json').read_text(encoding='utf8'))
indices = [i for i, c in enumerate(original.cells) if c.cell_type == 'code' and c.source.strip()]
check('all five original cells covered', [m['original_index'] for m in status['mapping']] == indices and len(indices) == 5)
for mapping in status['mapping']:
    i = mapping['executed_index']
    cell = nb.cells[i]
    check(f'original cell {mapping["original_index"]} unchanged and executed', cell.source == original.cells[mapping['original_index']].source and cell.execution_count is not None)
    check(f'original cell {mapping["original_index"]} has preceding Markdown explanation', nb.cells[i-1].cell_type == 'markdown' and nb.cells[i-1].metadata.get('purpose') == 'formula notes')
check('no notebook execution errors', not [o for c in nb.cells for o in c.get('outputs', []) if o.output_type == 'error'])

strategy = pd.read_csv(OUT / '01_strategy_comparison.csv', index_col=0)
check('250 simulated strategy observations', len(strategy) == 250)
check('daily returns are adjacent close ratios', np.allclose(strategy.ret.iloc[1:], strategy.close.to_numpy()[1:] / strategy.close.to_numpy()[:-1] - 1))
check('MA20 matches independent convolution', np.allclose(strategy.ma20.iloc[19:], np.convolve(strategy.close, np.ones(20)/20, 'valid')))
check('rule signal uses close above MA20', np.array_equal(strategy.signal_quant, (strategy.close > strategy.ma20).astype(int)))
for name in ('quant', 'random'):
    expected = strategy[f'signal_{name}'].shift(1).fillna(0) * strategy.ret
    check(f'{name} strategy uses previous observation signal', np.allclose(strategy[f'ret_{name}'], expected))
for name in ('quant', 'random', 'buyhold'):
    check(f'{name} NAV compounds daily returns', np.allclose(strategy[f'nav_ret_{name}'], np.cumprod(1 + strategy[f'ret_{name}'])))

ma = pd.read_csv(OUT / '02_simulated_ma.csv', index_col=0)
for window in (5, 20):
    check(f'MA{window} warmup and values', ma[f'{window}日均线'].iloc[:window-1].isna().all() and np.allclose(ma[f'{window}日均线'].iloc[window-1:], np.convolve(ma['收盘价'], np.ones(window)/window, 'valid')))
drawdown = json.loads((OUT / '02_drawdown_check.json').read_text(encoding='utf8'))
check('minimum price and maximum drawdown recorded separately', np.isclose(drawdown['minimum_price'], ma['收盘价'].min()) and np.isclose(drawdown['maximum_drawdown'], (ma['收盘价']/ma['收盘价'].cummax()-1).min()))

paths = pd.read_csv(OUT / '03_random_walk_paths.csv', index_col=0)
observed = pd.read_csv(OUT / '03_random_walk_std.csv')
check('50 paths with 250 observations', paths.shape == (250, 50))
check('cross-sectional path standard deviations match', np.allclose(observed.sample_price_std, [np.std(paths.iloc[int(t)-1]) for t in observed.day]))
check('multiplicative model variance recorded', np.allclose(observed.model_exact_price_std, 100*np.sqrt((1+.02**2)**observed.day.to_numpy()-1)))

parameters = json.loads((OUT / '04_kelly_parameters.json').read_text(encoding='utf8'))
check('Kelly fraction equals 4 percent for p=.52 and b=1', np.isclose(parameters['kelly_fraction'], .04))
summary = pd.read_csv(OUT / '04_kelly_summary.csv').set_index('player')
for player, fraction in [('A', .04), ('B', .04), ('C', .25)]:
    curves = pd.read_csv(OUT / f'04_kelly_{player}.csv', index_col=0).to_numpy()
    check(f'{player} 200 simulations begin with 1000 capital', curves.shape == (1001, 200) and np.allclose(curves[0], 1000))
    before, after = curves[:-1], curves[1:]
    check(f'{player} capital follows win or loss recurrence with floor', np.all(np.isclose(after, np.maximum(before*(1+fraction), .01)) | np.isclose(after, np.maximum(before*(1-fraction), .01))))
    check(f'{player} final summary matches saved paths', np.isclose(summary.loc[player, 'median_final'], np.median(curves[-1])) and np.isclose(summary.loc[player, 'profit_probability'], np.mean(curves[-1] > 1000)))

aapl = pd.read_csv(OUT / '05_AAPL_6mo.csv', index_col='Date', parse_dates=True)
saved = pd.read_csv(ROOT / 'data/AAPL.csv', index_col='Date', parse_dates=True)
expected = saved.loc[(saved.index >= pd.Timestamp('2026-05-08')) & (saved.index <= pd.Timestamp('2026-11-08'))]
check('AAPL nonempty and dates match declared real snapshot', not aapl.empty and aapl.index.equals(expected.index))
check('AAPL OHLCV exactly matches declared real snapshot', np.allclose(aapl.to_numpy(), expected.to_numpy()))
ma5 = pd.read_csv(OUT / '06_markdown_ma5.csv')
check('original Markdown Python MA5 example executed', ma5.MA5.iloc[:4].isna().all() and ma5.MA5.dropna().tolist() == [3., 4., 5., 6.])
figures = list((ROOT / 'results/figures').glob('ch01_*.png'))
check('five original figures exported', len(figures) == 5 and all(p.read_bytes().startswith(b'\x89PNG\r\n\x1a\n') for p in figures))
report = {'chapter': 1, 'checks_passed': len(checks), 'failed': 0, 'original_python_cells': 5,
          'markdown_python_snippets_executed': 1, 'cpp': 'source included; not recompiled this run',
          'figures': 5, 'market_snapshot_last_date': str(aapl.index[-1].date()), 'checks': checks}
(ROOT / 'results/ch01_verification.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')
print(json.dumps({k: v for k, v in report.items() if k != 'checks'}, ensure_ascii=False))
