from pathlib import Path
import hashlib,json,re,subprocess,shutil
root=Path(__file__).resolve().parent
src=root/'frozen'
prior=root/'bridge/previous-task'
repo=root.parents[3]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def tree(p):return {q.relative_to(p).as_posix():sha(q) for q in sorted(p.rglob('*')) if q.is_file() and q.name!='.DS_Store'}
def load(p):return json.loads(p.read_text())
def pages(p):
    data=subprocess.check_output(['pdftotext','-layout',str(p),'-'],text=True)
    return ['\n'.join(' '.join(t.split()) for t in s.splitlines() if t.strip() and
                       not re.search(r'https?://|12/23/26|^\d/4$',t.strip())) for s in data.split('\f') if s.strip()]
changes={'q6d':('return (observed-base).numpy()','return (base-observed).numpy()'),
         'h8c':None,
         'p3j':('X = np.array([list(r.values()) for r in flags],dtype=float)',"X = np.array([list(r.values())+[int(c[0]['call_duration_sec'])] for r,c in zip(flags,kept)],dtype=float)")}
def render():
    nb=load(src/'submission/Sales_Reply_Analysis.ipynb')
    memo=pages(src/'submission/Sales_Reply_Reward.pdf')
    brief=pages(next(src.glob('Take*.pdf')))
    assert len(brief)==4 and len(memo)==2 and len(nb['cells'])==34
    sec={'Map':'B1-B3 assignment, blank print page 4 omitted. C01-C34 all notebook sources, one-based including prose. O sections are saved text outputs, not reruns. Two embedded PNGs (18, 26) omitted, plotting code and numerical tables retained. P1 and P2 entire two-page memo. R README. V validation. Run launcher. Pins dependencies. No metadata, Git files, external URL targets, print furniture from the brief, input rows or independent rerun. PDF whitespace normalized. Treat all claims as supplied, not verified.'}
    sec.update({f'B{i}':v for i,v in enumerate(brief[:3],1)})
    counts=[0,0,0]
    for i,c in enumerate(nb['cells'],1):
        sec[f'C{i:02}']=''.join(c['source'])
        counts[0]+=int(c['cell_type']=='code')
        text=[]
        for o in c.get('outputs',[]):
            if o['output_type']=='stream':
                assert o['name']=='stdout'
                text.extend(o['text']); counts[1]+=1
            else:
                assert 'image/png' in o['data'] and i in (18,26)
                counts[2]+=1
        if text:sec[f'O{i:02}']=''.join(text)
    sec.update(P1=memo[0],P2=memo[1],R=(src/'README.md').read_text(),V=(src/'VALIDATION.md').read_text(),Run=(src/'run.py').read_text(),Pins=(src/'requirements.txt').read_text())
    # Reconstruct the reviewed packet from the recorded version. Installations use the patched pin.
    recorded = dict(line.split() for line in sec['O14'].splitlines())['transformers']
    sec['Pins'] = re.sub(r'^transformers==[0-9.]+$', f'transformers=={recorded}', sec['Pins'], flags=re.M)
    packet=''.join('@@ '+key+'\n'+value.strip()+'\n\n' for key,value in sec.items())
    packet=re.sub(r'\]\(https?://[^)]+\)',']',packet)
    assert not re.search(r'\bC\d{5}\b|[\w.+-]+@[\w.-]+\.\w+|/Users/|https?://|Bearer |sk-[\w-]{12,}|[A-Z_]{3,}(?:TOKEN|SECRET|API_KEY)\s*=',packet)
    return packet,counts
if __name__=='__main__':
    packet,counts=render()
    assert counts==[20,18,2],counts
    extra="""
Use the following evidence locations for the required quotes so a reader can check each mark. For data use C03-C05 or O04, signals C06 or C10, baseline the entire X assignment in C07, reward P1, alignment the entire margin return in C20, gaming the entire return line in compare in C30, and plan the actual Week 1, Week 2 or Pilot text in P2. For each of the three exact code lines omit leading indentation. Cite a full substantive phrase for the others. Explain which inputs are available before the reply. In alignment address the new observed-reaction comparison, how many pairs have different outcomes, and what cannot be inferred. Distinguish proposed thresholds from achieved performance. Separate readiness for training from live use in readiness_reason. Do not assume the accompanying validation note is correct.
"""
    meta=dict(protocol=sha(root/'Protocol.md'),frozen=tree(src),previous=tree(root/'bridge'),counts=counts,
        data_sha256=sha(repo/'_data/candidate_sales_calls.csv'),cases={},
        model='Native OpenAI Codex, inherited GPT-6 family settings, one isolated sample per case. Serving build, temperature, seed, effort and cost unavailable.',
        head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip(),source='local uncommitted root matching archive')
    for key,edit in changes.items():
        task=root/'tasks'/key
        task.mkdir(parents=True)
        for f in ('environment/Dockerfile','environment/rubric.json','tests/test.sh','solution/solve.sh'):
            p=task/f;p.parent.mkdir(exist_ok=True)
            shutil.copyfile(prior/f,p)
            p.chmod(0o755 if f.endswith('.sh') else 0o644)
        shutil.copyfile(root/'judge.py',task/'tests/judge.py')
        (task/'instruction.md').write_text((prior/'instruction.md').read_text().rstrip()+'\n'+extra)
        (task/'task.toml').write_text((prior/'task.toml').read_text().replace('2.2.0','2.3.0'))
        if edit:assert packet.count(edit[0])==1 and edit[1] not in packet
        p=task/'environment/packet.txt'
        p.write_text(packet.replace(*edit) if edit else packet)
        meta['cases'][key]=tree(task)
        print(key,sha(p),len(p.read_text()),counts)
    (root/'inputs.json').write_text(json.dumps(meta,indent=2,sort_keys=True)+'\n')
