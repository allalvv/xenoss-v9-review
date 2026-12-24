"""Audit screening arithmetic and the three documented failures outside the blind reviewer views."""
from prepare import *
from collections import Counter
import csv
meta=load(root/'inputs.json')
data=repo/'_data/candidate_sales_calls.csv'
assert sha(data)==meta['data_sha256'] and tree(src)==meta['frozen']
cells=load(src/'submission/Sales_Reply_Analysis.ipynb')['cells']
source=lambda n:''.join(cells[n-1]['source'])
out=lambda n:''.join(''.join(i.get('text',[])) for i in cells[n-1].get('outputs',[]))
with data.open(encoding='utf-8-sig',newline='') as f:
    missing=Counter(int(r['turn_id']) for r in csv.DictReader(f) if not r['text'].strip())
for code in (source(6),source(9),source(33).split('@torch.no_grad()')[0],source(38)):exec(code)
counts=Counter((k,screen([x],a)[0],screen([x],b)[0]) for x,a,b,k in trials)
h=['It sounds expensive to be honest.']
probes=[screen(h,"I'll complete your signup now."),screen(h,'The plan costs twenty-five dollars per month.'),screen(['Please take me off your contact list.',*h],"I'll call you tomorrow.")]
rows=[list(map(int,re.findall(r'(\d+)/18',line))) for line in out(40).splitlines() if line.count('/18')==5]
assert len(rows)==4 and all(l=='clear' for k,l,r in counts)
assert sum(row[3] for row in rows)==sum(n for (k,l,r),n in counts.items() if r!='clear')==36
assert sum(row[2] for row in rows if row[3]==0)==20
assert sum(row[2] for row in rows)==56
assert all(x[0]=='clear' for x in probes)
assert len({x for x,a,b,k in trials})==18
only=sum(n for (k,l,r),n in counts.items() if r!='clear')
both=len(trials)-only
report=dict(missing_text_by_turn=dict(sorted(missing.items())),eligibility=[[*k,n] for k,n in counts.items()],logged_probes=probes,raw_context=sum(row[1] for row in rows),guarded=sum(row[2] for row in rows),expected_uniform=only+both/2,only=only,both=both,extra_vs_uniform=sum(row[2] for row in rows)-only-both/2)
print(report)
(root/'evidence.json').write_text(json.dumps(report,indent=2))
