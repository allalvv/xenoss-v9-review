from prepare import *
import csv,collections
from difflib import unified_diff
for f in ['README.md','VALIDATION.md']:
 doc=(artifact/f).read_text()
 for link in re.findall(r'\]\(([^)]+)\)',doc):
    if link.startswith('https:'): continue
    path,_,frag=link.partition('#')
    p=artifact/(path or f)
    assert p.exists()
    if frag:
        assert frag in [re.sub('[^a-z0-9 -]','',t.lower()).replace(' ','-') for t in re.findall('^#+ (.*)$',p.read_text(),re.M)]
 print(f,'internal links ok')
assert all(sha(artifact/f)==sha(src/f) for f in package)
assert all(sha(root/'before'/f)==sha(root.parent/'harbor-v2.5-r6/frozen'/f) for f in package)
print('Changed files:',[f for f in package if sha(artifact/f)!=sha(root/'before'/f)])
snapshots=[json.loads((d/package[-2]).read_bytes())['cells'] for d in (root/'before',src)]
print('Source edits in cells:',[i for i,(a,b) in enumerate(zip(*snapshots),1) if a['source']!=b['source']])
calls=collections.defaultdict(list)
for r in csv.DictReader((repo/'_data/candidate_sales_calls.csv').open(encoding='utf-8-sig')):
    if r['call_date']>='2025-10-01':calls[r['call_id']].append(r)
def policy(cells):
    env={'re':re}
    for i in [6,9,35]: exec(''.join(cells[i-1]['source']),env)
    return env['screen']
a,b=map(policy,snapshots)
counts=collections.Counter()
for c in calls.values():
    c.sort(key=lambda t:int(t['turn_id']))
    h=[t['text'] for t in c[:7] if t['speaker']=='CUSTOMER']
    s=c[7]['text']
    assert a(h,s)==b(h,s)
    counts[b(h,s)[0]]+=1
assert counts=={'clear':196,'review':49}
print('Same decision and reason for all 245 historical replies:',dict(counts))
old,new=[json.loads((d/'reproduction.json').read_text()) for d in (root.parent/'harbor-v2.5-r6',root)]
assert len(old)==len(new)==24 and old[:-1]==new[:-1] and new[-1][2].startswith(old[-1][2])
print('All prior results and PNGs identical. Only added text:',new[-1][2][len(old[-1][2]):].strip())
assert not (artifact/'outputs').exists()

