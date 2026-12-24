import os,json,contextlib,io
from pathlib import Path
root=Path(__file__).resolve().parent
os.environ['SALES_CSV']=str(root.parents[3]/'_data/candidate_sales_calls.csv')
def data(folder):
    env={}
    cells=json.loads((root/folder/'submission/Sales_Reply_Analysis.ipynb').read_bytes())['cells']
    with contextlib.redirect_stdout(io.StringIO()):
        for c in cells[:12]:
            if c['cell_type']=='code':exec(''.join(c['source']),env)
    return env
a,b=map(data,['before','frozen'])
assert a['pairs']==b['pairs']
assert all(i['id']==j['id'] for i,j in zip(a['examples'],b['examples'],strict=True))
print('Pair indices identical:', {k:len(v) for k,v in a['pairs'].items()})
print('Changed need sets:',sum(i['needs']!=j['needs'] for i,j in zip(a['examples'],b['examples'])))
def signals(env):return [env['signals'](i['x'],i['reply']) for i in env['examples']]
assert signals(a)==signals(b)
print('Unchanged reward features:',len(signals(a)))
