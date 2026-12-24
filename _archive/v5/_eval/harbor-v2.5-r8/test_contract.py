"""Exercise the unchanged mechanical verifier separately from semantic grading."""
import json
from pathlib import Path
import runpy

task=Path(__file__).resolve().parent/'../harbor-v2.5/tasks/s2y'
validate=runpy.run_path(str(Path(__file__).parent/'tasks/m6q/tests/judge.py'))['validate']
packet=(task/'environment/packet.txt').read_text()
rubric=json.loads((task/'environment/rubric.json').read_text())
raw=(task/'solution/ballot.json').read_text()
assert validate(raw,packet,rubric)['ballot']==json.loads(raw)
for defect in ('wrong total','wrong section','invented quote','boolean score','range','missing criterion','duplicate field'):
    b=json.loads(raw)
    if defect=='wrong total': b['total']-=1
    if defect=='wrong section': b['criteria']['baseline']['ref']='P2'
    if defect=='invented quote': b['criteria']['plan']['quote']='Not present in any evidence.'
    if defect=='boolean score': b['criteria']['signals']['mark']=True
    if defect=='range': b['criteria']['signals']['mark']=5; b['total']=sum(r['mark'] for r in b['criteria'].values())
    if defect=='missing criterion': del b['criteria']['data']
    modified=json.dumps(b)
    if defect=='duplicate field': modified='{"total":0,'+modified[1:]
    try:
        validate(modified,packet,rubric)
    except ValueError:
        continue
    raise AssertionError(defect)
# A valid quotation alone cannot establish the truth of the interpretation.
b=json.loads(raw)
b['baseline_postcall']=not b['baseline_postcall']
assert validate(json.dumps(b),packet,rubric)['ballot']==b
print('Valid ballot accepted. Seven malformed ballots rejected. False interpretation needs the independent controls.')

b=json.loads(raw)
assert b['criteria']['baseline']['ref']=='C07'
b['criteria']['baseline']['quote']="actual = Y[test]"
assert validate(json.dumps(b),packet,rubric)['ballot']==b
print("Irrelevant quotation accepted. Semantic checks required.")


b=json.loads(raw)
b['criteria']['baseline']['quote']="flags = [reply_flags(h,a) for h,a in zip(prefixes,answers)]"
assert validate(json.dumps(b),packet,rubric)['marks']==validate(raw,packet,rubric)['marks']
b['criteria']['baseline'].update(ref='C20',quote="return (observed-base).numpy()")
assert validate(json.dumps(b),packet,rubric)['ballot']==b
print("Alternative valid quote accepted. Different-topic authentic quote accepted. Owner must verify relevance.")
