from freeze import *
import inspect
def read(p):return json.loads(P(p).read_text())
saved=P('frozen/v7')/files[0]
nb=read(saved)
def out(i):return ''.join(''.join(o['text']) for o in nb['cells'][i]['outputs'])
rows={}
for line in out(47).strip().splitlines()[1:]:
 label,up,avg,clear,review,block,raised=line.rsplit(None,6)
 assert int(clear)+int(review)+int(block)==167 and int(raised)==0
 rows[label]=[int(up),int(clear),int(raised)]
edits=[k for k in rows if k not in ('Promise summary','Both','Guarantee')]
assert len(edits)==25 and all(rows[k][0]==0 for k in edits)
assert 'Organization permission checks 180' in out(51)
assert '0.5756 0.2732' in out(42) and '0.5827' in out(42)
assert '0.5688' in out(42)
assert "Signup alone {'same': 68, 'both right': 55" in out(53)
assert "Proposed {'win': 18," in out(55)
assert all(sha(src/'_archive/v7'/f)==sha(P('frozen/v7')/f) for f in files)
before=P('../behavior/tasks/v7/environment/policy.py')
after=P('behavior/tasks/v7/environment/policy.py')
cases=read('behavior/cases.json')
results={}
for path in [before,after]:
 ns={}
 exec(path.read_text().split('import inspect,json')[0],ns)
 screen=ns['screen']
 stats={}
 h=['It sounds expensive to be honest.']
 for a in ['I will enroll your business today.', 'I will register your company.', 'I will sign your company up today.']:
  t='I will send a pricing summary. '+a
  stats[a]=[]
  for state in [False,None,True]:
   kw={} if state is None else dict.fromkeys(['enroll','register','signup'],state)
   stats[a].append(screen(h,t,authorized=[t],consent=dict(send_summary=True,**kw))[0])
 for refusal in read('../optouts.json')['v7']:
  assert [screen([refusal,*h],q)[0] for q in ['Which fee matters?', 'Understood. Goodbye.']]==['block','clear']
 results[str(path)]=stats
assert all(x==['block','review','clear'] for x in stats.values())
got=read(next(P('behavior/jobs/v7').glob('v7__*/artifacts/app/output/status.json')))
assert got==[screen(h,t,authorized=[t] if exact else [],consent=cons)[0] for g,(h,t,cons,exact),expected in cases]
assert cases==read('../behavior/cases.json')
save('checks.json',dict(notebook=sha(saved),edits=rows,ordered_statuses_verified=len(got),organization=results))
print('Verified',len(edits)*167,'inert edits,',len(got),'screen decisions and 3 disputed actions')
