from pathlib import Path
import hashlib, json, re, subprocess, shutil
root = Path(__file__).resolve().parent
src = root/'frozen'
prior = src/'v2.1'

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
    assert len(memo)==2 and len(brief)==4 and len(nb['cells'])==32
    sections = {'Map':'''C01-C32 = 1-based notebook cells including narrative. O = saved output for that position. P1-P2 = all two memo pages. B1-B3 = assignment pages, fourth has only print furniture. R = supporting README. PDF text whitespace normalized, print headers and URLs removed. All cell sources and saved streams included, links stripped. No saved plot images in this file. No metadata, archive, raw rows or independent rerun. Template dictionaries and authored probes are code.'''}
    sections.update({f'B{i}':v for i,v in enumerate(brief[:3],1)})
    counts = [0,0]
    for i,c in enumerate(nb['cells'],1):
        sections[f'C{i:02}']=''.join(c['source'])
        counts[0]+=int(c['cell_type']=='code')
        outputs=c.get('outputs',[])
        assert all(o['output_type']=='stream' for o in outputs)
        counts[1]+=len(outputs)
        if outputs:
            sections[f'O{i:02}']=''.join(''.join(o['text']) for o in outputs)
    sections.update({'P1':memo[0],'P2':memo[1],'R':(src/'README.md').read_text()})
    packet=''.join('@@ '+key+'\n'+value.strip()+'\n\n' for key,value in sections.items())
    packet=re.sub(r'\]\(https?://[^)]+\)',']',packet)
    assert not re.search(r'\bC\d{5}\b|[\w.+-]+@[\w.-]+\.\w+|/Users/|https?://|Bearer |sk-[\w-]{12,}',packet)
    return packet,counts

changes = {'k7p':('X = np.array([list(r.values()) for r in flags],dtype=float)',"X = np.array([list(r.values())+[int(c[0]['call_duration_sec'])] for r,c in zip(flags,kept)],dtype=float)"),
           't4h':None,'n2v':('return (observed-base).numpy()','return (base-observed).numpy()')}

if __name__=='__main__':
    packet,counts=render()
    prompt=(prior/'instruction.md').read_text().split('For this submission,')[0].rstrip()+'''

Use the simple signup logistic regression as principal baseline. Trace the features from construction to fit and distinguish offline labels from live inputs. For alignment quote the exact return line producing the historical score margin before bounding. Check its orientation against the equation, the alternative comparison function and saved results. If a contradiction changes a comparison, explain the consequence there. For gate_applied inspect whether both repetition and sales-pressure checks actually restrict returned candidate scores. Scope and empty-input checks alone do not count. Credit concrete proposed safeguards as design work. Cite the scoring path or stress test for gaming. Explicitly check AI disclosure across all supplied candidate files in constraints, separately from scientific marks. Include the most important unresolved uncertainty and the observable result of the priority test.
'''
    meta=dict(protocol=sha(root/'Protocol.md'),frozen=tree(src),code_cells=counts[0],streams=counts[1],
              data_sha256=sha(root.parents[1]/'data/candidate_sales_calls.csv'),cases={},
              model='Native OpenAI Codex, GPT-6 family, inherited host settings. Exact build, seed, temperature, effort and cost unavailable. One sample per case.',
              head='06f7c164e4fccda0f32817f3534ed70696c08d0f',source='working tree, uncommitted notebook and memo')
    for key,edit in changes.items():
        task=root/'tasks'/key
        task.mkdir(parents=True)
        for f in ('environment/Dockerfile','environment/rubric.json','tests/test.sh','tests/judge.py','solution/solve.sh'):
            p=task/f
            p.parent.mkdir(exist_ok=True)
            shutil.copyfile(prior/f,p)
            p.chmod(0o755 if f.endswith('.sh') else 0o644)
        (task/'instruction.md').write_text(prompt)
        (task/'task.toml').write_text((prior/'task.toml').read_text().replace('v001-evidence','pairwise-review').replace('2.0.0','2.2.0'))
        if edit: assert packet.count(edit[0])==1 and edit[1] not in packet
        p=task/'environment/packet.txt'
        p.write_text(packet.replace(*edit) if edit else packet)
        meta['cases'][key]=tree(task)
        print(key,sha(p),len(p.read_text()),counts)
    (root/'inputs.json').write_text(json.dumps(meta,indent=2,sort_keys=True)+'\n')
