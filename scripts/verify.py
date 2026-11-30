"""Verify source coverage, executed cells, numerical invariants and snapshots."""
from pathlib import Path
import hashlib,json,re
import nbformat
import numpy as np
import pandas as pd
from download_data import validate
from formula_notes import strip_formula_notes

ROOT=Path(__file__).resolve().parents[1]
checks=[]
def check(name,condition):
    if not condition:raise AssertionError(name)
    checks.append(name)
def table(ch,name,native=False):
    folder=ROOT/'results/tables'/f'ch{ch:02d}{"_native" if native else ""}'
    manifest=json.loads((folder/'table_manifest.json').read_text(encoding='utf-8'))
    item=next(x for x in reversed(manifest) if x['variable']==name)
    return pd.read_csv(ROOT/item['path'],index_col=0)

origin=json.loads((ROOT/'source/upstream.json').read_text(encoding='utf-8'))
files={f.get('chapter'):f for f in origin['files'] if 'chapter' in f}
coverage=[]
for ch in range(2,9):
    file=files[ch];raw=(ROOT/file['local']).read_bytes()
    check(f'ch{ch:02d}: original Git blob matches pinned upstream',hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()==file['sha'])
    original=nbformat.read(ROOT/file['local'],as_version=4)
    indices=[i for i,c in enumerate(original.cells) if c.cell_type=='code' and c.source.strip()]
    for mode in ['snapshot']+(['native'] if ch>=6 else []):
        suffix='_native' if mode=='native' else ''
        status=json.loads((ROOT/'results'/f'ch{ch:02d}{suffix}_status.json').read_text(encoding='utf-8'))
        nb=nbformat.read(ROOT/status['notebook'],as_version=4)
        check(f'ch{ch:02d} {mode}: complete original cell coverage',[m['original_index'] for m in status['mapping']]==indices)
        check(f'ch{ch:02d} {mode}: no execution errors',not status['errors'] and not any(o.output_type=='error' for c in nb.cells for o in c.get('outputs',[])))
        for m in status['mapping']:
            c=nb.cells[m['executed_index']]
            check(f'ch{ch:02d} {mode} original cell {m["original_index"]}: original statements preserved and executed',strip_formula_notes(c.source)==original.cells[m['original_index']].source and c.execution_count is not None)
        coverage.append({'chapter':ch,'mode':mode,'original_cells':len(indices),'executed_cells':status['executed_cells'],'errors':len(status['errors'])})
check('56 unique nonempty original cells',sum(c['original_cells'] for c in coverage if c['mode']=='snapshot')==56)
check('16 additional native AkShare cell executions',sum(c['original_cells'] for c in coverage if c['mode']=='native')==16)

provenance=json.loads((ROOT/'data/provenance.json').read_text(encoding='utf-8'))
check('15 real source snapshots supplied',len(provenance)==15)
for source in provenance:
    symbol=source['symbol'];csv=ROOT/'data'/f'{symbol}.csv';raw=ROOT/'data/raw'/f'{symbol}.json'
    check(f'{symbol}: raw and CSV hashes preserved',hashlib.sha256(csv.read_bytes()).hexdigest()==source['csv_sha256'] and hashlib.sha256(raw.read_bytes()).hexdigest()==source['raw_sha256'])
    df=validate(pd.read_csv(csv,index_col='Date',parse_dates=True))
    check(f'{symbol}: nonempty ordered OHLCV bounded by as-of date',len(df)==source['rows'] and df.index.max()<=pd.Timestamp('2026-11-08'))

d=table(2,'df')
check('Chapter 2 daily returns equal adjacent close ratios',np.allclose(d['日收益率'].iloc[1:],d.Close.to_numpy()[1:]/d.Close.to_numpy()[:-1]-1))
cum=table(2,'cum_return').iloc[:,0]
check('Chapter 2 cumulative return telescopes to close ratio',np.isclose(cum.iloc[-1],d.Close.iloc[-1]/d.Close.iloc[0]-1))
d=table(3,'df')
check('Chapter 3 uses second A-share branch and 500 observations',len(d)==500)
check('Chapter 3 MA5 matches independent convolution',np.allclose(d.MA5.iloc[4:],np.convolve(d.Close,np.ones(5)/5,'valid')))
check('Chapter 3 signal follows MA5>MA20',np.array_equal(d.signal,(d.MA5>d.MA20).astype(int)))
d=table(4,'df')
check('Chapter 4 positions lag signals by one row',np.array_equal(d.position,d.signal.shift(1).fillna(0).astype(int)))
check('Chapter 4 daily PnL equals previous-day position times return',np.allclose(d.strategy_ret,d.position*d.ret))
check('Chapter 4 NAV follows compound daily PnL',np.allclose(d.nav_strategy,np.cumprod(1+d.strategy_ret)))
metric=table(6,'metrics');rets=table(6,'returns');betas=table(6,'beta_df')
check('Chapter 6 independent Beta calculations agree',np.allclose(betas['Beta(numpy)'],betas['Beta(pandas)']))
x=rets.SPY.to_numpy();y=rets.AAPL.to_numpy()
slope=np.dot(x-x.mean(),y-y.mean())/np.dot(x-x.mean(),x-x.mean())
check('Chapter 6 Beta equals OLS slope with intercept',np.isclose(slope,betas.loc['AAPL','Beta(numpy)']))
check('Chapter 6 approximate Sharpe matches declared formula',np.allclose(metric.Sharpe,(metric['年化收益']-.04)/metric['年化波动']))
d=table(7,'df');full=np.asarray(d.StratRet);half=np.asarray(d.StratRet)*.5
check('Chapter 7 full and half NAV reflect different daily exposures',np.allclose(d.Equity_100,np.cumprod(1+full)) and np.allclose(d.Equity_50,np.cumprod(1+half)))
rets=table(8,'returns');corr=table(8,'corr')
check('Chapter 8 correlation is symmetric with diagonal 1',np.allclose(corr,corr.T) and np.allclose(np.diag(corr),1))
names=['AAPL','MSFT','JPM','XLE'];w=np.ones(4)/4
port=table(8,'port_returns').iloc[:,0]
check('Chapter 8 portfolio is a constant-weight daily return average',np.allclose(port,rets[names].mean(axis=1)))
formula=float(np.sqrt(w@rets[names].cov().to_numpy()@w)*np.sqrt(252))
check('Chapter 8 portfolio volatility equals covariance formula',np.isclose(formula,port.std()*np.sqrt(252)))
check('Diversification bound: portfolio vol <= average constituent vol',formula<=rets[names].std().mean()*np.sqrt(252)+1e-12)

snippets=json.loads((ROOT/'source/markdown_snippets.json').read_text(encoding='utf-8'))
snippet_results=[]
for s in snippets:
    if s['language']!='python':continue
    fixture=pd.DataFrame({'Close':[100.,110.,99.,105.,120.,118.]})
    namespace={'df':fixture}
    exec(compile(s['source'],'upstream_markdown_snippet','exec'),namespace)
    check(f'Markdown Python snippet ch{s["chapter"]} cell{s["cell"]} executed',len(namespace['df'])==6)
    snippet_results.append({'chapter':s['chapter'],'cell':s['cell'],'source':s['source'],'result':namespace['df'].to_json()})
(ROOT/'results/markdown_snippet_execution.json').write_text(json.dumps(snippet_results,ensure_ascii=False,indent=2),encoding='utf-8')
check('Three fenced Python snippets executed',len(snippet_results)==3)

cov=pd.read_csv(ROOT/'results/exercises/ch08_covariance_check.csv').iloc[0]
check('Exercise covariance identity independently checked',np.isclose(cov.formula_two_asset_volatility,cov.observed_two_asset_volatility))
rebal=pd.read_csv(ROOT/'results/exercises/ch08_rebalance_vs_buyhold.csv')
check('Daily rebalancing distinguished from initial equal-weight buyhold',not np.allclose(rebal.daily_rebalanced,rebal.initial_equal_buyhold))
figures=[p for p in (ROOT/'results/figures').glob('*.png') if re.match(r'ch0[2-8]_',p.name)]
check('35 original-code figures exported including native runs',len(figures)==35 and all(f.stat().st_size>10000 for f in figures))
report={'checks_passed':len(checks),'failed':0,'unique_original_cells':56,'additional_native_cell_executions':16,'markdown_python_snippets':3,'figures':len(figures),'coverage':coverage,'checks':checks,'scope':'Execution coverage and numerical consistency; not proof of trading profitability or GitHub upload.'}
(ROOT/'results/verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
pd.DataFrame(coverage).to_csv(ROOT/'results/coverage.csv',index=False)
print(json.dumps({k:report[k] for k in ['checks_passed','failed','unique_original_cells','additional_native_cell_executions','markdown_python_snippets','figures']}))
