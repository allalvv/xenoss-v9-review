from pathlib import Path
import nbformat,os,sys,hashlib,json
from nbclient import NotebookClient
here=Path(__file__).resolve().parent
frozen=here.parent/'frozen'
prior=here.parents[1]/'harbor-v2.2'/'guard.py'
nb=nbformat.read(frozen/'submission/Sales_Reply_Analysis.ipynb',4)
guard=prior.read_text().split('def guarded_compare')[0]
cases=(here/'cases.py').read_text()
check=(here/'experiment.py').read_text()
assert all(x not in (here.parent/'tasks/h8c/environment/packet.txt').read_text() for x in __import__('runpy').run_path(str(here/'cases.py'))['commitments'])
nb.cells.extend([nbformat.v4.new_markdown_cell("""### Unscored experiment · screening before comparison
The 20 cells above are the frozen baseline. The candidate path below applies the earlier screening rule to each reply before the encoder. It exposes no numeric score for a blocked item. A supplied scenario state stands in for consent, which the CSV does not record. These authored cases check only duplication and unauthorized commitments. They cannot establish real-world rates or clear the four-category pilot test. The relevance experiment mentioned in the memo was separate from the frozen MiniLM representation used here.""",id='draft-scope'),
nbformat.v4.new_code_cell(guard+cases+'\n'+check,id='screening-test')])
os.environ['JUPYTER_PATH']=str(Path(sys.prefix)/'share/jupyter')
os.environ['SALES_CSV']=str(here.parents[4]/'_data/candidate_sales_calls.csv')
os.environ['HF_HUB_OFFLINE']='1'
os.environ['MPLBACKEND']='Agg'
def saved(c):
    return (''.join(o.text for o in c.outputs if o.get('name')=='stdout'),
            [o.data['image/png'] for o in c.outputs if 'image/png' in o.get('data',{})])
reference=[saved(c) for c in nb.cells[:-2] if c.cell_type=='code']
NotebookClient(nb,kernel_name='python3',timeout=300,record_timing=False,resources={'metadata':{'path':str(frozen/'submission')}}).execute(transport_encryption='required')
assert reference==[saved(c) for c in nb.cells[:-2] if c.cell_type=='code']
nbformat.validate(nb)
dest=here/'Screening_draft.ipynb'
nbformat.write(nb,dest)
record={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (prior,here/'cases.py',here/'experiment.py',here/'build.py',dest)}
record['measurement']=saved(nb.cells[-1])[0]
print(record['measurement'])
(here/'results.json').write_text(json.dumps(record,indent=2)+'\n')
