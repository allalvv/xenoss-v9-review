"""Offline verifier checks. No model calls, reused scores, or writes to ballots."""
import copy, runpy
from prepare import *
from judge import validate

def exercise(task, current):
    packet=(task/'environment/packet.txt').read_text()
    ballot=(task/'solution/ballot.json').read_text()
    rubric=load(task/'environment/rubric.json')
    old=runpy.run_path(str(prior/'tests/judge.py'))['validate']
    validators={'2.4':validate}
    if not current: validators['2.3']=old
    canonical=validate(ballot,packet,rubric)
    base=load(task/'solution/ballot.json')
    alt='Week one Two reviewers rank replies to identical histories in random order, blind to outcomes.' if current else 'Week 1 Two reviewers rank replies to identical histories, blind to outcomes.'
    if base['criteria']['plan']['quote']==alt:
        alt='Two reviewers rank replies to identical histories in random order' if current else 'Two reviewers rank replies to identical histories'
    checks={}
    for mutation in ('original','alternative','coverage','duplicate','type','range','total','fabricated','wrong_location','off_topic','inputs','expression','gate','plan'):
        b=copy.deepcopy(base)
        rows=b['criteria']
        if mutation=='alternative':rows['plan']['quote']=alt
        if mutation=='coverage':del rows['reward']
        if mutation=='type':rows['baseline']['mark']=True
        if mutation=='range':
            b['total']+=5-rows['baseline']['mark']
            rows['baseline']['mark']=5
        if mutation=='total':b['total']+=1
        if mutation=='fabricated':rows['data']['quote']='This text is not in the supplied evidence.'
        if mutation=='wrong_location':rows['baseline']['ref']='C03'
        if mutation=='off_topic':rows['alignment'].update(ref='C02',quote='from pathlib import Path')
        if mutation=='inputs':rows['baseline']['quote']='base_pred = baseline.predict_proba(X)[:,1]'
        if mutation=='expression':rows['signals']['quote']='text = clean(reply)' if current else rows['signals']['quote']
        if mutation=='expression' and not current:rows['alignment']['quote']='return (delta>0).astype(float)'
        if mutation=='gate':rows['gaming']['quote']='return decisions' if current else 'x = normalize_objection(objection)'
        if mutation=='plan':rows['plan']['quote']='Does the reward track signup?'
        if mutation in ('off_topic','inputs','expression','gate','plan','alternative'):
            sec=dict(re.findall(r'^@@ (\w+)\n(.*?)(?=^@@ |\Z)',packet,re.M|re.S))
            assert all(row['quote'] in sec[row['ref']] for row in rows.values()),mutation
        raw=ballot if mutation=='original' else json.dumps(b)
        if mutation=='duplicate':raw='{"total":0,'+raw[1:]
        checks[mutation]={}
        for name,validator in validators.items():
            try:result=validator(raw,packet,rubric)
            except ValueError as exc:
                assert mutation not in ('original','alternative'),(task,mutation,str(exc))
                checks[mutation][name]='rejected: '+str(exc)
            else:
                assert mutation in ('original','alternative') and result['marks']==canonical['marks'],mutation
                checks[mutation][name]='accepted'
    return checks
if __name__=='__main__':
    for t in sorted(prior.parent.iterdir()):
        print(t.name,exercise(t,False))
