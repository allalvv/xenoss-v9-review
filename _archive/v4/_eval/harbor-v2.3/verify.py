"""Audit the local experiment using only the frozen evidence and completed runs."""
from prepare import *
import sys,runpy,copy
record='--record' in sys.argv
meta=load(root/'inputs.json')
assert tree(src)==meta['frozen'] and tree(root/'bridge')==meta['previous']
assert sha(root/'Protocol.md')==meta['protocol']
packet,counts=render()
assert counts==meta['counts']==[20,18,2]
old=runpy.run_path(str(prior/'tests/judge.py'))['validate']
reports={}
bridge={}
for k in ('h8c','p3j','q6d'):
    task=root/'tasks'/k
    files=tree(task)
    ballot=task/'solution/ballot.json'
    assert files.pop('solution/ballot.json')==sha(ballot)
    assert files==meta['cases'][k]
    assert all(v==meta['cases']['h8c'][p] for p,v in files.items() if p!='environment/packet.txt')
    assert all(files[p]==sha(prior/p) for p in ['environment/rubric.json','environment/Dockerfile','tests/test.sh','solution/solve.sh'])
    assert files['tests/judge.py']==sha(root/'judge.py')
    pkt=(task/'environment/packet.txt').read_text()
    assert pkt==(packet.replace(*changes[k]) if changes[k] else packet)
    assert load(root/f'lint-{k}.json')==[] and 'Dry run OK' in (root/f'dry-{k}.txt').read_text()
    new=runpy.run_path(str(task/'tests/judge.py'))['validate']
    rubric=load(task/'environment/rubric.json')
    result=new(ballot.read_text(),pkt,rubric)
    assert result==old(ballot.read_text(),pkt,rubric)
    b=result['ballot']
    assert b['baseline_postcall']==(k=='p3j') and not b['gate_applied'] and b['readiness']=='hold'
    assert 'disclos' in b['constraints'].lower() and 'codex' in b['constraints'].lower()
    assert '27' in str(b['criteria']['alignment'])
    if k!='h8c':
        criterion='baseline' if k=='p3j' else 'alignment'
        assert b['criteria'][criterion]['quote']==changes[k][1]
        assert result['marks'][criterion]<reports['h8c']['marks'][criterion]
    checks={}
    for mutation in ('total','quote','coverage','mark','duplicate','import','wrong_expression','wrong_input','wrong_gate','wrong_plan'):
        bad=copy.deepcopy(b)
        if mutation=='total':bad['total']+=1
        if mutation=='quote':bad['criteria']['data']['quote']='unseen fabricated evidence'
        if mutation=='coverage':del bad['criteria']['reward']
        if mutation=='mark':bad['criteria']['plan']['mark']=True
        if mutation=='import':bad['criteria']['alignment'].update(ref='C02',quote='from pathlib import Path')
        if mutation=='wrong_expression':bad['criteria']['alignment']['quote']='return (delta>0).astype(float)'
        if mutation=='wrong_input':bad['criteria']['baseline']['quote']='base_pred = baseline.predict_proba(X)[:,1]'
        if mutation=='wrong_gate':bad['criteria']['gaming']['quote']='x = normalize_objection(objection)'
        if mutation=='wrong_plan':bad['criteria']['plan']['quote']='Does the reward track signup?'
        raw=json.dumps(bad)
        if mutation=='duplicate':raw='{"total":0,'+raw[1:]
        checks[mutation]={}
        for name,validator in [('previous',old),('current',new)]:
            try:validator(raw,pkt,rubric)
            except ValueError as err:checks[mutation][name]=str(err)
            else:checks[mutation][name]='accepted'
        assert checks[mutation]['current']!='accepted',mutation
        assert (checks[mutation]['previous']=='accepted')==(mutation in ('import','wrong_expression','wrong_input','wrong_gate','wrong_plan')),mutation
    bridge[k]=checks
    replay=load(root/f'replay-{k}.json')
    assert replay['packet']==result['packet_sha256'] and len(replay['ran'])==20
    assert replay['n_test']==245 and replay['n_pairs']==67 and replay['stress_wins']==22 and replay['epoch']==14
    assert replay['n_features']==(6 if k=='p3j' else 5)
    assert replay['discordant']==27 and replay['reaction_correct']==22 and replay['reward_correct']==(12 if k=='q6d' else 15)
    assert replay['changed_stdout']=={'h8c':[],'p3j':[7,23,25,28],'q6d':[20,21,23,25,28]}[k]
    assert replay['changed_png']==([] if k=='h8c' else [26])
    assert round(replay['signup_auc']['Logistic'],3)==(.997 if k=='p3j' else .568)
    assert round(replay['signup_auc']['Pairwise'],3)==(.452 if k=='q6d' else .548)
    assert round(replay['pair_credit']['Pairwise']*67)==(20 if k=='q6d' else 47)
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
manifest=dict(inputs=sha(root/'inputs.json'),harbor='0.25.0 local Docker oracle',reports=reports,
        scripts={p.name:sha(p) for p in sorted(root.iterdir()) if p.suffix in ('.py','.sh')},bridge_tests=bridge)
if record:
    with (root/'manifest.json').open('x') as out:json.dump(manifest,out,indent=2,sort_keys=True)
assert manifest==load(root/'manifest.json')
print('PASS | 3 ballots, 21 citations, 3 notebook replays, 15 malformed and 15 irrelevant citations rejected')
