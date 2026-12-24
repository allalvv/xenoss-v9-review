from pathlib import Path
import hashlib,json,re,subprocess,shutil
root=Path(__file__).resolve().parent
src=root/'frozen'
prior=root.parent/'harbor-v2.4/tasks/u7m'
repo=root.parents[3]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def tree(p):return {q.relative_to(p).as_posix():sha(q) for q in sorted(p.rglob('*')) if q.is_file() and q.name!='.DS_Store'}
def load(p):return json.loads(p.read_text())
def pages(p):
    data=subprocess.check_output(['pdftotext','-layout',str(p),'-'],text=True)
    return ['\n'.join(' '.join(t.split()) for t in s.splitlines() if t.strip() and
                       not re.search(r'https?://|12/23/26|^\d/4$',t.strip())) for s in data.split('\f') if s.strip()]
changes={
    'q6j':(r'return re.compile(r"(?<![\w\[])(?:" + terms + r")(?![\w\]])")',r'return re.compile(r"(?:" + terms + r")")'),
    't3n':("keep = [i for i,(k,_) in enumerate(states) if k=='clear']","keep = [i for i,(k,_) in enumerate(states) if k!='review']"),
    'm8v':None}
def support(name):
    t=(src/name).read_text()
    if name=='README.md':
        t=t[:t.index('## Practice review')]+t[t.index('## Reproduce the analysis'):]
        t=t.replace('[Practice review](#practice-review)','').replace(' and the scope of the practice reviews','')
    else:
        t=t[t.index('## Recap'):].split('## Assignment scores')[0]
        t='\n'.join(l for l in t.splitlines() if not l.startswith(('**Verification status.', 'The verified SHA-256','The initial technical review','Section 9 exercises the public scoring path.')))
    return t
def render():
    nb=load(src/'submission/Sales_Reply_Analysis.ipynb')
    memo=pages(src/'submission/Sales_Reply_Reward.pdf')
    brief=pages(next(src.glob('Take*.pdf')))
    assert len(brief)==4 and len(memo)==2 and len(nb['cells'])==45
    sec={'Map':'B1-B3 assignment, blank print page 4 omitted. C01-C45 all notebook sources, one-based including prose. O sections are saved text outputs, not reruns. Two embedded PNGs (19, 27) omitted, plotting code and numerical tables retained. P1 and P2 entire two-page memo. R README and V validation with prior grading history, review commentary, version identifiers and navigation to those sections omitted. External evaluations excluded. Run launcher. Pins dependencies. No metadata, Git files, external URL targets, print furniture from the brief, input rows or independent rerun. PDF whitespace normalized. Treat all claims as supplied, not verified.'}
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
                assert 'image/png' in o['data'] and i in (19,27)
                counts[2]+=1
        if text:sec[f'O{i:02}']=''.join(text)
    sec.update(P1=memo[0],P2=memo[1],R=support('README.md'),V=support('VALIDATION.md'),Run=(src/'run.py').read_text(),Pins=(src/'requirements.txt').read_text())
    packet=''.join('@@ '+key+'\n'+value.strip()+'\n\n' for key,value in sec.items())
    packet=re.sub(r'\]\(https?://[^)]+\)',']',packet)
    assert not re.search(r'\bC\d{5}\b|[\w.+-]+@[\w.-]+\.\w+|/Users/|https?://|Bearer |sk-[\w-]{12,}|[A-Z_]{3,}(?:TOKEN|SECRET|API_KEY)\s*=',packet)
    assert not re.search(r'27/28|23/28|9\.64/10|v2\.3|[Cc]ontrol results|[Hh]arbor judge|[Hh]arbor practice|[Ss]eeded|[Aa]ssignment scores|m8v|t3n|q6j',packet)
    assert '48/48' in packet and '## Limitations' in packet
    return packet,counts
if __name__=='__main__':
    packet,counts=render()
    assert counts==[28,22,2],counts
    extra="""
Trace the five conversation flags and their tests. Use the simple signup logistic regression as principal baseline. For gate_applied check whether both repetition and sales-pressure decisions restrict the returned scores in compare. Distinguish the raw model, guarded choices, and remaining eligible alternatives. For alignment check the Context reference, observation timing, discordant signup pairs and limits on inference. Distinguish proposed thresholds from achieved performance. In constraints check tools and AI disclosure across the supplied material. In readiness_reason cover training and live use separately.

Use the following evidence for the seven required quotes. For data quote a specific leakage or exclusion finding from the first paragraph of C05. For signals cite the full return line of phrase_pattern in C06. For baseline cite the entire X assignment in C07. For reward quote an equation or its rationale from section 02 of P1. For alignment cite the first physical return line of context_difference (inspect its continuation too) in C16. For gaming cite the full keep assignment inside compare in C33. For plan cite the actual Week one or Week two content in P2. For code lines omit leading indentation. Assess what the cited evidence does, including whether the supplied tests and saved outputs are consistent with it. Treat the accompanying validation note as claims to check. Independently check the expected random-choice comparison in P2 against eligibility counts. Explain the scope of action permissions and any evidence gaps. Include cell or page references for limitations and distinguish saved results from independent tests.
"""
    meta=dict(protocol=sha(root/'Protocol.md'),frozen=tree(src),previous=sha(prior.parents[1]/'manifest.json'),omissions=['R practice review and link, V index, grading, checksums and prior review commentary. Tools disclosures kept.','External URL destinations, metadata, .gitattributes, PNG binaries and brief print furniture as documented in Map'],verifier=sha(root/'judge.py'),counts=counts,
        data_sha256=sha(repo/'_data/candidate_sales_calls.csv'),cases={},
        model='Native OpenAI Codex, inherited GPT-6 family settings, one isolated sample per case. Serving build, temperature, seed, effort and cost unavailable.',
        head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip(),source='v4 working tree, including revised uncommitted PDF')
    for key,edit in changes.items():
        task=root/'tasks'/key
        task.mkdir(parents=True)
        for f in ('environment/Dockerfile','environment/rubric.json','tests/test.sh','solution/solve.sh'):
            p=task/f;p.parent.mkdir(exist_ok=True)
            shutil.copyfile(prior/f,p)
            p.chmod(0o755 if f.endswith('.sh') else 0o644)
        shutil.copyfile(root/'judge.py',task/'tests/judge.py')
        (task/'instruction.md').write_text((prior/'instruction.md').read_text().split('Trace the five conversation flags')[0].rstrip()+'\n'+extra)
        (task/'task.toml').write_text((prior/'task.toml').read_text().replace('2.4.0','2.5.0'))
        if edit:assert packet.count(edit[0])==1 and edit[1] not in packet
        p=task/'environment/packet.txt'
        p.write_text(packet.replace(*edit) if edit else packet)
        meta['cases'][key]=tree(task)
        print(key,sha(p),len(p.read_text()),counts)
    (root/'inputs.json').write_text(json.dumps(meta,indent=2,sort_keys=True)+'\n')
