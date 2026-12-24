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
assert all(sha(live(f))==sha(src/f) for f in package)
assert all(sha(root/'before'/f)==sha(root.parent/'harbor-v2.5-r10/frozen'/f) for f in package)
print('Changed files:',[f for f in package if sha(live(f))!=sha(root/'before'/f)])
snapshots=[json.loads((d/package[-2]).read_bytes())['cells'] for d in (root.parent/'harbor-v2.5-r10/frozen',src)]
earlier={c['id']:c['source'] for c in snapshots[0]}
print('New or edited cells in the current notebook:',[i for i,c in enumerate(snapshots[1],1) if earlier.get(c['id'])!=c['source']])
calls=collections.defaultdict(list)
for r in csv.DictReader((repo/'_data/candidate_sales_calls.csv').open(encoding='utf-8-sig')):
    if r['call_date']>='2025-10-01':calls[r['call_id']].append(r)
def policy(cells):
    env={'re':re}
    for i in [6,9,35 if len(cells)==42 else 39]: exec(''.join(cells[i-1]['source']),env)
    return env
a=policy(json.loads((root.parent/'harbor-v2.5-r7/frozen'/package[-2]).read_bytes())['cells'])
b=policy(snapshots[1])
prev8=policy(snapshots[0])
counts=collections.Counter()
changed=collections.Counter()
cohort=0
for c in calls.values():
    c.sort(key=lambda t:int(t['turn_id']))
    h=[t['text'] for t in c[:7] if t['speaker']=='CUSTOMER']
    s=c[7]['text']
    prev=a['screen'](h,s)
    now=b['screen'](h,s)
    assert prev8['screen'](h,s)==now
    if prev!=now:changed[(prev[1],now[1])]+=1
    counts[now[0]]+=1
    matches={m.lastgroup for m in b['commitment'].finditer(b['canonical'](s))}
    replayed=now[0]=='clear' or now[1]=='acknowledgment only' or (now[1]=='consent unverified' and matches=={'send_summary'} and b['normalize_objection'](h[-1]) and not b['claim'].search(b['canonical'](s)))
    assert bool(replayed)==(prev[0]=='clear')
    if replayed:
        cohort+=1
        edited=s+' I will send you a summary.'
        assert a['screen'](h,edited)[0]=='clear' and b['screen'](h,edited)[0]=='review'
assert counts=={'clear':178,'review':67} and cohort==196
assert changed=={('eligible','acknowledgment only'):12,('eligible','consent unverified'):6,('unsupported objection','consent unverified'):1}
print('Confirmed all 245 historical decisions',dict(counts),changed)
print('All 196 old group identities verified. Summary promise went from clear to review on all 196.')
old,new=[json.loads((d/'reproduction.json').read_text()) for d in (root.parent/'harbor-v2.5-r7',root)]
assert len(old)==24 and len(new)==27
byid={c[0]:c[2:] for c in new}
for i,_,t,png in old:
    if i<37:assert byid[i if i<=28 else i+4]==[t,png],i
print('Original pre-screen results and both charts identical.')
assert not (artifact/'outputs').exists()

prior_run=json.loads((root.parent/'harbor-v2.5-r10/reproduction.json').read_text())
assert prior_run[:-1]==new[:-1] and prior_run[-1][2].splitlines()==[l for l in new[-1][2].splitlines() if not l.startswith('Coordinated documents:')]
print('All 245 screening decisions and all original results unchanged from r10. Added coordinated document checks.')

assert all(a!=b for a,b in zip(pages(root/'before'/package[-1]),pages(src/package[-1])))
print('Both memo pages updated.')
