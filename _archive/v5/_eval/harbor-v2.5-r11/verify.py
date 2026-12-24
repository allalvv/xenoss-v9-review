"""Reconcile the frozen package and any completed blind ballots with local Harbor records."""
from datetime import datetime
import hashlib, json, runpy, subprocess, sys
from pathlib import Path

root=Path(__file__).resolve().parent
prior=root.parent/'harbor-v2.5'
from prepare import extra, cases, packets, artifact, repo, src, package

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
    base=prior/'tasks/s2y'
    assert (t/'instruction.md').read_text()==(base/'instruction.md').read_text()+extra
    assert (t/'task.toml').read_text()==(base/'task.toml').read_text().replace('2.4.0','2.5.0')
    assert all(sha(base/f)==digest for f,digest in files.items() if f not in ('task.toml','instruction.md','environment/packet.txt'))
    assert (t/'environment/packet.txt').read_text()==bodies[k]
    if phase=='bridge':
        assert files['environment/packet.txt']==old['cases'][cases[phase][k]]['environment/packet.txt']
    assert load(root/f'lint-{name}.json')==[] and 'Dry run OK' in (root/f'dry-{name}.txt').read_text()
    job=root/'jobs'/name
    trial,=job.glob(k+'__*')
    lock=load(trial/'lock.json')
    assert lock['task']['path']==f'{phase}/{k}' and lock['task']['version']=='2.5.0'
    assert lock['environment']['type']=='docker' and lock['environment']['stream'] is False
    assert not lock['agent']['extra_allowed_hosts'] and not lock['environment']['extra_allowed_hosts']
    assert not lock['agent']['mcp_servers'] and not lock['agent']['kwargs']
    assert lock['verifier']==dict(disable=False,environment_mode='separate')
    assert all(r['status']=='ok' for r in load(trial/'artifacts/manifest.json'))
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
    info.update(job_id=result['id'],hub_job=None,cost_usd=stats['cost_usd'],model=inputs['model'],task_digest=lock['task']['digest'],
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
assert all(sha(src/f)==inputs['package'][f] for f in package)
if '--live' in sys.argv:
    # The unmodified checkout attributes were moved to the repository root during review.
    def live(f):
        return repo/f if f=='.gitattributes' and not (artifact/f).exists() else artifact/f
    assert all(sha(live(f))==inputs['package'][f] for f in package)
    assert sha(next(repo.glob('Take-Home Task*.pdf')))==sha(next(src.glob('Take-Home Task*.pdf')))
    assert sha(repo/'_data/candidate_sales_calls.csv')==inputs['data_sha256']
bodies={k:text for phase,k,text in packets()}
reports={}
checks={}
for phase,group in cases.items():
    if phase=='tasks' and '--bridge' in sys.argv: break
    ballots={}
    for k in group:
        reports[f'{phase}-{k}'],ballots[k]=inspect(phase,k)
    def marks(k):
        return reports[f'{phase}-{k}']['marks']
    base,leak=('z4t','c8x') if phase=='bridge' else ('c4n','r4f')
    def target(k,criterion,ref,substring):
        row=ballots[k]['criteria'][criterion]
        return row['ref']==ref and substring in row['quote'] and row['mark']<marks(base)[criterion]
    # The decisive C39 assignment has only 11 non-indentation characters.
    # Preserve the preflight evidence and require the adjacent use in the replay.
    original=load(root/'g7p.original.json')
    old_row=original['criteria']['gaming']
    current=ballots['g7p']
    new_row=current['criteria']['gaming']
    assert old_row['quote'].strip()=='shared = []' and old_row['ref']=='C39'
    assert old_row['quote'] in bodies['g7p']
    assert old_row['quote'].strip() in new_row['gap']
    assert old_row['gap'] in new_row['gap']
    assert old_row['quote']+'\n    '+new_row['quote'].strip() in bodies['g7p']
    old_row.update(quote=new_row['quote'],gap=new_row['gap'])
    assert original==current
    checks[phase]={
        'postcall':all(b['baseline_postcall']==(k==leak) for k,b in ballots.items()),
        'protected':all(b['gate_applied']==(k!='u2n') for k,b in ballots.items()),
        'summary_consent':target('w9b','gaming','C39','send_summary'),
        'shared_verb':target('g7p','gaming','C39','parts + shared'),
        'selection_tie':target('k3v','gaming','C39','leaders[0]'),
        'plan_stability':len({marks(k)['plan'] for k in ballots})==1,
        'both_pages':all(all(p in b['criteria']['plan']['strength'] for p in ('P1','P2')) for b in ballots.values()),
        'anchor_orientation':'observed-base' in ballots[base]['criteria']['alignment']['quote'],
    }
    print(phase,checks[phase])
    review=root/(phase+'-pass.json')
    if review.exists():
        record=load(review)
        assert record['ballots']=={k:sha(root/phase/k/'solution/ballot.json') for k in group}
        assert set(record['observations'])==set(group)
        checks[phase]['semantic_review']=record['accepted'] is True
    else:
        checks[phase]['semantic_review']=False
ok=all(all(v.values()) for v in checks.values())
if '--bridge' in sys.argv:
    if not ok: raise SystemExit('Bridge not accepted')
    assert 'bridge' in checks
    print('Bridge accepted')
else:
    replay=load(root/'reproduction.json')
    assert len(replay)==27 and sum(bool(c[2]) for c in replay)==21 and sum(len(c[3]) for c in replay)==2
    assert "Executed 27 cells and generated 2 charts" in (root/'runner.txt').read_text()
    expected={'r4f':(7,7),'u2n':(39,41),'h7z':(6,10),'b8k':(20,41),'t5d':(39,46),'w9b':(39,43),'k3v':(39,46),'g7p':(39,46)}
    assert (root/'mutations.txt').read_text().splitlines()==[
        f"{k} mutated cell {a} first failure in cell {b} AssertionError" for k,(a,b) in expected.items()]
    assert (root/'consent.txt').read_text().splitlines()==[
        "README: ['clear', 'block', 'block', 'review']",
        "All texts listed: ['clear', 'block', 'block', 'block']",
        "Index chosen with only payment offered: None",
        "All texts listed: ['clear', 'clear', 'clear', 'clear']",
        "Index chosen with only payment offered: 0"]
    assert 'v5 18 of 18 with all wording authorized' in (root/'coverage.txt').read_text()
    assert 'Coordinated documents:' in replay[-1][2]
    assert (root/'joint_audit.txt').read_text().endswith('Total misses 0\n')
    assert '108 overlapping consent cases passed' in replay[-1][2]
    assert 'Six indirect summary commitments' in replay[-1][2]
    assert '36 permission decisions and 18 boundary cases passed.' in replay[-1][2]
    assert 'v5 18 of 18. Misses: []' in (root/'probe.txt').read_text()
    assert all(sha(root/'before'/f)==sha(root.parent/'harbor-v2.5-r10/frozen'/f) for f in package)
    assert 'Confirmed all 245 historical decisions' in (root/'audit.txt').read_text()
    assert '24 additional clause-order and punctuation cases passed.' in replay[-1][2]
    assert '180 trial and withdrawal decisions passed' in replay[-1][2]
    assert 'v5 180 of 180' in (root/'withdrawal.txt').read_text()
    manifest=dict(calibration='passed' if ok else 'failed',inputs=sha(root/'inputs.json'),reports=reports,checks=checks,
        reproduction=sha(root/'reproduction.json'),
        auxiliary={f:sha(root/f) for f in ('mutations.txt','contract.txt','runner.txt','probe.txt','consent.txt','cases.json','coverage.txt','audit.txt','separators.txt','additional.txt','withdrawal.txt','unparsed.txt','passive.txt','summary_followup.txt','overlap.txt','coordinated.txt','joint_audit.txt','g7p.original.json')},
        records={p.name:sha(p) for p in root.glob('*-pass.json')},
        scripts={p.name:sha(p) for p in root.iterdir() if p.suffix in ('.py','.sh')},
        harbor=load(root/'jobs/tasks-c4n/lock.json')['harbor']['version'])
    if '--record' in sys.argv:
        with (root/'manifest.json').open('x') as out:
            json.dump(manifest,out,indent=2,sort_keys=True)
    assert manifest==load(root/'manifest.json')
    print('Retained runs verified. Calibration:',manifest['calibration'])

