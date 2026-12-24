"""Reconcile frozen reviewer evidence, individual Harbor runs and model replays."""
import json, runpy, sys, re
from datetime import datetime
from prepare import changes, root, src, tree, sha, render
def load(p):
    return json.loads(p.read_text())
meta = load(root/'inputs.json')
assert tree(src)==meta['frozen'] and sha(root/'Protocol.md')==meta['protocol']
# prepare.py is the original generator, archived two levels deeper after the run.
repo=root.parents[3]
prior=repo/'_archive/v4/_eval/harbor-v2.2/tasks/t4h'
assert tree(prior)==meta['previous'] and sha(prior.parents[1]/'Review.md')==meta['previous_review']
assert sha(root/'prepare.py')==meta['generator']
assert sha(repo/'_data/candidate_sales_calls.csv')==meta['data_sha256']
for name,digest in meta['frozen'].items():
    assert sha((repo if name.startswith('Take') else root.parents[1])/name)==digest, name
packet,counts=render()
assert counts==[19,17]
reports={}
for key in ('p3z','j6d','q8m'):
    task=root/'tasks'/key
    ballot=task/'solution/ballot.json'
    files=tree(task)
    assert files.pop('solution/ballot.json')==sha(ballot)
    assert files==meta['cases'][key]
    assert all(files[p]==meta['cases']['p3z'][p] for p in files if p!='environment/packet.txt')
    assert all(files[p]==meta['previous'][p] for p in ('tests/judge.py','tests/test.sh','environment/rubric.json'))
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
    assert raw['config']['job_id']==summary['id'] and not summary['stats']['n_retries']
    assert sha(trial/'artifacts/app/output/ballot.json')==sha(ballot)
    validate=runpy.run_path(str(task/'tests/judge.py'))['validate']
    rubric=load(task/'environment/rubric.json')
    b=load(ballot)
    marks={k:r['mark'] for k,r in b['criteria'].items()}
    assert sum(marks.values())==b['total']
    sections=dict(re.findall(r'^@@ (\w+)\n(.*?)(?=^@@ |\Z)',text,re.M|re.S))
    misses=[]
    for c,r in b['criteria'].items():
        section=sections[r['ref']]
        if r['quote'] not in section:
            misses.append(c)
            assert r['ref']=='P1' and r['quote'] in section.replace('\n',' ')
    assert misses==([] if key=='q8m' else ['plan'])
    verifier=trial/'verifier'
    try:
        v=validate(ballot.read_text(),text,rubric)
    except ValueError as exc:
        assert misses and str(exc)==(verifier/'error.txt').read_text()=='plan quote'
        assert not (verifier/'review.json').exists()
        reward=0
    else:
        assert not misses and v==load(verifier/'review.json')
        reward=1
    assert raw['verifier_result']['rewards']=={'reward':reward}
    assert int((verifier/'reward.txt').read_text())==reward
    assert b['baseline_postcall']==(key=='j6d') and not b['gate_applied']
    assert b['readiness']=='hold' and b['discussion']=='discuss'
    assert all(x in b['constraints'] for x in ('C33','P2','MiniLM','Codex','NIS'))
    if key!='p3z':
        c='baseline' if key=='j6d' else 'alignment'
        assert changes[key][1] in b['criteria'][c]['quote']
        assert marks[c]<reports['p3z']['raw_marks'][c]
    assert marks['signals']==3 and marks['plan']==4
    replay=load(root/f'replay-{key}.json')
    assert len(replay['ran'])==19 and replay['n_test']==245 and replay['n_pairs']==67
    assert replay['stress_wins']==22 and replay['epoch']==14 and set(replay['plot_bytes'])=={'18','26'}
    assert set(map(int,replay['differences']))=={'p3z':set(),'j6d':{7,23,25},'q8m':{20,21,23,25}}[key]
    assert replay['n_features']==(6 if key=='j6d' else 5)
    assert round(replay['signup_auc']['Logistic'],3)==(.997 if key=='j6d' else .568)
    assert round(replay['signup_auc']['Reaction'],3)==(.927 if key=='j6d' else .574)
    assert round(replay['signup_auc']['Pairwise'],3)==(.452 if key=='q8m' else .548)
    assert round(replay['pair_credit']['Pairwise']*67)==(20 if key=='q8m' else 47)
    reports[key]={k:raw[k] for k in ('id','trial_name','task_checksum','agent_info','verifier_result','exception_info','started_at','finished_at')}
    reports[key].update(job_id=summary['id'],hub_job=None,cost_usd=summary['stats']['cost_usd'],model=meta['model'],
        seconds=(datetime.fromisoformat(summary['finished_at'])-datetime.fromisoformat(summary['started_at'])).total_seconds(),
        task_files=tree(task),job_files=tree(job),raw_marks=marks,failed_quotes=misses,
        evidence={p.name:sha(p) for p in root.glob('*-'+key+'.*')})
    print(key,trial.name,'Harbor',reward,'quote failures',misses)

# Probe verifier rejection on the sole valid ballot. No edits to reviewer evidence.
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
manifest=dict(inputs=sha(root/'inputs.json'),harbor='0.25.0 local Docker',reports=reports,
              calibration='failed',assignment_score=None,malformed_rejections=5,
              scripts={p.name:sha(p) for p in root.iterdir() if p.suffix in ('.py','.sh')})
if '--record' in sys.argv:
    with (root/'manifest.json').open('x') as out:json.dump(manifest,out,indent=2,sort_keys=True)
assert manifest==load(root/'manifest.json')
print('Archive verified. Three model replays. Calibration failed. No V5 grade.')
