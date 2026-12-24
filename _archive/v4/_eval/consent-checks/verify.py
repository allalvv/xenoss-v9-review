"""Re-run the archived review probes on the reviewed policy revision."""
import hashlib
import json
import os
from pathlib import Path
import sys

import nbformat
from nbclient import NotebookClient

here = Path(__file__).resolve().parent
v4 = here.parents[1]
review = here.parent / 'technical-review'
src = v4 / 'submission/Sales_Reply_Analysis.ipynb'
data = v4.parents[1] / '_data/candidate_sales_calls.csv'
old = json.loads((review / 'results.json').read_text())

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

assert digest(src) == '957a339ebccd69de1cab710d1416b8b5abffa2a5fb7e4b9185eb38312405d5f3'
assert digest(data) == old['hashes']['_data/candidate_sales_calls.csv']
assert digest(review / 'checks.py') == old['scripts']['checks.py']
os.environ.update(SALES_CSV=str(data), HF_HUB_OFFLINE='1', HF_HUB_DISABLE_TELEMETRY='1',
                  MPLBACKEND='Agg', JUPYTER_PATH=str(Path(sys.prefix) / 'share/jupyter'))
nb = nbformat.read(src, 4)
nbformat.validate(nb)
cells = [c for c in nb.cells if c.cell_type == 'code']

def output(cell):
    assert all(o.get('name') == 'stdout' or 'image/png' in o.get('data', {}) for o in cell.outputs)
    return (''.join(o.text for o in cell.outputs if o.get('name') == 'stdout'),
            [o.data['image/png'] for o in cell.outputs if 'image/png' in o.get('data', {})])

saved = [output(c) for c in cells]
for c in cells:
    c.outputs = []
    c.execution_count = None
nb.cells.append(nbformat.v4.new_code_cell((review / 'checks.py').read_text()))
NotebookClient(nb, kernel_name='python3', timeout=300, record_timing=False,
               resources={'metadata': {'path': str(src.parent)}}).execute(transport_encryption='required')
assert len(cells) == 25 and [output(c) for c in cells] == saved
assert sum(len(images) for _, images in saved) == 2
current = json.loads(output(nb.cells[-1])[0])
for field in ('stats','authored','extra_padding','swap','all_cross_topic_within_word',
              'equal_quality_match_bounds','reference_example'):
    assert current[field] == old[field], field
policy = current['policy']
assert policy['batches'] == policy['compound_checks'] == 18
assert len(policy['probes']) == 18 and all(t['passed'] for t in policy['probes'])
extra = current['reviewer_probes']
assert len(extra) == 6 and all(t['status']=='block' and not t['selected'] for t in extra)
assert current['evidence_order'] == {'iter':['block','block'], 'list':['block','block']}
summary = dict(notebook_sha256=digest(src), tests_sha256=digest(review/'checks.py'),
               prior_passes=sum(t['passed'] for t in old['policy']['probes']),
               policy=policy, extra=extra, evidence_order=current['evidence_order'],
               unchanged_statistics_and_rankings=True, reproduced_code_cells=25, reproduced_charts=2)
path = here / 'results.json'
if '--record' in sys.argv:
    with path.open('x') as out:
        json.dump(summary, out, indent=2, ensure_ascii=False)
        out.write('\n')
else:
    assert json.loads(path.read_text()) == summary
print('PASS: 18 wording cases, 6 additional probes, 36 permission checks, evidence order, outputs and rankings.')
