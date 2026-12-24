"""Reconcile local task, packet, ballot, notebook and oracle files. No reviewer calls."""
from prepare import *
from judge import validate
import sys,datetime
meta=load(root/'inputs.json')
assert tree(src)==meta['frozen'] and sha(prior.parents[1]/'manifest.json')==meta['previous']
assert sha(root/'Protocol.md')==meta['protocol'] and sha(root/'judge.py')==meta['verifier']
packet,counts=render()
assert counts==meta['counts']==[28,22,2]
reports={}
fixtures=load(root/'fixture-results.json')
assert len(fixtures)==192
for name in ['2.4','2.5']:
    group=[f for f in fixtures if f['version']==name]
    print('Verifier',name,'false accepts',sum(f['accepted'] and not f['expected'] for f in group),'false rejects',sum(f['expected'] and not f['accepted'] for f in group))
    if name=='2.5':assert all(f['accepted']==f['expected'] for f in group)
for k in ['m8v','q6j','t3n']:
    task=root/'tasks'/k
    view=root/'views'/k
    files=tree(task)
    ballot=task/'solution/ballot.json'
    assert files.pop('solution/ballot.json')==sha(ballot)==sha(view/'ballot.json')
    assert all(sha(view/Path(f).name)==files[f] for f in ['instruction.md','environment/packet.txt','environment/rubric.json'])
    assert files==meta['cases'][k]
    assert all(v==meta['cases']['m8v'][p] for p,v in files.items() if p!='environment/packet.txt')
    assert all(files[p]==sha(prior/p) for p in ['environment/rubric.json','environment/Dockerfile','tests/test.sh','solution/solve.sh'])
    assert files['tests/judge.py']==sha(root/'judge.py')
    pkt=(task/'environment/packet.txt').read_text()
    assert pkt==(packet.replace(*changes[k]) if changes[k] else packet)
    assert sum(a!=b for a,b in zip(packet.splitlines(),pkt.splitlines(),strict=True))==int(bool(changes[k]))
    assert load(root/f'lint-{k}.json')==[] and 'Dry run OK' in (root/f'dry-{k}.txt').read_text()
    result=validate(ballot.read_text(),pkt,load(task/'environment/rubric.json'))
    b=result['ballot']
    replay=load(root/f'replay-{k}.json')
    assert replay['packet']==result['packet_sha256']
    assert replay['first_error']=={'m8v':[],'q6j':[[10,'AssertionError']],'t3n':[[34,'AssertionError']]}[k]
    assert replay['changed_png']==[] and replay['changed_stdout']=={'m8v':[],'q6j':[10],'t3n':[34]}[k]
    if k=='m8v':assert len(replay['ran'])==28 and 'Totals over 72 pairs: [22, 24, 56, 36, 0]' in replay['aggregates']['40']
    job=root/'jobs'/('check-'+k)
    summary=load(job/'result.json')
    assert summary['finished_at'] and summary['stats']['n_completed_trials']==1 and summary['stats']['n_errored_trials']==0
    trial,=job.glob(k+'__*')
    raw=load(trial/'result.json')
    assert raw['exception_info'] is None and raw['verifier_environment_mode']=='separate'
    assert raw['agent_info']['name']=='oracle' and (trial/'agent/oracle.txt').read_bytes()==b''
    assert raw['verifier_result']['rewards']=={'reward':1.0} and (trial/'verifier/reward.txt').read_text().strip()=='1'
    assert sha(trial/'artifacts/app/output/ballot.json')==sha(ballot)
    assert result==load(trial/'verifier/review.json')
    reports[k]={p:raw[p] for p in ('id','trial_name','task_checksum','agent_info','verifier_result','exception_info','started_at','finished_at')}
    reports[k].update(job_id=summary['id'],hub_job=None,cost_usd=summary['stats']['cost_usd'],model=meta['model'],
            task_files=tree(task),replay_sha256=sha(root/f'replay-{k}.json'),review_sha256=sha(trial/'verifier/review.json'),
            result_sha256=sha(trial/'result.json'),marks=result['marks'],total=result['total'],fit=result['fit_out_of_10'])
    print(k,summary['id'],trial.name,result['marks'],result['total'],b['discussion'],b['readiness'])
    reports[k].update(reviewer='review_'+k,ballot_written_utc=datetime.datetime.fromtimestamp((view/'ballot.json').stat().st_mtime,datetime.timezone.utc).isoformat(),readiness=b['readiness'],decision=b['discussion'],baseline_postcall=b['baseline_postcall'],gate_applied=b['gate_applied'])
for k,key in [('q6j','signals'),('t3n','gaming')]:
    row=load(root/'tasks'/k/'solution/ballot.json')['criteria'][key]
    reports[k].update(correct_line=row['quote']==changes[k][1],target_lower=row['mark']<reports['m8v']['marks'][key])
manifest=dict(inputs=sha(root/'inputs.json'),fixture_sha=sha(root/'fixture-results.json'),harbor='0.25.0 local Docker oracle',reports=reports,reviewer_cost=None,review_settings='Native OpenAI Codex single sample per fresh session. No model override, seed, effort overrides or retries. Serving revision and sampling parameters not exposed.',scripts={p.name:sha(p) for p in sorted(root.iterdir()) if p.suffix in ('.py','.sh')})
if '--record' in sys.argv:
    with (root/'manifest.json').open('x') as out:json.dump(manifest,out,indent=2,sort_keys=True)
assert manifest==load(root/'manifest.json')
print('Recorded evidence checked. Calibration requires separate human-readable evidence review.')
