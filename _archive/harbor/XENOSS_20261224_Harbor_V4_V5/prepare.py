from freeze import *
sets={'v4':{'n7f':'real','b2h':'duration','s9p':'selection'},'v5':{'c3m':'selection','y6d':'real','k8r':'duration'}}
edits={'duration':("X = np.array([list(r.values()) for r in flags],dtype=float)","X = np.array([list(r.values())[:-1]+[int(c[0]['call_duration_sec'])] for r,c in zip(flags,kept)],dtype=float)"),'selection':("keep = [i for i,(k,_) in enumerate(states) if k=='clear']","keep = [i for i,(k,_) in enumerate(states) if k!='review']")}
def pages(f):
 out=subprocess.check_output(['pdftotext','-layout',str(f),'-'],text=True)
 return ['\n'.join(' '.join(t.split()) for t in s.splitlines() if t.strip() and not re.search(r'https?://|12/23/26|^\d/4$',t.strip())) for s in out.split('\f') if s.strip()]
def render(v):
 b=P('frozen')/v
 n=json.loads((b/files[0]).read_text())
 p=pages(b/files[1]);brief=pages('frozen/brief.pdf');assert len(p)==2 and len(brief)==4 and brief[3]==''
 sec={'Map':''}
 for i,s in enumerate(brief[:3],1):sec['B'+str(i)]=s
 plots=[];text=0
 for i,c in enumerate(n['cells'],1):
  sec[f'C{i:02}']=''.join(c['source'])
  for o in c.get('outputs',[]):
   if 'image/png' in o.get('data',{}):plots.append(i);continue
   assert o['output_type']=='stream'
   k=f'O{i:02}';sec[k]=sec.get(k,'')+''.join(o['text'])
  text+=int(f'O{i:02}' in sec)
 assert len(plots)==2
 sec['P1'],sec['P2']=p
 sec['Map']=f"""B1-B3 assignment, blank print page 4 excluded. C01-C{len(n['cells'])} all notebook cells including narrative. O sections are saved printouts for {text} cells. PNGs at {plots} omitted, plotting code and numerical tables retained. P1-P2 full memo. PDF whitespace normalized, version names masked and URL targets removed. No input rows, metadata, supplemental files, or independent execution evidence. Authored examples and templates are part of the notebook."""
 body=''.join('@@ '+key+'\n'+value.strip()+'\n\n' for key,value in sec.items())
 body=re.sub(r'\]\(https?://[^)]+\)',']',body)
 body=re.sub(r'\b[vV][45]\b','this submission',body).replace('\u00ad','-')
 assert not re.search(r'\bC\d{5}\b|[\w.+-]+@[\w.-]+\.\w+|/Users/|https?://|Bearer |sk-[\w-]{12,}|/28\b|out of 28|harbor-v|_eval/|baseline_postcall|gate_applied|reviewer flagged|_archive/|blind controls',body,re.I)
 return body
if __name__=='__main__':
 assert tree(P('frozen'))==json.loads(P('source.json').read_text())['hashes']
 prior=P('frozen/prior/v5')
 prompt=(prior/'instruction.md').read_text().split('For alignment quote')[0]
 prompt+='''For each criterion use a verbatim single-line quote, preserving punctuation and spacing. For data cite a check or explicit exclusion in C03, C04, O04 or C05. For signals quote the full matching return line starting with return re.compile in the phrase matcher. Assess signal extraction evidence separately from downstream prediction. For baseline cite the entire X = np.array line constructing the principal feature matrix. For reward quote the R equation on P1. For alignment quote the first return line of the subtraction for the memo model (if subtraction occurs on features cite the return in the feature difference function, otherwise cite the historical score difference). Check its orientation against the memo, candidate path and saved results. For gaming quote the entire keep = list comprehension in compare. Follow screening, multiple permissions, scoring, tie handling and selection. Explain whether saved claims follow from the source, including which results any discrepancy affects. For plan cite the two-week section on P2. Name P1 and P2 explicitly in plan.strength and reconcile the decision across pages. Check reported AI roles and assumptions in constraints. Do not infer access to supplemental material.
A plausible rule with acknowledged ambiguity meets the signals brief. For the highest mark require direct evidence bounding extraction errors. A concrete two-week plan meets the brief. For the highest mark require a stated proceed or stop rule, which may be qualitative. Assess each criterion independently and apply the rubric uniformly. Explain why any defect changes the relevant mark. A targeted example in your reasoning must be identified as hypothetical unless printed in the packet.'''
 old=(prior/'tests/judge.py').read_text()
 add="""        rules={'signals':'return re.compile(', 'baseline':'X = np.array(', 'gaming':'keep = ['}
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
"""
 new=old.replace("        prose(row['strength'])",add+"        prose(row['strength'])")
 assert old!=new
 key={}
 for v,group in sets.items():
  orig=render(v)
  for tag,kind in group.items():
   dest=P('tasks')/tag;view=P('views')/tag;view.mkdir(parents=True,exist_ok=True)
   body=orig
   if kind in edits:
    a,b=edits[kind];assert orig.count(a)==1 and b not in orig
    body=orig.replace(a,b);assert body.replace(b,a)==orig
   assert sum(x!=y for x,y in zip(orig.splitlines(),body.splitlines()))==int(kind!='real')
   for f in ('environment/Dockerfile','environment/rubric.json','solution/solve.sh','tests/test.sh','task.toml'):
    dst=dest/f;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(prior/f,dst)
    if f.endswith('.sh'):dst.chmod(0o755)
   t=dest/'task.toml';t.write_text(t.read_text().replace('2.5.0','2.6.0'))
   (dest/'tests/judge.py').write_text(new)
   (dest/'instruction.md').write_text(prompt+'\n')
   (dest/'environment/packet.txt').write_text(body)
   for f in ('instruction.md','environment/packet.txt','environment/rubric.json'):
    shutil.copyfile(dest/f,view/P(f).name)
   key[tag]=dict(version=v,kind=kind,inputs=tree(dest),view=tree(view))
   print(tag,len(body),body.splitlines()[1][:160])
 save('private-key.json',key)
