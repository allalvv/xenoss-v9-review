"""Run from this directory with the repository's pinned Python 3.13 environment."""
import hashlib
import json
import os
from pathlib import Path
import sys
import nbformat
from nbclient import NotebookClient

here=Path(__file__).resolve().parent
repo=here.parents[3]
source=repo/'submission/Sales_Reply_Analysis.ipynb'
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
files=[source,source.with_name('Sales_Reply_Reward.pdf'),repo/'_data/candidate_sales_calls.csv',
       repo/'README.md',repo/'VALIDATION.md',repo/'run.py',repo/'requirements.txt',next(repo.glob('Take*pdf'))]
hashes={str(p.relative_to(repo)):digest(p) for p in files}
assert hashes[str(source.relative_to(repo))]=='8ea81f8cc21065728fe6e5fd0209b4559fd915be5f7cb77a5b5a3007e92958c5'
assert hashes['_data/candidate_sales_calls.csv']=='7ae7f3036e3aecd6c7145f6ccf941d669f14e3ce4e18f70e8e214d6a8c2894f1'
os.environ.update(SALES_CSV=str(files[2]),HF_HUB_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',
                  MPLBACKEND='Agg',JUPYTER_PATH=str(Path(sys.prefix)/'share/jupyter'))
nb=nbformat.read(source,4)
nbformat.validate(nb)
def outputs(cell):
    assert all(o.get('name')=='stdout' or 'image/png' in o.get('data',{}) for o in cell.outputs)
    return (''.join(o.text for o in cell.outputs if o.get('name')=='stdout'),
            [o.data['image/png'] for o in cell.outputs if 'image/png' in o.get('data',{})])
cells=[c for c in nb.cells if c.cell_type=='code']
before=[outputs(c) for c in cells]
for cell in cells:
    cell.outputs=[]
    cell.execution_count=None
nb.cells.append(nbformat.v4.new_code_cell((here/'checks.py').read_text()))
NotebookClient(nb,kernel_name='python3',timeout=300,record_timing=False,
               resources={'metadata':{'path':str(source.parent)}}).execute(transport_encryption='required')
assert len(cells)==25 and before==[outputs(c) for c in cells]
assert sum(len(images) for _,images in before)==2
report=json.loads(outputs(nb.cells[-1])[0])
report['hashes']=hashes
report['scripts']={f.name:digest(f) for f in [here/'audit.py',here/'checks.py']}
report['reproduction']={'code_cells':len(cells),'images':2,'output_match':True,'python':sys.version.split()[0]}
assert all(digest(p)==hashes[str(p.relative_to(repo))] for p in files)
rendered=json.dumps(report,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n'
if '--record' in sys.argv:
    with (here/'results.json').open('x') as out:
        out.write(rendered)
else:
    assert json.loads((here/'results.json').read_text())==report
print('PASS: inputs, 25 cells, all printed results, both PNGs and independent checks.')
