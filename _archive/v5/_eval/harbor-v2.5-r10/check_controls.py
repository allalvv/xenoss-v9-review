"""Only execute local, known notebook code. Inject the seven exact one-line edits in memory."""
from prepare import *
import os,sys,nbformat
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError
os.environ.update(JUPYTER_PATH=str(Path(sys.prefix)/'share/jupyter'),MPLBACKEND='Agg',
                  SALES_CSV=str(repo/'_data/candidate_sales_calls.csv'))
for key,change in {'r4f':leak,'u2n':gate,'h7z':edges,'b8k':flip,'t5d':conflict,**cases['tasks']}.items():
    if not change: continue
    n=nbformat.read(src/package[-2],4)
    i,=[i for i,c in enumerate(n.cells) if change[0] in c.source]
    n.cells[i].source=n.cells[i].source.replace(*change)
    for c in n.cells:
        if c.cell_type=='code':
            c.outputs=[]
            c.execution_count=None
    try:
        NotebookClient(n,kernel_name='python3',resources={'metadata':{'path':str(src/'submission')}},
                       timeout=240,record_timing=False,allow_errors=False).execute(transport_encryption="required")
    except CellExecutionError:
        j,name=[(j,o.ename) for j,c in enumerate(n.cells,1) for o in c.get('outputs',[]) if o.output_type=='error'][0]
        print(key,'mutated cell',i+1,'first failure in cell',j,name,flush=True)
    else:
        print(key,'no exception',flush=True)
