import json
from pathlib import Path
from collections import Counter
cases=json.loads(Path('/tests/expected.json').read_text())
got=json.loads(Path('/app/output/status.json').read_text())
assert len(got)==len(cases) and all(t in ('block','clear','review') for t in got)
rows={}
for (group,want),obs in zip(cases,got):
    rows.setdefault(group,Counter())[want+'->'+obs]+=1
hits=sum(want==obs for (_,want),obs in zip(cases,got))
p=Path('/logs/verifier')
(p/'review.json').write_text(json.dumps(dict(correct=hits,total=len(cases),groups=rows),indent=2))
(p/'reward.txt').write_text(str(hits/len(cases))+'\n')
