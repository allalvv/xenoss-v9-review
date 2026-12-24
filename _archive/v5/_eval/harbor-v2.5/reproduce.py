"""Owner-only check of the actual seven files, without either mutation or any raw logs."""
import base64, os, sys, tempfile
from prepare import *
from datetime import datetime,timezone

meta=json.loads((root/'inputs.json').read_text())
data=repo/'_data/candidate_sales_calls.csv'
assert sha(data)==meta['data_sha256']
def outputs(path):
    c=json.loads(path.read_bytes())['cells']
    code=[cell for cell in c if cell['cell_type']=='code']
    assert [cell['execution_count'] for cell in code]==list(range(1,21))
    assert all(o.get('name')=='stdout' or 'image/png' in o.get('data',{}) for cell in code for o in cell['outputs'])
    def digest(b):return hashlib.sha256(b).hexdigest()
    texts={cell['id']:digest(''.join(''.join(o['text']) for o in cell['outputs'] if 'text' in o).encode()) for cell in code if any('text' in o for o in cell['outputs'])}
    charts=[digest(base64.b64decode(''.join(o['data']['image/png']))) for cell in code for o in cell['outputs'] if 'data' in o]
    assert len(texts)==16 and len(charts)==2 and meta['data_sha256'] in path.read_text()
    return [(v['id'],v['source']) for v in c],texts,charts
with tempfile.TemporaryDirectory() as d:
    p=Path(d)
    for name in package:
        target=p/name
        target.parent.mkdir(exist_ok=True)
        shutil.copyfile(src/name,target)
        assert meta['package'][name]==sha(target)
    assert tree(p)==meta['package']
    env=dict(os.environ,SALES_CSV=str(data),HF_HUB_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1')
    start=datetime.now(timezone.utc)
    cmd=['uv','run','--offline','--python','3.13','--with-requirements','requirements.txt','python','run.py']
    r=subprocess.run(cmd,cwd=p,env=env,text=True,capture_output=True,timeout=600)
    if r.returncode:raise RuntimeError('Execution failed: '+r.stderr[-450:])
    assert 'WARNING' not in r.stderr and '20 cells' in r.stdout
    end=datetime.now(timezone.utc)
    original=outputs(src/package[-2])
    fresh=outputs(p/'outputs/Sales_Reply_Analysis.executed.ipynb')
    assert original==fresh
    assert all(sha(p/name)==meta['package'][name] for name in package)
    result=dict(started=start.isoformat(),finished=end.isoformat(),command=cmd,source=sha(root/'inputs.json'),offline=True,
                original_count=len(package),stdout=r.stdout,stderr_bytes=len(r.stderr.encode()),text_hashes=fresh[1],chart_hashes=fresh[2])
    print(r.stdout,'Verified all saved results and both figures. No package changes.')
    if '--record' in sys.argv:
        with (root/'reproduction.json').open('x') as out:json.dump(result,out,indent=2,sort_keys=True)
