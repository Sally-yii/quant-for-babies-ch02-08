"""Check that formula explanations precede code and all saved outputs survive."""
from pathlib import Path
import hashlib, json, re
import nbformat
from formula_notes import markdown_notes

ROOT = Path(__file__).resolve().parents[1]
record = json.loads((ROOT / 'results/formula_markdown_verification.json').read_text(encoding='utf8'))
note_count = 0
for item in record['notebooks']:
    path = ROOT / 'notebooks' / item['notebook']
    nb = nbformat.read(path, as_version=4)
    payload = json.dumps([{'execution_count': c.get('execution_count'), 'outputs': c.get('outputs')}
                          for c in nb.cells if c.cell_type == 'code'], sort_keys=True, ensure_ascii=False)
    assert hashlib.sha256(payload.encode()).hexdigest() == item['saved_output_sha256'], path
    for index, cell in enumerate(nb.cells):
        if cell.cell_type == 'code':
            assert '# [公式] ' not in cell.source and '# [解释] ' not in cell.source, path
        if cell.metadata.get('purpose') == 'formula notes':
            assert cell.cell_type == 'markdown', path
            assert index + 1 < len(nb.cells) and nb.cells[index + 1].cell_type == 'code', path
            assert '$$' in cell.source or cell.source.startswith('#### 知识点'), path
            note_count += 1
    match = re.fullmatch(r'ch(\d+)\.(snapshot|native)\.ipynb', path.name)
    if match:
        chapter = int(match[1])
        original = nbformat.read(ROOT / f'source/ch{chapter:02d}.original.ipynb', as_version=4)
        for index, cell in enumerate(nb.cells):
            if cell.cell_type != 'code' or 'upstream_cell_index' not in cell.metadata:
                continue
            upstream_index = cell.metadata['upstream_cell_index']
            assert cell.source == original.cells[upstream_index].source
            notes = markdown_notes(chapter, upstream_index)
            if notes:
                assert index > 0 and nb.cells[index - 1].cell_type == 'markdown'
                assert nb.cells[index - 1].source == notes
assert note_count == sum(n['markdown_note_cells'] for n in record['notebooks']) == 47
for chapter in range(2, 9):
    text = (ROOT / f'scripts/ch{chapter:02d}_original.py').read_text(encoding='utf8')
    assert '# [公式]' not in text and '# [解释]' not in text
print(json.dumps({'notebooks': len(record['notebooks']), 'markdown_explanation_cells': note_count,
                  'placement': 'immediately before code', 'saved_outputs_unchanged': True,
                  'original_main_code_unchanged': True}, ensure_ascii=False))
