"""Verify all upstream extras, classroom code coverage, labs and navigation."""
from pathlib import Path
from urllib.parse import unquote
import ast, hashlib, importlib.metadata, json, re, sys
import nbformat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reproduce_extras import Blocks

upstream = json.loads((ROOT / 'extras/upstream.json').read_text(encoding='utf8'))
for entry in upstream['files']:
    data = (ROOT / entry['path']).read_bytes()
    assert hashlib.sha1(f'blob {len(data)}\0'.encode() + data).hexdigest() == entry['git_blob_sha'], entry['path']
    if entry['path'].endswith('.py'):
        ast.parse(data.decode('utf8'), filename=entry['path'])
assert len(upstream['files']) == 42
assert sum(e['path'].endswith('.py') for e in upstream['files']) == 12

coverage = []
for number in range(1, 6):
    folder = ROOT / f'extras/lecture-{number:02d}'
    parser = Blocks()
    parser.feed((folder / 'index.html').read_text(encoding='utf8'))
    expected = [b for b in parser.blocks if b['language'] in ('python', 'sql')]
    actual = json.loads((folder / 'code_blocks.json').read_text(encoding='utf8'))
    assert expected == actual
    if number >= 3:
        exported = (folder / 'classroom_examples.py').read_text(encoding='utf8')
        for block in expected:
            if block['language'] == 'python':
                assert block['source'] in exported
        ast.parse(exported)
    coverage.append({'lecture': number, 'python': sum(b['language'] == 'python' for b in actual),
                     'sql': sum(b['language'] == 'sql' for b in actual)})

reports = []
for number in (3, 4, 5):
    output = ROOT / f'results/extras/lecture-{number:02d}'
    report = json.loads((output / 'lab/quality_report.json').read_text(encoding='utf8'))
    assert report['data_kind'] == 'SIMULATION_ONLY_NOT_REAL_A_SHARE_RESULTS'
    assert all(report['checks'].values())
    nb = nbformat.read(ROOT / f'notebooks/extra{number:02d}.executed.ipynb', as_version=4)
    assert all(c.execution_count is not None for c in nb.cells if c.cell_type == 'code')
    assert not [o for c in nb.cells for o in c.get('outputs', []) if o.output_type == 'error']
    figures = list((output / 'figures').glob('*.png'))
    for figure in figures:
        assert figure.read_bytes().startswith(b'\x89PNG\r\n\x1a\n')
        assert figure.with_suffix('.svg').is_file()
    reports.append({'lecture': number, 'checks_passed': len(report['checks']), 'figures': len(figures),
                    'csv_tables': len(list((output / 'lab').glob('*.csv')))})
assert [r['checks_passed'] for r in reports] == [16, 19, 22]
assert sum(r['figures'] for r in reports) == 12

# Check relative file paths, explicit anchors and exact chapter source-line links.
documents = [ROOT / 'README.md', ROOT / 'extras/README.md', ROOT / 'docs/extras-practice.md',
             ROOT / 'notebooks/README.md', ROOT / 'scripts/README.md', ROOT / 'results/README.md']
checked = 0
for document in documents:
    text = document.read_text(encoding='utf8')
    for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)', text):
        if target.startswith(('https://', 'http://', 'mailto:')):
            continue
        path, _, fragment = target.partition('#')
        resolved = (document.parent / unquote(path)).resolve() if path else document
        assert resolved.exists(), (document, target)
        if fragment.startswith('L'):
            m = re.fullmatch(r'L(\d+)-L(\d+)', fragment)
            assert m and 1 <= int(m[1]) <= int(m[2]) <= len(resolved.read_text(encoding='utf8').splitlines()), target
        elif fragment:
            assert f'id="{fragment}"' in resolved.read_text(encoding='utf8'), (document, target)
        checked += 1

result = {'upstream_files_hash_verified': len(upstream['files']), 'original_python_files': 12,
          'classroom_coverage': coverage, 'new_lab_runs': reports, 'navigation_links_checked': checked, 'errors': []}
(ROOT / 'results/extras/all_lectures_verification.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf8')
versions = {p: importlib.metadata.version(p) for p in ('numpy', 'pandas', 'scipy', 'matplotlib', 'nbformat', 'nbclient', 'nbconvert')}
(ROOT / 'results/extras/environment.json').write_text(json.dumps({'python': sys.version.split()[0], 'packages': versions}, indent=2), encoding='utf8')
print(json.dumps(result, ensure_ascii=False))
