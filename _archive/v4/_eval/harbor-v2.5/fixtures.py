from prepare import *
import runpy,copy
from judge import validate
before=runpy.run_path(str(prior/'tests/judge.py'))['validate']
records=[]
for vintage,folder in [('2.4',prior.parent),('2.5',root/'tasks')]:
 for t in sorted(folder.iterdir()):
    packet=(t/'environment/packet.txt').read_text()
    sec=dict(re.findall(r'^@@ (\w+)\n(.*?)(?=^@@ |\Z)',packet,re.M|re.S))
    rub=load(t/'environment/rubric.json')
    base=load(t/'solution/ballot.json') if vintage=='2.4' else load(prior/'solution/ballot.json')
    if vintage=='2.5':
        for k,r in base['criteria'].items():
            for f in ('strength','gap'):r[f]='Synthetic schema test only, never a judgment.'
        for k,v in base.items():
            if type(v)==str and k not in ('readiness','discussion'):base[k]='Synthetic schema test only, never a judgment.'
        for key,ref,prefix in [('gaming','C33','keep = ['),('signals','C06','return re.compile(')]:
            line,=[l.strip() for l in sec[ref].splitlines() if l.strip().startswith(prefix)]
            base['criteria'][key].update(ref=ref,quote=line)
    for m in 'valid alternative missing duplicate type range total fabricated locator offtopic baseline signals gate plan wrong_data wrong_reward'.split():
        b=copy.deepcopy(base); rows=b['criteria']; good=m in ('valid','alternative')
        if m=='alternative':rows['plan']['quote']='Two reviewers rank replies to identical histories'
        if m=='missing':del rows['reward']
        if m=='type':rows['signals']['mark']=True
        if m=='range':b['total']+=5-rows['data']['mark'];rows['data']['mark']=5
        if m=='total':b['total']+=1
        if m=='fabricated':rows['data']['quote']='This invented statement is absent from packet.'
        if m=='locator':rows['baseline']['ref']='C03'
        if m=='offtopic':rows['alignment'].update(ref='C02',quote='from pathlib import Path')
        for mutation,k,q in [('baseline','baseline','base_pred = baseline.predict_proba(X)[:,1]'),('signals','signals','text = clean(reply)'),('gate','gaming','return decisions'),('plan','plan','Does the reward track signup?'),('wrong_data','data','Can five signals predict signup?'),('wrong_reward','reward','What counts as a better reply?')]:
            if mutation==m:rows[k]['quote']=q
        if m not in ('locator','fabricated'):assert all(r['quote'] in sec[r['ref']] for r in rows.values()),(m,t)
        raw=json.dumps(b)
        if m=='duplicate':raw='{"total":0,'+raw[1:]
        for name,check in [('2.4',before),('2.5',validate)]:
            try:result=check(raw,packet,rub);ok=True;reason=''
            except ValueError as e:ok=False;reason=str(e)
            records.append(dict(version=name,packet=vintage,case=t.name,fixture=m,expected=good,accepted=ok,reason=reason))
(root/'fixture-results.json').write_text(json.dumps(records,indent=2))
for v in ('2.4','2.5'):
 for p in ('2.4','2.5'):
    g=[x for x in records if x['version']==v and x['packet']==p]
    print(v,p,len(g),'FA',[x['fixture'] for x in g if x['accepted'] and not x['expected']],'FR',[x['fixture'] for x in g if not x['accepted'] and x['expected']])
assert all(x['expected']==x['accepted'] for x in records if x['version']=='2.5')
