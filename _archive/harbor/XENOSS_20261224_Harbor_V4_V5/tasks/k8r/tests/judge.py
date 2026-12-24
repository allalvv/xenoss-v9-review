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
        source=sections[ref]
        # Only the memo and assignment come from line-wrapped PDF pages.
        if re.fullmatch(r'[PB][1-9]\d*',ref):
            source=re.sub(r'(?<=\S)\r?\n(?=\S)', ' ', source)
        check(type(q) is str and 12<=len(q.strip())<=155 and q.splitlines()==[q]
              and q in source,key+' quote')
        rules={'signals':'return re.compile(', 'baseline':'X = np.array(', 'gaming':'keep = ['}
        rules['alignment']='return (contextual_features(' if 'def context_difference(' in packet else 'return ('
        if key in rules:
            def relevant(s):
                if key=='alignment': return ('def context_difference(' if 'def context_difference(' in packet else 'def predict_scores(') in s
                if key=='gaming': return 'def compare(' in s
                if key=='baseline': return 'baseline = LogisticRegression(' in s
                return 'def phrase_pattern(' in s
            candidates=[(k,l.strip()) for k,s in sections.items() if k.startswith('C') and relevant(s) for l in s.splitlines() if l.strip().startswith(rules[key]) and (key!='alignment' or 'observed' in l or 'contextual_features' in l)]
            check(len(candidates)==1 and (ref,q.strip()) in candidates,key+' expression')
        elif key=='reward':
            check(ref=='P1' and any(q in l and 'R(' in l and 'σ' in l for l in source.splitlines()),key+' equation')
        elif key=='plan':
            check(ref=='P2' and q in source.split('What I would do with two more weeks',1)[1].split('Tools')[0],key+' section')
        elif key=='data':
            check(ref in ('C03','C04','O04','C05'),key+' section')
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
