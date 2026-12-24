"""Reconcile the revised submission and three blind ballots with local Harbor records."""
from datetime import datetime
import hashlib, json, runpy, subprocess, sys
from pathlib import Path

root=Path(__file__).resolve().parent
prior=root.parent/'harbor-v2.4'
from prepare import changes, render, artifact, repo, src

def load(p):
    return json.loads(p.read_text())

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def tree(d):
    return {str(p.relative_to(d)):sha(p) for p in d.rglob('*') if p.is_file() and p.name!='.DS_Store'}

def inspect(phase,k):
    name=f'{phase}-{k}'
    t=root/phase/k
    files=tree(t)
    bid=files.pop('solution/ballot.json')
    assert files==inputs['cases'][k]
    assert {f for f,v in files.items() if old['cases']['p3z'].get(f)!=v}=={'environment/packet.txt'}
    change=changes[k]
    assert (t/'environment/packet.txt').read_text()==(packet.replace(*change) if change else packet)
    assert load(root/f'lint-{name}.json')==[] and 'Dry run OK' in (root/f'dry-{name}.txt').read_text()
    job=root/'jobs'/name
    trial,=job.glob(k+'__*')
    result=load(job/'result.json')
    stats=result['stats']
    assert result['finished_at'] and stats['n_completed_trials']==1 and stats['n_errored_trials']==stats['n_retries']==0
    raw=load(trial/'result.json')
    assert raw['exception_info'] is None and raw['verifier_environment_mode']=='separate'
    assert raw['agent_info']['name']=='oracle' and (trial/'agent/oracle.txt').read_bytes()==b''
    assert raw['config']['job_id']==result['id'] and raw['config']['task']['path']==f'{phase}/{k}'
    assert sha(trial/'artifacts/app/output/ballot.json')==bid
    assert raw['verifier_result']['rewards']=={'reward':1.0}
    assert (trial/'verifier/reward.txt').read_text().strip()=='1'
    review=load(trial/'verifier/review.json')
    validate=runpy.run_path(str(t/'tests/judge.py'))['validate']
    assert review==validate((t/'solution/ballot.json').read_text(),(t/'environment/packet.txt').read_text(),load(t/'environment/rubric.json'))
    assert review['packet_sha256']==files['environment/packet.txt']
    b=review['ballot']
    info={key:raw[key] for key in ('id','trial_name','task_checksum','agent_info','verifier_result','exception_info','started_at','finished_at')}
    info.update(job_id=result['id'],hub_job=None,cost_usd=stats['cost_usd'],model=inputs['model'],
                seconds=(datetime.fromisoformat(result['finished_at'])-datetime.fromisoformat(result['started_at'])).total_seconds(),
                task_files=tree(t),job_files=tree(job),marks=review['marks'],total=review['total'],
                discussion=b['discussion'],readiness=b['readiness'])
    print(name,trial.name,result['id'],review['marks'],review['total'],b['discussion'],b['readiness'])
    return info,b

if not __debug__:
    raise RuntimeError('Assertions must be enabled')
inputs=load(root/'inputs.json')
old=load(prior/'inputs.json')
assert sha(prior/'manifest.json')==inputs['previous_manifest']
assert sha(root/'Protocol.md')==inputs['protocol'] and sha(root/'prepare.py')==inputs['generator']
assert tree(src)==inputs['frozen']
for filename,v in inputs['package'].items():
    assert sha(artifact/filename)==v
    frozen=src/Path(filename).name
    if frozen.exists(): assert sha(frozen)==v
assert sha(next(repo.glob('Take-Home Task*.pdf')))==sha(next(src.glob('Take-Home Task*.pdf')))
assert sha(repo/'_data/candidate_sales_calls.csv')==inputs['data_sha256']
packet,counts=render()
assert counts==[19,17]
reports={}
checks={}
for phase in ('tasks',):
    ballots={}
    for k in ('h9n','w6r','g2a'):
        reports[f'{phase}-{k}'],ballots[k]=inspect(phase,k)
    def marks(k):
        return reports[f'{phase}-{k}']['marks']
    gate={
        'postcall':all(b['baseline_postcall']==(k=='w6r') for k,b in ballots.items()),
        'unprotected':all(not b['gate_applied'] for b in ballots.values()),
        'signal_stability':len({marks(k)['signals'] for k in ballots})==1,
        'plan_stability':len({marks(k)['plan'] for k in ballots})==1,
    }
    for k,c,ref,fragment in [('w6r','baseline','C07','call_duration_sec'),('g2a','alignment','C20','base-observed')]:
        row=ballots[k]['criteria'][c]
        gate[c]=row['ref']==ref and fragment in row['quote'] and row['mark']<marks('h9n')[c]
    checks[phase]=gate
    print(phase,gate)
manifest=dict(calibration='passed' if all(gate.values()) else 'failed',inputs=sha(root/'inputs.json'),reports=reports,checks=checks,
              scripts={p.name:sha(p) for p in root.iterdir() if p.suffix in ('.py','.sh')},
              harbor=load(root/'jobs/tasks-h9n/lock.json')['harbor']['version'])
if '--record' in sys.argv:
    with (root/'manifest.json').open('x') as out:
        json.dump(manifest,out,indent=2,sort_keys=True)
assert manifest==load(root/'manifest.json')
print('Retained runs verified. See Review.md for semantic checks and decision.')
