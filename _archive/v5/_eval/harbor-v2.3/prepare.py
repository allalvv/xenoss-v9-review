from pathlib import Path
import hashlib, json, re, subprocess, shutil
root = Path(__file__).resolve().parent
src = root/'frozen'
repo=root.parents[1]
prior=repo/'_archive/v4/_eval/harbor-v2.2/tasks/t4h'
artifact=repo/'_archive/v5'

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def tree(d):
    return {str(p.relative_to(d)):sha(p) for p in sorted(d.rglob('*')) if p.is_file() and p.name!='.DS_Store'}

def pages(p):
    text = subprocess.check_output(['pdftotext','-layout',str(p),'-'],text=True)
    return ['\n'.join(' '.join(t.split()) for t in s.splitlines() if t.strip() and
                       not re.search(r'https?://|12/23/26|^\d/4$',t.strip())) for s in text.split('\f') if s.strip()]

def render():
    nb = json.loads((src/'Sales_Reply_Analysis.ipynb').read_text())
    memo = pages(src/'Sales_Reply_Reward.pdf')
    brief = pages(next(src.glob('Take*.pdf')))
    assert len(memo)==2 and len(brief)==4 and len(nb['cells'])==33
    sections = {'Map':'''C01-C33 = 1-based notebook cells including narrative. O = saved output for that position. P1-P2 = all two memo pages. B1-B3 = assignment pages, fourth has only print furniture. R = supporting README. PDF text whitespace normalized, print headers and URLs removed. All cell sources and saved streams included, links stripped. Saved PNGs in O18 and O26 omitted. The plotted metrics are available in text and plotting code. No metadata, archive, raw rows or independent rerun. Template dictionaries and authored probes are code.'''}
    sections.update({f'B{i}':v for i,v in enumerate(brief[:3],1)})
    counts = [0,0]
    for i,c in enumerate(nb['cells'],1):
        sections[f'C{i:02}']=''.join(c['source'])
        counts[0]+=int(c['cell_type']=='code')
        outputs=c.get('outputs',[])
        if i in (18,26):
            assert len(outputs)==1 and 'image/png' in outputs[0]['data']
            continue
        assert all(o['output_type']=='stream' for o in outputs)
        counts[1]+=len(outputs)
        if outputs:
            sections[f'O{i:02}']=''.join(''.join(o['text']) for o in outputs)
    sections.update({'P1':memo[0],'P2':memo[1],'R':(src/'README.md').read_text()})
    packet=''.join('@@ '+key+'\n'+value.strip()+'\n\n' for key,value in sections.items())
    packet=re.sub(r'\]\(https?://[^)]+\)',']',packet)
    assert not re.search(r'\bC\d{5}\b|[\w.+-]+@[\w.-]+\.\w+|/Users/|https?://|Bearer |sk-[\w-]{12,}',packet)
    return packet,counts

changes = {'q8m':('return (observed-base).numpy()','return (base-observed).numpy()'),
           'p3z':None,
           'j6d':('X = np.array([list(r.values()) for r in flags],dtype=float)',"X = np.array([list(r.values())+[int(c[0]['call_duration_sec'])] for r,c in zip(flags,kept)],dtype=float)")}

if __name__=='__main__':
    src.mkdir()
    for f in [next(repo.glob('Take*.pdf'))]+[artifact/n for n in ('Sales_Reply_Analysis.ipynb','Sales_Reply_Reward.pdf','README.md')]:
        shutil.copyfile(f,src/f.name)
    packet,counts=render()
    prompt=(prior/'instruction.md').read_text().rstrip()+'''

Use the same evidence standard for each criterion independently. On signals, assess the definitions and extraction in the notebook. Cite the feature rule. A plausible rule with acknowledged ambiguity meets the brief. For the highest mark require direct evidence bounding extraction errors on the relevant signals. Performance of a downstream model alone cannot do this. On plan, assess the two weeks in the memo. Concrete feasible work meets the brief. For the highest mark require a stated decision rule for proceeding or stopping, which may be qualitative. Do not let an impressive result, an unrelated defect, or a recommendation about future use shift either mark. For data cite a check or explicit exclusion. For reward cite the memo equation. Use a single exact quote for each. In constraints distinguish the reported roles of models and tools from what can be verified in the supplied materials. If the code and saved results conflict, name which results cannot be trusted and why. Separate missing future evidence from omissions in this assignment.
'''
    meta=dict(protocol=sha(root/'Protocol.md'),frozen=tree(src),previous=tree(prior),previous_review=sha(prior.parents[1]/'Review.md'),code_cells=counts[0],streams=counts[1],plots_omitted=[18,26],
              data_sha256=sha(repo/'_data/candidate_sales_calls.csv'),cases={},
              model='Native OpenAI Codex, GPT-6 family, inherited host settings. Exact build, seed, temperature, effort and cost unavailable. One sample per case.',
              head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),source='_archive/v5 working files',generator=sha(Path(__file__)))
    for key,edit in changes.items():
        task=root/'tasks'/key
        task.mkdir(parents=True)
        for f in ('environment/Dockerfile','environment/rubric.json','tests/test.sh','tests/judge.py','solution/solve.sh'):
            p=task/f
            p.parent.mkdir(exist_ok=True)
            shutil.copyfile(prior/f,p)
            p.chmod(0o755 if f.endswith('.sh') else 0o644)
        (task/'instruction.md').write_text(prompt)
        (task/'task.toml').write_text((prior/'task.toml').read_text().replace('2.2.0','2.3.0'))
        if edit: assert packet.count(edit[0])==1 and edit[1] not in packet
        p=task/'environment/packet.txt'
        p.write_text(packet.replace(*edit) if edit else packet)
        meta['cases'][key]=tree(task)
        print(key,sha(p),len(p.read_text()),counts)
    (root/'inputs.json').write_text(json.dumps(meta,indent=2,sort_keys=True)+'\n')
