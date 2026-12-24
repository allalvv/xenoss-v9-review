"""Preserve reviewer ballots and validate their citations against frozen views."""
from prepare import *
from judge import validate
import sys
meta=load(root/'inputs.json')
for k in sys.argv[1:]:
    view=root/'views'/k
    task=root/'tasks'/k
    expected=meta['cases'][k]
    for f in ('instruction.md','environment/packet.txt','environment/rubric.json'):
        assert sha(view/Path(f).name)==sha(task/f)==expected[f]
    path=view/'ballot.json'
    target=task/'solution/ballot.json'
    if not target.exists():
        with target.open('xb') as f:f.write(path.read_bytes())
    assert sha(target)==sha(path)
    b=validate(target.read_text(),(view/'packet.txt').read_text(),load(view/'rubric.json'))
    print(k,b['marks'],b['total'],b['ballot']['readiness'])
