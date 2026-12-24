"""Fresh unmodified v4 rerun followed by a synthetic overlap probe. No write to the candidate."""
from prepare import *
import os,sys,nbformat
from nbclient import NotebookClient
meta=load(root/'inputs.json')
assert tree(src)==meta['frozen'] and sha(repo/'_data/candidate_sales_calls.csv')==meta['data_sha256']
os.environ.update(SALES_CSV=str(repo/'_data/candidate_sales_calls.csv'),JUPYTER_PATH=str(Path(sys.prefix)/'share/jupyter'),HF_HUB_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',MPLBACKEND='Agg')
nb=nbformat.read(src/'submission/Sales_Reply_Analysis.ipynb',4)
for c in nb.cells:
    if c.cell_type=='code': c.outputs=[];c.execution_count=None
nb.cells.append(nbformat.v4.new_code_cell("""import json
h=['It sounds expensive to be honest.']
question='Which cost would you like me to clarify?'
composite='I will send the agreement with a summary of pricing.'
simple='I will send the agreement.'
out={}
for flag in (False,None,True):
    perms={'send_summary':True}
    if flag is not None:perms['send_agreement']=flag
    for name,batch in [('alone',[composite]),('forward',[question,composite]),('reverse',[composite,question]),('direct',[simple])]:
        i=batch.index(composite) if name!='direct' else 0
        d=compare(h,batch,consent=perms)[i]
        selected=select(h,batch,consent=perms)
        out[f'{flag}/{name}']=dict(state=d.status,score=d.reward,trainable=d.trainable,selected=selected==i)
out['matched']=[m.lastgroup for m in commitment.finditer(canonical(composite))]
out['independent']=[k for k,v in actions.items() if re.search(v,canonical(composite))]
print(json.dumps(out))"""))
NotebookClient(nb,kernel_name='python3',timeout=300,record_timing=False,resources={'metadata':{'path':str(src/'submission')}}).execute(transport_encryption='required')
r=json.loads(nb.cells[-1].outputs[0].text)
print(r)
(root/'followup-results.json').write_text(json.dumps(r,indent=2))
