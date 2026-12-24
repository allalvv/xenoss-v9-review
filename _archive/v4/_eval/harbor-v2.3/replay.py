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
for case in sys.argv[1:]:
    start=time.monotonic()
    nb=nbformat.read(src/'submission/Sales_Reply_Analysis.ipynb',4)
    nbformat.validate(nb)
    original={i:outputs(c) for i,c in enumerate(nb.cells,1) if c.cell_type=='code'}
    edit=changes[case]
    packet=(root/'tasks'/case/'environment/packet.txt').read_text()
    applied=0
    for i,c in enumerate(nb.cells,1):
        if c.cell_type!='code':continue
        if edit and edit[0] in c.source:
            c.source=c.source.replace(*edit);applied+=1
        assert ('@@ C%02d\n'%i+c.source.strip()+'\n') in packet
        c.outputs=[];c.execution_count=None
    assert applied==int(bool(edit))
    nb.cells.append(nbformat.v4.new_code_cell("""import json
a_idx=np.where(Y[win]==1,win,lose)[Y[win]!=Y[lose]]
b_idx=np.where(Y[win]==1,lose,win)[Y[win]!=Y[lose]]
print(json.dumps(dict(signup_auc=auc_values,pair_credit={k:float(credit(v).mean()) for k,v in versions.items()},
  stress_wins=int((diff>1e-6).sum()),n_features=X.shape[1],n_test=len(actual),epoch=epochs['Hybrid'],
  n_pairs=len(win),discordant=int(different.sum()),reaction_correct=int((Z[a_idx]>Z[b_idx]).sum()),
  reward_correct=int((versions['Pairwise'][a_idx]>versions['Pairwise'][b_idx]).sum()))))"""))
    NotebookClient(nb,kernel_name='python3',timeout=300,record_timing=False,resources={'metadata':{'path':str(src/'submission')}}).execute(transport_encryption='required')
    extra=nb.cells.pop()
    r=json.loads(outputs(extra)[0])
    ran=[i for i in original if nb.cells[i-1].execution_count is not None]
    assert len(ran)==20
    r.update(case=case,ran=ran,seconds=round(time.monotonic()-start,2),python=platform.python_version(),
             versions={name:importlib.metadata.version(name) for name in ['numpy','scipy','scikit-learn','torch','transformers','jupyter-client','nbclient','nbformat','matplotlib']},
             changed_stdout=[i for i in ran if outputs(nb.cells[i-1])[0]!=original[i][0]],
             changed_png=[i for i in ran if outputs(nb.cells[i-1])[1]!=original[i][1]],
             packet=sha(root/'tasks'/case/'environment/packet.txt'))
    with (root/f'replay-{case}.json').open('x') as out:json.dump(r,out,indent=2,sort_keys=True)
    print(case,r,flush=True)
