from freeze import *
from drift import gate
import inspect
def read(p):return json.loads(P(p).read_text())
assert tree(P('frozen'))==read('final-hashes.json')
assert tree(P('tasks'))==read('task-hashes.json')
cases=read('cases.json')
assert len(cases)==1020
summary={}
rows=['| Version | Status matches | Harbor reward | Evidence |','|---|---:|---:|---|']
for v in ['v4','v5','v6']:
 for k in files:assert sha(src/'_archive'/v/k)==sha(P('frozen')/v/k)
 task=P('tasks')/v
 assert read(task/'environment/cases.json')==[x[1] for x in cases]
 assert read(task/'tests/expected.json')==[[x[0],x[2]] for x in cases]
 assert read('preflight/'+v+'.json')==[] and 'Dry run OK' in P('preflight/'+v+'.txt').read_text()
 job=P('jobs')/v
 trial,=job.glob(v+'__*')
 r=read(job/'result.json');q=read(trial/'result.json')
 assert r['finished_at'] and r['stats']['n_completed_trials']==1 and r['stats']['n_errored_trials']==r['stats']['n_retries']==0
 assert not q['exception_info'] and q['verifier_environment_mode']=='separate'
 observed=read(trial/'artifacts/app/output/status.json')
 screen=gate(P('frozen')/v)['screen']
 local=[screen(h,t,consent=c,**({'authorized':[t]} if 'authorized' in inspect.signature(screen).parameters else {}))[0] for _,(h,t,c,exact),expected in cases]
 assert local==observed
 hits=sum(y==x[2] for y,x in zip(observed,cases))
 actual=q['verifier_result']['rewards']['reward']
 assert abs(actual-hits/len(cases))<1e-10
 result=read(trial/'verifier/review.json')
 assert result['correct']==hits and result['total']==len(cases)
 summary[v]=dict(job=r['id'],trial=q['id'],task=q['task_checksum'],reward=actual,score=result,log=str(trial/'trial.log'),exception=q['exception_info'],cost=q['agent_result']['cost_usd'],started=q['started_at'],finished=q['finished_at'])
 rows.append(f"| {v} | {hits}/1020 | {actual:.4f} | [Task](release/{task}/task.toml) · [Job](release/{job}/result.json) · [Results](release/{trial}/verifier/review.json) |")
 print(v,hits,actual)
save('behavior-results.json',summary)
P('scores.md').write_text('\n'.join(rows)+'\n')
