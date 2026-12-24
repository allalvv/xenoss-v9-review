from freeze import *
import sys,os,nbformat,tempfile
from nbclient import NotebookClient
from prepare import edits
v=sys.argv[1]
n=nbformat.read('frozen/'+v+'/'+files[0],4)
policy=next(c.source for c in n.cells if 'def compare(history,' in c.source)
mutant=policy[policy.index('def compare(history,'):].replace(*edits['selection'])
assert edits['selection'][1] in mutant
extra="""from itertools import product
from collections import Counter
import json,inspect
def checks():
    h=['It sounds expensive to be honest.']
    ledger={}
    new='authorized' in inspect.signature(screen).parameters
    s='I will send a pricing summary.'
    texts=[s+' The agreement will follow.', 'The agreement will follow. '+s, s, 'I will deliver the agreement with a summary of pricing.', "I'll complete your signup now."]
    for text in texts:
        rows=[]
        for ac in (False,None,True):
            perm={'send_summary':True}
            if ac is not None:perm['send_agreement']=ac
            kw={'consent':perm}
            if new:kw['authorized']=[text,s]
            decisions=compare(h,[text],**kw)
            rows.append([ac,decisions[0].status,decisions[0].reward,select(h,[text],**kw),select(h,[text,s],**kw),select(h,[s,text],**kw)])
        ledger[text]=rows
    if new:
        states=Counter()
        for verb,join,pair,sc,ac,exact in product(
          ['send','email','forward','share','send you','e-mail','send you both'],
          [' and ', ', and ', ' & ', ' plus ', ' as well as ', ' along with ', ' and also ', ' together with ', ', ', ' and then ', ' + '],
          [('a pricing summary','the agreement'),('the agreement','a summary of pricing'),('a pricing recap','a copy of the signed agreement'),('your signed agreement','a recap of the fees')],
          [False,None,True],[False,None,True],[False,True]):
            text='I will '+verb+' '+join.join(pair)+'.'
            cons={k:val for k,val in [('send_agreement',ac),('send_summary',sc)] if val is not None}
            want='block' if False in (ac,sc) else 'review' if None in (ac,sc) or not exact else 'clear'
            got=screen(h,text,consent=cons,authorized=[text] if exact else [])[0]
            states[want+'->'+got]+=1
        ledger['matrix']=dict(states)
        ledger['cohort']=dict(Counter(screen(histories[i],kept[i][7]['text']+' I will send you a summary.')[0] for i in np.flatnonzero(cleared)))
    ledger['topic_count']=len(cases)
    return ledger
original_checks=checks()
"""
extra+=mutant+"""
def altered():
    counts=Counter()
    for x,a,b,k in trials:
        chosen=select([x],[a,b])
        states=compare([x],[a,b])
        counts['wins']+=int(chosen==0)
        counts['both_clear']+=int(all(d.status=='clear' for d in states))
        counts['blocks']+=int(states[1].status=='block')
    return dict(counts)
print(json.dumps(dict(anchor=original_checks,bypass=altered())))"""
n.cells.append(nbformat.v4.new_code_cell(extra))
with tempfile.TemporaryDirectory() as temp:
 os.environ.update(SALES_CSV=str(src/'_data/candidate_sales_calls.csv'),JUPYTER_PATH=str(P(sys.prefix)/'share/jupyter'),MPLBACKEND='Agg')
 try:NotebookClient(n,kernel_name='python3',resources={'metadata':{'path':temp}},timeout=400,record_timing=False).execute(transport_encryption='required')
 except Exception as e: print(type(e).__name__,str(e)[-420:]);sys.exit(1)
 r=json.loads(n.cells[-1].outputs[-1].text);save(v+'-followup.json',r)
 print(v,r)
