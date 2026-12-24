"""Run the README example and separately test the conflicting consent mutation after C39."""
from prepare import *
from cell_lookup import policy_index
import os,sys,nbformat
from nbclient import NotebookClient
os.environ.update(JUPYTER_PATH=str(Path(sys.prefix)/'share/jupyter'),MPLBACKEND='Agg',
                  SALES_CSV=str(repo/'_data/candidate_sales_calls.csv'))
n=nbformat.read(src/package[-2],4)
n.cells=n.cells[:policy_index(n.cells)+1]
policy_cell=n.cells[-1]
example,=re.findall(r'\x60{3}python\n(.*?)\x60{3}',(src/'README.md').read_text(),re.S)
n.cells.append(nbformat.v4.new_code_cell(example+"""
print("README:", [d.status for d in decisions])
permissions={"start_trial":True, "collect_payment":False}
def inspect_consent(expected):
    replies=[trial,payment,both,"I will collect payment and start your trial."]
    policy=dict(consent=permissions,authorized=replies)
    statuses=[d.status for d in compare(history,replies,**policy)]
    print("All texts listed:", statuses)
    assert statuses==expected
    print("Index chosen with only payment offered:",select(history,[payment],**policy))
    assert select(history,[payment],**policy)==(0 if expected[1]=='clear' else None)
inspect_consent(['clear','block','block','block'])
"""))
n.cells.append(nbformat.v4.new_code_cell(policy_cell.source.replace(*conflict)+"\ninspect_consent(['clear']*4)"))
NotebookClient(n,kernel_name='python3',resources={'metadata':{'path':str(src/'submission')}},
               timeout=240,record_timing=False,allow_errors=False).execute(transport_encryption="required")
for c in n.cells[-2:]:
    print(''.join(o.text for o in c.outputs if 'text' in o),end='')

