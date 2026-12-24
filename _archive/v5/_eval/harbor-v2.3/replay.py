"""Run only the inspected, frozen candidate code from the repository root, offline."""
import contextlib, io, json, os, sys
from prepare import changes, root, src, sha
os.chdir(root.parents[3])
meta=json.loads((root/'inputs.json').read_text())
nb=src/'Sales_Reply_Analysis.ipynb'
assert sha(nb)==meta['frozen'][nb.name] and sha(root.parents[3]/'_data/candidate_sales_calls.csv')==meta['data_sha256']
assert os.environ['HF_HUB_OFFLINE']=='1'
cells=json.loads(nb.read_text())['cells']
case=sys.argv[1]
env={}
applied=0
deltas={}
plots={}
import time
started=time.monotonic()
ran=[]
for i,c in enumerate(cells,1):
    if c['cell_type']!='code':continue
    code=''.join(c['source'])
    if changes[case] and changes[case][0] in code:
        code=code.replace(*changes[case])
        applied+=1
    stream=io.StringIO()
    with contextlib.redirect_stdout(stream):
        exec(compile(code,f'C{i:02}','exec'),env)
    if i==14:
        def capture(img):
            assert img.data.startswith(b'\x89PNG')
            plots[i]=len(img.data)
        env['display']=capture
    if i==2:
        assert env['source'].resolve()==(root.parents[3]/'_data/candidate_sales_calls.csv').resolve()
    ran.append(i)
    saved=''.join(''.join(o['text']) for o in c['outputs'] if o['output_type']=='stream')
    if i not in (18,26) and saved!=stream.getvalue():
        deltas[i]='stream differs'
assert applied==int(bool(changes[case]))
assert set(plots)=={18,26}
r=dict(plot_bytes=plots,seconds=round(time.monotonic()-started,3),case=case,ran=ran,differences=deltas,signup_auc=env['auc_values'],
       pair_credit={k:float(env['credit'](v).mean()) for k,v in env['versions'].items()},
       stress_wins=int((env['diff']>1e-6).sum()),n_features=env['X'].shape[1],
       n_test=len(env['actual']),epoch=env['epochs']['Hybrid'],n_pairs=len(env['win']))
(root/f'replay-{case}.json').write_text(json.dumps(r,indent=2)+'\n')
print(r)
