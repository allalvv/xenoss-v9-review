import sys
from pathlib import Path
import nbformat,base64,hashlib,json
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parents[1]))
import run
n=run.execute()
def results(nb):
    out=[]
    for i,c in enumerate(nb.cells,1):
        if c.cell_type=='code':
            t=''.join(o.text for o in c.outputs if 'text' in o)
            imgs=[hashlib.sha256(base64.b64decode(o.data['image/png'])).hexdigest() for o in c.outputs if 'data' in o]
            out.append((i,c.execution_count,t,imgs))
    return out
r=results(n)
for i,num,t,images in r:
    if i in (7,10,23,25,28,37,40):print(i,t)
if '--save' in sys.argv:
    nbformat.write(n,run.NOTEBOOK)
else:
    assert r==results(nbformat.read(run.NOTEBOOK,4))
    print("Saved outputs matched fresh execution.")
    (root/'reproduction.json').write_text(json.dumps(r,indent=2))
