"""Run only the inspected, frozen candidate code from the repository root, offline."""
import contextlib, io, json, os, sys
from prepare import changes, root, src, sha
os.chdir(root.parents[1])
meta=json.loads((root/'inputs.json').read_text())
nb=src/'Sales_Reply_Analysis.ipynb'
assert sha(nb)==meta['frozen'][nb.name] and sha(root.parents[1]/'data/candidate_sales_calls.csv')==meta['data_sha256']
assert os.environ['HF_HUB_OFFLINE']=='1'
cells=json.loads(nb.read_text())['cells']
case=sys.argv[1]
env={}
applied=0
deltas={}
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
    ran.append(i)
    saved=''.join(''.join(o['text']) for o in c['outputs'])
    if saved!=stream.getvalue():
        deltas[i]='chart displayed, no saved output' if i in (18,26) else 'stream differs'
assert applied==int(bool(changes[case]))
r=dict(case=case,ran=ran,differences=deltas,signup_auc=env['auc_values'],
       pair_credit={k:float(env['credit'](v).mean()) for k,v in env['versions'].items()},
       stress_wins=int((env['diff']>1e-6).sum()),n_features=env['X'].shape[1],
       n_test=len(env['actual']),epoch=env['epochs']['Hybrid'],n_pairs=len(env['win']))
(root/f'replay-{case}.json').write_text(json.dumps(r,indent=2)+'\n')
print(r)
