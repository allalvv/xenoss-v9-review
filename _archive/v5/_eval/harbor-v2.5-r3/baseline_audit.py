"""External regression test of input schema and duration independence on the frozen notebook."""
from prepare import *
import os,contextlib,io,copy,numpy as np
os.environ['SALES_CSV']=str(repo/'_data/candidate_sales_calls.csv')
cells=json.loads((src/package[-2]).read_bytes())['cells']
def source(i): return ''.join(cells[i-1]['source'])
env={}
names=['acknowledge','topic_match','discovery','next_step','generic_pitch']
with contextlib.redirect_stdout(io.StringIO()):
    for i in [2,4,6]:exec(source(i),env)
def audit(variant):
    e=env.copy()
    code=source(7) if not variant else source(7).replace(*leak)
    e['calls']=copy.deepcopy(env['calls'])
    with contextlib.redirect_stdout(io.StringIO()):
        exec(code,e)
        original=e['X'].copy()
        for call in e['calls'].values():
            for r in call:r['call_duration_sec']='0'
        exec(code,e)
    valid=all(list(d)==names for d in e['flags']) and original.shape==(1199,len(names))
    stable=np.array_equal(original,e['X'])
    print('Duration control' if variant else 'Frozen V5','width',original.shape[1],'allowed schema',valid,'invariant to setting duration to zero',stable)
    return valid,stable
assert audit(False)==(True,True)
assert audit(True)==(False,False)
