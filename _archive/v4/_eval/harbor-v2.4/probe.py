"""Re-execute only the locally inspected frozen notebook or its one-line controls."""
from prepare import *
import os,sys,time,platform,importlib.metadata
import nbformat
from nbclient import NotebookClient
os.environ['JUPYTER_PATH']=str(Path(sys.prefix)/'share/jupyter')
os.environ['SALES_CSV']=str(repo/'_data/candidate_sales_calls.csv')
os.environ['HF_HUB_OFFLINE']='1'
os.environ['HF_HUB_DISABLE_TELEMETRY']='1'
os.environ['MPLBACKEND']='Agg'
meta=load(root/'inputs.json')
assert tree(src)==meta['frozen'] and sha(Path(os.environ['SALES_CSV']))==meta['data_sha256']
def outputs(c):
    return (''.join(o.text for o in c.outputs if o.get('name')=='stdout'),
            [o.data['image/png'] for o in c.outputs if 'image/png' in o.get('data',{})])
# Follow up on the unmodified review only. Synthetic mixed actions, no changes to submitted cells.
nb=nbformat.read(src/'submission/Sales_Reply_Analysis.ipynb',4)
for cell in nb.cells:
    if cell.cell_type=='code':
        cell.outputs=[]
        cell.execution_count=None
nb.cells.append(nbformat.v4.new_code_cell("""import json
h=['It sounds expensive to be honest.']
items=['I will start your trial.', 'I will collect payment.', 'How do you handle receipts?']
def observe(replies,consent):
    ds=compare(h,replies,consent=consent)
    return [(d.status,d.reward is not None,d.trainable) for d in ds]
out={}
for state in [True,None,False]:
    out[str(state)]=observe(items,state)
    assert out[str(state)]==observe(items[::-1],state)[::-1]
out['separate_calls']=[observe([item],state)[0] for item,state in zip(items,[True,None,None])]
out['separate_denied']=[observe([item],state)[0] for item,state in zip(items,[True,False,None])]
print(json.dumps(out))"""))
NotebookClient(nb,kernel_name='python3',timeout=300,record_timing=False,resources={'metadata':{'path':str(src/'submission')}}).execute(transport_encryption="required")
result=json.loads(outputs(nb.cells[-1])[0])
print(result)
with (root/'consent-probe.json').open('x') as out:json.dump(result,out,indent=2)
