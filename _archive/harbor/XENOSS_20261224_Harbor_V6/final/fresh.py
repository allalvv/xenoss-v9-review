import json,sys,contextlib,io
from pathlib import Path
here=Path(__file__).parent
ver=sys.argv[1]
c=json.load(open('submission/Sales_Reply_Analysis.ipynb'))['cells']
ns={'__name__':'__main__'}
for i,item in enumerate(c):
 if item['cell_type']!='code':continue
 with contextlib.redirect_stdout(io.StringIO()):exec(''.join(item['source']),ns)
 if 'compare' in ns and 'cases' in ns:break
menus=json.loads((here.parent/'confirm.json').read_text())
result=[]
for r in menus:
 x=list(ns['cases'])[r['x']]
 a,b=r['a'],r['b']
 d,e=ns['compare']([x],[a,b])
 result.append([d.status,e.status,d.reward,e.reward])
(here/(ver+'-confirm.json')).write_text(json.dumps(result,indent=2))
print(ver,len(result))
