from freeze import *
def read(p):return json.loads(P(p).read_text())
v=src/'_archive/v7'
n=read(v/files[0])
earlier=read(P('../release/frozen/v7')/files[0])
before=read(P('frozen/v7')/files[0])
def code(n):return [''.join(c['source']) for c in n['cells']]
assert code(n)==code(before)
changes=[i for i,(a,b) in enumerate(zip(code(n),code(earlier))) if a!=b]
assert changes==[43,51]
def logs(n):
 return [''.join(''.join(o.get('text','')) for o in c.get('outputs',[])) for c in n['cells']]
current=logs(n)
diff=[i for i,(a,b) in enumerate(zip(current,logs(earlier))) if a!=b]
assert diff==[51],diff
assert 'Account actions, both orders, permission and evidence checks 54' in current[51]
assert sum(c.get('execution_count') is not None for c in n['cells'])==33
assert sum('image/png' in o.get('data',{}) for c in n['cells'] for o in c.get('outputs',[]))==2
assert all(sha(v/k)==sha(P('../release/frozen/v7')/k) for k in files[1:])
assert tree(P('frozen'))==read('screen-source-hashes.json')
for k in files:
 f=P('submission-copy/v7')/k
 f.parent.mkdir(parents=True,exist_ok=True)
 if not f.exists():shutil.copyfile(v/k,f)
 assert sha(f)==sha(v/k)
cases=read('behavior/cases.json')
assert cases[:1020]==read('../behavior/cases.json')
rows=read('behavior/manifest.json')
for k,row in rows.items():
 t=P('behavior')/row['review']
 a=read(t.parent.parent/'artifacts/app/output/status.json')
 orig=read(next(P('../behavior/jobs/'+k).glob(k+'__*/artifacts/app/output/status.json')))
 assert orig==a[:1020]
 row['original']=sum(y==r[2] for y,r in zip(a,cases[:1020]))
 row['extra']=row['correct']-row['original']
 print(k,row['original'],row['extra'],row['correct'])
assert rows['v7']['correct']==1136
save('final.json',dict(versions=rows,files=tree(P('submission-copy/v7')),source_changes=changes,printed_changes=diff,all_code_matches_behavior_snapshot=True))
