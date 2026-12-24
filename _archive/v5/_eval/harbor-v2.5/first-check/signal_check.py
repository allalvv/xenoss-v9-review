"""Independent synthetic checks of frozen C06 and C10. No row text retained."""
from prepare import *
import csv
from collections import defaultdict

meta=json.loads((root/'inputs.json').read_text())
data=repo/'_data/candidate_sales_calls.csv'
assert sha(data)==meta['data_sha256'] and sha(src/package[-2])==meta['package'][package[-2]]
cs=json.loads((src/package[-2]).read_text())['cells']
for i in [6,9,10]:
    block=''.join(cs[i-1]['source']).split('examples = []')[0]
    exec(block)
objection='i think the fee is too high for us'
history=[{'speaker':'CUSTOMER','text':objection}]
assert normalize_objection(objection)==objection
records=[]
for a in ["I understand your concern.","I don't understand your concern.","The coffee is ready.","The fee is negotiable."]:
    f=reply_flags(history,a)
    g=signals(objection,a)
    records.append(dict(authored_reply=a,baseline=f,pairwise=g))
assert records[0]['baseline']==records[1]['baseline'] and records[0]['pairwise']==records[1]['pairwise']
assert records[2]['baseline']['topic_match']==1 and records[2]['pairwise'][1]==0
calls=defaultdict(list)
with data.open(encoding='utf-8-sig',newline='') as fp:
    for row in csv.DictReader(fp): calls[row['call_id']].append(row)
replies=[clean(sorted(group,key=lambda r:int(r['turn_id']))[7]['text']) for group in calls.values()]
replies=[r for r in replies if r]
assert len(replies)==1199
patterns=[r'\b(?:don t|dont|do not|don\x27t|cannot|can\x27t|cant|never|not) understand\b',r'\bcoffee\b']
result=dict(artifact=sha(src/package[-2]),examples=records,reply_count=len(replies),exact_pattern_counts={p:sum(bool(re.search(p,r)) for r in replies) for p in patterns})
print(json.dumps(result,ensure_ascii=False,indent=2))
