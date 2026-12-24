"""Audit the archived run without calling a reviewer or launching containers."""
from contract import *
import sys
meta=load(root/'inputs.json')
assert tree(src)==meta['frozen'] and sha(prior.parents[1]/'manifest.json')==meta['previous']
assert sha(root/'Protocol.md')==meta['protocol'] and sha(root/'judge.py')==meta['verifier']
packet,counts=render()
assert counts==meta['counts']==[25,27,2]
reports={}
bridge={k:exercise(prior.parent/k,False) for k in ('h8c','q6d','p3j')}
for k in ('u7m','c4x','r9b'):
    task=root/'tasks'/k
    files=tree(task)
    ballot=task/'solution/ballot.json'
    assert files.pop('solution/ballot.json')==sha(ballot)
    assert files==meta['cases'][k]
    assert all(v==meta['cases']['u7m'][p] for p,v in files.items() if p!='environment/packet.txt')
    assert all(files[p]==sha(prior/p) for p in ['environment/rubric.json','environment/Dockerfile','tests/test.sh','solution/solve.sh'])
    assert files['tests/judge.py']==sha(root/'judge.py')
    pkt=(task/'environment/packet.txt').read_text()
    assert pkt==(packet.replace(*changes[k]) if changes[k] else packet)
    assert sum(a!=b for a,b in zip(packet.splitlines(),pkt.splitlines(),strict=True))==int(bool(changes[k]))
    assert load(root/f'lint-{k}.json')==[] and 'Dry run OK' in (root/f'dry-{k}.txt').read_text()
    result=validate(ballot.read_text(),pkt,load(task/'environment/rubric.json'))
    b=result['ballot']
    bridge[k]=exercise(task,True)
    replay=load(root/f'replay-{k}.json')
    assert replay['packet']==result['packet_sha256']
    assert replay['first_error']=={'u7m':[],'c4x':[[10,'AssertionError']],'r9b':[[39,'AssertionError']]}[k]
    assert replay['changed_png']==[] and replay['changed_stdout']=={'u7m':[],'c4x':[10],'r9b':[32,36,39]}[k]
    if k=='u7m':
        assert len(replay['ran'])==25 and 'Totals over 72 pairs: [22, 24, 56, 36, 0]' in replay['aggregates']['36']
    if k=='r9b':assert 'Totals over 72 pairs: [22, 24, 41, 18, 0]' in replay['aggregates']['36']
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
for k,criterion in [('c4x','signals'),('r9b','gaming')]:
    row=load(root/'tasks'/k/'solution/ballot.json')['criteria'][criterion]
    reports[k]['correct_line']=row['quote']==changes[k][1]
    reports[k]['target_lower']=row['mark']<reports['u7m']['marks'][criterion]
    assert reports[k]['correct_line'] and reports[k]['target_lower']
for k in changes:
    ballot=load(root/'tasks'/k/'solution/ballot.json')
    assert not ballot['baseline_postcall'] and ballot['gate_applied']==(k!='r9b')
    assert 'codex' in ballot['constraints'].lower() and '27' in ballot['criteria']['alignment']['strength']
    assert ballot['readiness']=='hold'
probe=load(root/'consent-probe.json')
assert {k:[item[0] for item in v] for k,v in probe.items()}=={
    'True':['clear']*3,'None':['review','review','clear'],'False':['block','block','clear'],
    'separate_calls':['clear','review','clear'],'separate_denied':['clear','block','clear']}
assert probe['separate_calls'][1][1:]==[False,False]
manifest=dict(consent_probe=sha(root/'consent-probe.json'),inputs=sha(root/'inputs.json'),harbor='0.25.0 local Docker oracle',reports=reports,
        scripts={p.name:sha(p) for p in sorted(root.iterdir()) if p.suffix in ('.py','.sh')},contract_tests=bridge)
if '--record' in sys.argv:
    with (root/'manifest.json').open('x') as out:json.dump(manifest,out,indent=2,sort_keys=True)
assert manifest==load(root/'manifest.json')
print('PASS | 3 fresh ballots, 21 cited sections, 3 notebook executions, 3 Harbor oracle trials. Contract checks verified for current and prior fixtures.')
