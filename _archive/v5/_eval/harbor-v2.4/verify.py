"""Reconcile both phases with frozen V5 and the original reviewer ballots."""
from datetime import datetime
import hashlib, json, runpy, subprocess, sys
from pathlib import Path

root=Path(__file__).resolve().parent
prior=root.parent/'harbor-v2.3'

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
    assert (bid==inputs['ballot_hashes'][k])==(phase=='bridge')
    assert inputs['ballot_hashes'][k]==sha(prior/'tasks'/k/'solution/ballot.json')
    assert {f for f,v in files.items() if old['cases'][k].get(f)!=v}=={'tests/judge.py','task.toml'}
    assert files['tests/judge.py']==inputs['cases']['p3z']['tests/judge.py']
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
assert sha(prior/'inputs.json')==inputs['prior_inputs'] and sha(prior/'manifest.json')==inputs['prior_manifest']
assert sha(root/'Protocol.md')==inputs['protocol'] and inputs['frozen']==old['frozen']
assert tree(prior/'frozen')==inputs['frozen']
for filename,v in inputs['frozen'].items():
    assert sha((root.parents[3] if filename.startswith('Take') else root.parents[1])/filename)==v
subprocess.run([sys.executable,'-B',str(root/'test_quotes.py')],check=True)
reports={}
checks={}
for phase in ('bridge','tasks'):
    ballots={}
    for k in ('p3z','j6d','q8m'):
        reports[f'{phase}-{k}'],ballots[k]=inspect(phase,k)
    def marks(k):
        return reports[f'{phase}-{k}']['marks']
    gate={
        'postcall':all(b['baseline_postcall']==(k=='j6d') for k,b in ballots.items()),
        'unprotected':all(not b['gate_applied'] for b in ballots.values()),
        'signal_stability':len({marks(k)['signals'] for k in ballots})==1,
        'plan_stability':len({marks(k)['plan'] for k in ballots})==1,
    }
    for k,c,ref,fragment in [('j6d','baseline','C07','call_duration_sec'),('q8m','alignment','C20','base-observed')]:
        row=ballots[k]['criteria'][c]
        gate[c]=row['ref']==ref and fragment in row['quote'] and row['mark']<marks('p3z')[c]
    checks[phase]=gate
    print(phase,gate)
manifest=dict(inputs=sha(root/'inputs.json'),reports=reports,checks=checks,
              scripts={p.name:sha(p) for p in root.iterdir() if p.suffix in ('.py','.sh')},
              harbor=load(root/'jobs/bridge-p3z/lock.json')['harbor']['version'])
if '--record' in sys.argv:
    with (root/'manifest.json').open('x') as out:
        json.dump(manifest,out,indent=2,sort_keys=True)
assert manifest==load(root/'manifest.json')
print('Retained runs verified. See Review.md for semantic checks and decision.')
