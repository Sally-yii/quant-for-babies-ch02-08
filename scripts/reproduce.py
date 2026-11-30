"""Run every nonempty original cell of chapters 2--8 on declared snapshots.

Usage: python scripts/reproduce.py [--chapter 2]
Optional REPRO_EXTRA_PACKAGES points to task-local installed dependencies.
The default is offline; real data input CSVs and raw responses are included.
"""
from pathlib import Path
import argparse, concurrent.futures, hashlib, json, os, re, subprocess, sys
import nbformat
from nbclient import NotebookClient
from nbconvert import HTMLExporter
from formula_notes import markdown_notes

ROOT=Path(__file__).resolve().parents[1]
MODE=os.environ.get('REPRO_MODE','snapshot')
SUFFIX='_native' if MODE=='native' else ''
TITLES={2:'股票数据与收益率',3:'移动平均线策略',4:'策略回测',5:'理解波动率',6:'夏普比率与 Beta',7:'最大回撤与仓位管理',8:'多标的组合与相关性'}
SETUP=r'''from pathlib import Path
import os, sys, json, hashlib
extra = os.environ.get('REPRO_EXTRA_PACKAGES')
if extra: sys.path.insert(0, extra)
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
%matplotlib inline
ROOT=Path.cwd()
sys.path.insert(0,str(ROOT/'scripts'))
import snapshot_adapter as adapter
adapter.install()
CHAPTER=__CHAPTER__
OUT=ROOT/'results/tables'/f'ch{CHAPTER:02d}'
OUT.mkdir(parents=True,exist_ok=True)
_fig_count=0
_old_show=plt.show
def _show(*args,**kwargs):
    global _fig_count
    for number in plt.get_fignums():
        _fig_count+=1
        fig=plt.figure(number)
        fig.savefig(ROOT/'results/figures'/f'ch{CHAPTER:02d}_{_fig_count:02d}.png',dpi=130,bbox_inches='tight')
    _old_show(*args,**kwargs)
plt.show=_show
_table_hashes={}
_table_manifest=[]
def _capture(g,cell):
    for name,obj in list(g.items()):
        if name.startswith('_') or not isinstance(obj,(pd.DataFrame,pd.Series)):continue
        content=obj.to_csv()
        sha=hashlib.sha256(content.encode()).hexdigest()
        if _table_hashes.get(name)==sha:continue
        _table_hashes[name]=sha
        path=OUT/f'cell{cell:03d}_{name}.csv'
        path.write_text(content,encoding='utf-8')
        _table_manifest.append({'cell':cell,'variable':name,'path':path.relative_to(ROOT).as_posix(),'shape':list(obj.shape),'sha256':sha})
    (OUT/'table_manifest.json').write_text(json.dumps(_table_manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    (OUT/'data_calls.json').write_text(json.dumps(adapter.CALLS,ensure_ascii=False,indent=2),encoding='utf-8')
'''

def prepare_kernel():
    cache=ROOT/'.cache/jupyter/kernels/reproduction'
    cache.mkdir(parents=True,exist_ok=True)
    (cache/'kernel.json').write_text(json.dumps({'argv':[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}'],'display_name':'Python reproduction','language':'python'}),encoding='utf-8')
    os.environ['JUPYTER_PATH']=str(ROOT/'.cache/jupyter')
    os.environ['IPYTHONDIR']=str(ROOT/'.cache/ipython')

def run_chapter(ch):
    prepare_kernel()
    source=ROOT/'source'/f'ch{ch:02d}.original.ipynb'
    original=nbformat.read(source,as_version=4)
    setup=SETUP.replace('__CHAPTER__',str(ch))
    if MODE=='native':
        setup=setup.replace('adapter.install()','pass')
        setup=setup.replace("f'ch{CHAPTER:02d}'","f'ch{CHAPTER:02d}_native'")
        setup=setup.replace("f'ch{CHAPTER:02d}_{_fig_count:02d}.png'","f'ch{CHAPTER:02d}_native_{_fig_count:02d}.png'")
    cells=[nbformat.v4.new_markdown_cell(f'# 第 {ch} 章：{TITLES[ch]}'),nbformat.v4.new_code_cell(setup)]
    mapping=[]
    heading='原始代码'
    for i,c in enumerate(original.cells):
        if c.cell_type=='markdown':
            headings=re.findall(r'^#{1,4}\s+(.+)$',c.source,re.M)
            if headings:heading=headings[-1]
        if c.cell_type!='code' or not c.source.strip():continue
        cells.append(nbformat.v4.new_markdown_cell(f'### {heading}'))
        notes=markdown_notes(ch,i)
        if notes:
            cells.append(nbformat.v4.new_markdown_cell(notes,metadata={'purpose':'formula notes','upstream_cell_index':i}))
        mapping.append({'original_index':i,'executed_index':len(cells),'source_sha256':hashlib.sha256(c.source.encode()).hexdigest(),'markdown_notes_sha256':hashlib.sha256(notes.encode()).hexdigest()})
        cells.append(nbformat.v4.new_code_cell(c.source,metadata={'upstream_cell_index':i}))
        cells.append(nbformat.v4.new_code_cell(f'_capture(globals(), {i})',metadata={'purpose':'export only'}))
    nb=nbformat.v4.new_notebook(cells=cells,metadata={'kernelspec':{'name':'reproduction','display_name':'Python reproduction','language':'python'},'reproduction':{'chapter':ch,'data_mode':'declared Eastmoney snapshot adapter','as_of':'2026-11-08'}})
    path=ROOT/'notebooks'/f'ch{ch:02d}.{MODE}.ipynb'
    print('BEGIN',ch,'original cells',len(mapping),flush=True)
    try:
        NotebookClient(nb,timeout=90,kernel_name='reproduction',allow_errors=True,resources={'metadata':{'path':str(ROOT)}}).execute()
    finally:
        nbformat.write(nb,path)
    errors=[{'cell':i,'original_index':c.metadata.get('upstream_cell_index'),'name':o.get('ename'),'message':o.get('evalue')} for i,c in enumerate(nb.cells) for o in c.get('outputs',[]) if o.output_type=='error']
    status={'chapter':ch,'mode':MODE,'notebook':path.relative_to(ROOT).as_posix(),'original_cells':len(mapping),'executed_cells':sum(nb.cells[m['executed_index']].execution_count is not None for m in mapping),'errors':errors,'mapping':mapping}
    (ROOT/'results'/f'ch{ch:02d}{SUFFIX}_status.json').write_text(json.dumps(status,ensure_ascii=False,indent=2),encoding='utf-8')
    body,_=HTMLExporter(template_name='lab').from_notebook_node(nb)
    (ROOT/'results/html'/f'ch{ch:02d}{SUFFIX}.html').write_text(body,encoding='utf-8')
    (ROOT/'scripts'/f'ch{ch:02d}_original.py').write_text('from IPython.display import display\n\n'+'\n\n'.join(f'# %% Original cell {i}\n{c.source}' for i,c in enumerate(original.cells) if c.cell_type=='code' and c.source.strip()),encoding='utf-8')
    print('DONE',ch,'errors',len(errors),flush=True)
    return status

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--chapter',type=int,choices=range(2,9))
    args=parser.parse_args()
    if args.chapter:
        result=run_chapter(args.chapter)
        sys.exit(bool(result['errors']))
    prepare_kernel()
    def launch(ch):
        env=os.environ.copy()
        env['OPENBLAS_NUM_THREADS']='1'
        env['OMP_NUM_THREADS']='1'
        r=subprocess.run([sys.executable,str(Path(__file__).resolve()),'--chapter',str(ch)],env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf-8',errors='replace')
        (ROOT/'results'/f'ch{ch:02d}_execution.log').write_text(r.stdout,encoding='utf-8')
        print(f'CH {ch}: exit {r.returncode}\n'+r.stdout[-1400:],flush=True)
        return r.returncode
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        codes=list(pool.map(launch,range(2,9)))
    sys.exit(any(codes))
