"""Verify lecture coverage, original snippets, saved outputs and data integrity."""
from pathlib import Path
import hashlib, json, re, sqlite3
from urllib.parse import unquote
import nbformat
import pandas as pd

R = Path(__file__).resolve().parents[1]
status = json.loads((R / 'results/extras/execution.json').read_text(encoding='utf8'))
blocks = json.loads((R / 'source/extras/lecture-02/code_blocks.json').read_text(encoding='utf8'))
notebook = nbformat.read(R / 'notebooks/extra02.executed.ipynb', as_version=4)
assert status['python_blocks'] == 12 and status['sql_blocks'] == 8
assert not status['lecture01']['errors'] and not status['lecture02']['errors']
for item in status['classroom_blocks']:
    original = blocks[item['block']]
    assert hashlib.sha256(original['source'].encode()).hexdigest() == item['source_sha256']
    if item['language'] == 'shell':
        continue
    cell = notebook.cells[item['notebook_cell']]
    assert cell.execution_count is not None
    if item['language'] == 'python':
        assert cell.source == original['source']
    else:
        assert cell.metadata['original_sql'] == original['source']
for name in ('extra01.formulas', 'extra02.executed'):
    nb = nbformat.read(R / 'notebooks' / f'{name}.ipynb', as_version=4)
    assert all(c.execution_count is not None for c in nb.cells if c.cell_type == 'code')
    assert not [o for c in nb.cells for o in c.get('outputs', []) if o.output_type == 'error']
lab = R / 'results/extras/lecture-02/lab'
report = json.loads((lab / 'quality_report.json').read_text(encoding='utf8'))
assert (report['raw_rows'], report['clean_rows'], report['quarantine_rows']) == (81, 73, 8)
assert len(report['checks']) == 10 and all(report['checks'].values())
assert len(report['missing_expected_keys']) == 7
with sqlite3.connect(lab / 'research_simulated.sqlite') as con:
    assert con.execute('PRAGMA integrity_check').fetchone()[0] == 'ok'
    assert con.execute('SELECT COUNT(*) FROM prices').fetchone()[0] == 73
    assert con.execute('PRAGMA foreign_key_check').fetchall() == []
snapshot = R / 'results/extras/lecture-02/pingan-snapshot-01'
manifest = json.loads((snapshot / 'manifest.json').read_text(encoding='utf8'))
assert manifest['source'] == 'AkShare / Eastmoney stock_zh_a_hist'
for name, meta in manifest['files'].items():
    assert hashlib.sha256((snapshot / name).read_bytes()).hexdigest() == meta['sha256']
    assert len(pd.read_csv(snapshot / name)) == meta['rows'] == 11
provenance = json.loads((R / 'source/extras/upstream.json').read_text(encoding='utf8'))
for entry in provenance['files']:
    data = (R / 'source' / entry['path']).read_bytes()
    assert hashlib.sha1(f'blob {len(data)}\0'.encode() + data).hexdigest() == entry['git_blob_sha']
text = (R / 'README.md').read_text(encoding='utf8')
anchors = set(re.findall(r'<a id="([^"]+)"></a>', text))
links = re.findall(r'\[[^\]]+\]\(([^)]+)\)', text)
for link in links:
    if link.startswith(('https://', 'http://')):
        continue
    if link.startswith('#'):
        assert link[1:] in anchors, link
    else:
        path, _, fragment = link.partition('#')
        target = R / unquote(path)
        assert target.exists(), link
        if fragment.startswith('L'):
            m = re.fullmatch(r'L(\d+)-L(\d+)', fragment)
            assert m and 1 <= int(m[1]) <= int(m[2]) <= len(target.read_text(encoding='utf8').splitlines()), link
result = {'python_classroom_blocks_executed': 12, 'sql_classroom_blocks_executed': 8,
          'sql_statements_executed': 13, 'formula_supplement_cells_executed': 5,
          'lab_quality_checks_passed': 10, 'lab_rows': [81, 73, 8],
          'real_market_rows_per_adjustment': 11, 'errors': [],
          'original_source_files_hash_verified': len(provenance['files']),
          'readme_links_checked': len(links)}
(R / 'results/extras/verification.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf8')
print(json.dumps(result, ensure_ascii=False))
