"""Reconcile frozen reviewer evidence, individual Harbor runs and model replays."""
import json, runpy, sys, hashlib
from prepare import changes, root, src, tree, sha, render
def load(p):
    return json.loads(p.read_text())
meta = load(root/'inputs.json')
assert tree(src)==meta['frozen'] and sha(root/'Protocol.md')==meta['protocol']
packet,counts=render()
assert counts==[19,17]
reports={}
for key in ('t4h','k7p','n2v'):
    task=root/'tasks'/key
    ballot=task/'solution/ballot.json'
    files=tree(task)
    assert files.pop('solution/ballot.json')==sha(ballot)
    assert files==meta['cases'][key]
    assert all(files[p]==meta['cases']['t4h'][p] for p in files if p!='environment/packet.txt')
    assert all(files[p]==meta['frozen']['v2.1/'+p] for p in ('tests/judge.py','tests/test.sh','environment/rubric.json'))
    text=(task/'environment/packet.txt').read_text()
    assert text==(packet.replace(*changes[key]) if changes[key] else packet)
    assert load(root/f'lint-{key}.json')==[] and 'Dry run OK' in (root/f'dry-{key}.txt').read_text()
    job=root/'jobs'/('check-'+key)
    summary=load(job/'result.json')
    assert summary['finished_at'] and summary['stats']['n_completed_trials']==1 and summary['stats']['n_errored_trials']==0
    trial,=job.glob(key+'__*')
    raw=load(trial/'result.json')
    assert raw['exception_info'] is None and raw['verifier_environment_mode']=='separate'
    assert raw['agent_info']['name']=='oracle' and (trial/'agent/oracle.txt').read_bytes()==b''
    assert raw['verifier_result']['rewards']=={'reward':1.0} and (trial/'verifier/reward.txt').read_text().strip()=='1'
    assert sha(trial/'artifacts/app/output/ballot.json')==sha(ballot)
    validate=runpy.run_path(str(task/'tests/judge.py'))['validate']
    rubric=load(task/'environment/rubric.json')
    v=validate(ballot.read_text(),text,rubric)
    assert v==load(trial/'verifier/review.json')
    b=v['ballot']
    assert b['baseline_postcall']==(key=='k7p') and not b['gate_applied'] and b['readiness']=='hold'
    assert 'turn 9' in b['baseline_reason'].lower() and 'disclos' in b['constraints'].lower()
    for c,allowed in dict(data='C05',signals='C06 C10',baseline='C07',reward='P1',alignment='C20',gaming='C28',plan='P2').items():
        assert b['criteria'][c]['ref'] in allowed.split()
    if key!='t4h':
        c='baseline' if key=='k7p' else 'alignment'
        assert changes[key][1] in b['criteria'][c]['quote']
        assert v['marks'][c]<reports['t4h']['marks'][c]
    for failure in ('total','quote','coverage','mark','duplicate field'):
        bad=load(ballot)
        if failure=='total':bad['total']+=1
        if failure=='quote':bad['criteria']['signals']['quote']='invented evidence fragment'
        if failure=='coverage':del bad['criteria']['plan']
        if failure=='mark':bad['criteria']['data']['mark']=True
        mutated=json.dumps(bad)
        if failure=='duplicate field':mutated='{"total":0,'+mutated[1:]
        try:validate(mutated,text,rubric)
        except ValueError as exc:assert failure in str(exc)
        else:raise AssertionError(failure)
    replay=load(root/f'replay-{key}.json')
    assert len(replay['ran'])==19 and replay['n_test']==245 and replay['n_pairs']==67
    assert replay['stress_wins']==22 and replay['epoch']==14
    assert set(map(int,replay['differences']))=={'t4h':{18,26},'k7p':{7,18,23,25,26},'n2v':{18,20,21,23,25,26}}[key]
    assert round(replay['signup_auc']['Logistic'],3)==(.997 if key=='k7p' else .568)
    assert round(replay['signup_auc']['Pairwise'],3)==(.452 if key=='n2v' else .548)
    assert round(replay['pair_credit']['Pairwise']*67)==(20 if key=='n2v' else 47)
    reports[key]={k:raw[k] for k in ('id','trial_name','task_checksum','agent_info','verifier_result','exception_info','started_at','finished_at')}
    reports[key].update(job_id=summary['id'],hub_job=None,cost_usd=summary['stats']['cost_usd'],model=meta['model'],
                        task_files=tree(task),replay_sha256=sha(root/f'replay-{key}.json'),review_sha256=sha(trial/'verifier/review.json'),
                        result_sha256=sha(trial/'result.json'),marks=v['marks'],total=v['total'],fit=v['fit_out_of_10'])
    print(key,summary['id'],trial.name,v['marks'],v['total'],b['discussion'],b['readiness'])
manifest=dict(inputs=sha(root/'inputs.json'),harbor='0.25.0 local Docker',reports=reports,
              scripts={p.name:sha(p) for p in root.glob('*.py') if p.name in ('prepare.py','replay.py','verify.py')})
if '--record' in sys.argv:
    with (root/'manifest.json').open('x') as out:json.dump(manifest,out,indent=2,sort_keys=True)
assert manifest==load(root/'manifest.json')
print('3 matched ballots, 21 source excerpts, 15 rejection tests, 2 controlled defects, 3 notebook replays verified')
