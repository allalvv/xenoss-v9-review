"""Contract reward only. Blind correctness and evidence relevance are checked separately."""
import hashlib
import json
import re
from pathlib import Path

def check(ok, reason):
    if not ok:
        raise ValueError(reason)

def unique(pairs):
    check(len(pairs)==len(dict(pairs)), 'duplicate field')
    return dict(pairs)

def prose(text):
    check(type(text) is str and 18<=len(text.strip())<=1200,'explanation length')

def validate(raw,packet,rubric):
    check(len(raw)<=32000,'oversize')
    b=json.loads(raw,object_pairs_hook=unique)
    sections=dict(re.findall(r'^@@ (\w+)\n(.*?)(?=^@@ |\Z)',packet,re.M|re.S))
    reasons='baseline_reason gate_reason constraints readiness_reason priority_edit test'.split()
    check(type(b) is dict and set(b)==set(reasons+['criteria','total','baseline_postcall','gate_applied','readiness','discussion']),'fields')
    for key in reasons: prose(b[key])
    for key in ('baseline_postcall','gate_applied'):check(type(b[key]) is bool,key)
    check(b['readiness'] in ('hold','pilot','train'),'readiness')
    check(b['discussion'] in ('discuss','clarify','decline'),'discussion')
    check(type(b['criteria']) is dict and b['criteria'].keys()==rubric['criteria'].keys(),'coverage')
    marks={}
    for key,row in b['criteria'].items():
        check(type(row) is dict and set(row)=={'mark','ref','quote','strength','gap'},key)
        mark,ref,q=row['mark'],row['ref'],row['quote']
        check(type(mark) is int and str(mark) in rubric['scale'],key+' mark')
        check(ref in sections and ref!='Map',key+' source')
        check(type(q) is str and 12<=len(q.strip())<=155 and '\n' not in q and q in sections[ref],key+' quote')
        allowed={'data':('C03','C04','C05','O04'),'signals':('C06','C10'),'baseline':('C07',),
                 'reward':('P1',),'alignment':('C20',),'gaming':('C30',),'plan':('P2',)}
        current='C40' in sections
        if current:
            allowed.update(signals=('C06',),alignment=('C16',),gaming=(('C33' if 'C45' in sections else 'C31'),))
        check(ref in allowed[key],key+' evidence location')
        starts={'baseline':'X = np.array(', 'alignment':'return (', 'gaming':'return margins,'}
        if current:
            starts.update(signals='return re.compile(',alignment='return (contextual_features(',gaming='keep = [')
        if key in starts:
            lines=[t.strip() for t in sections[ref].splitlines() if t.strip().startswith(starts[key]) and (key!='alignment' or current or t.strip().endswith('.numpy()'))]
            check(len(lines)==1 and q.strip()==lines[0],key+' decisive line')
        if current and key=='reward':
            block=sections[ref].split('Score the candidate in its own conversation',1)[-1].split('Check eligibility before ranking',1)[0]
            check(q in block, 'reward subsection')
        if current and key=='data' and ref=='C05':
            check(q in sections[ref].split('### 2.')[0], 'audit subsection')
        if key=='plan':
            begin,end=('What I would do with two more weeks','Tools and assistance.') if current else ('Two more weeks','Tools & AI')
            check(begin in sections[ref] and end in sections[ref] and q in sections[ref].split(begin)[-1].split(end)[0],'plan subsection')
        prose(row['strength'])
        prose(row['gap'])
        marks[key]=mark
    check(type(b['total']) is int and b['total']==sum(marks.values()),'total')
    return dict(packet_sha256=hashlib.sha256(packet.encode()).hexdigest(),marks=marks,total=b['total'],
                fit_out_of_10=round(10*b['total']/28,2),ballot=b)

if __name__=='__main__':
    app=Path('/app')
    out=Path('/logs/verifier')
    out.mkdir(exist_ok=True,parents=True)
    try:
        p=app/'output/ballot.json'
        check(p.is_file() and not p.is_symlink() and p.stat().st_size<=32000,'ballot file')
        result=validate(p.read_text(),(app/'packet.txt').read_text(),json.loads((app/'rubric.json').read_text()))
        (out/'review.json').write_text(json.dumps(result,indent=2)+'\n')
        (out/'reward.txt').write_text('1\n')
    except Exception as exc:
        (out/'error.txt').write_text(str(exc))
        (out/'reward.txt').write_text('0\n')
