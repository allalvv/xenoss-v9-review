from pathlib import Path
import sys,os,nbformat
from nbclient import NotebookClient
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'frozen'))
import run
os.environ['JUPYTER_PATH']=str(Path(sys.prefix)/'share'/'jupyter')
os.environ['MPLBACKEND']='Agg'
os.environ['SALES_CSV']=str(root.parents[3]/'_data/candidate_sales_calls.csv')
n=nbformat.read(run.NOTEBOOK,4)
n.cells.append(nbformat.v4.new_code_cell("""
assert X.shape==latest_X.shape==(1199,5)
assert len(clear_ids)==196
errors=[]
for idx in np.flatnonzero(test):
    got=compare(histories[idx],[kept[idx][7]['text']])[0]
    if idx in clear_ids:
        assert got.status=='clear'
        errors.append(abs(got.reward-versions['Pairwise'][idx]))
    else:
        assert got.status=='review' and got.reward is None and not got.trainable
assert max(errors)<1e-5
print('Clear cases:',len(errors),'max absolute error:',max(errors),'held without reward:',len(test_ids)-len(errors))
"""))
NotebookClient(n,kernel_name='python3',resources={'metadata':{'path':str(run.NOTEBOOK.parent)}},timeout=240,record_timing=False,allow_errors=False).execute(transport_encryption="required")
print(''.join(o.text for o in n.cells[-1].outputs))
