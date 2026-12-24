from pathlib import Path
import hashlib, json, re, subprocess, shutil
root = Path(__file__).resolve().parent
src = root/'frozen'
repo=root.parents[3]
prior=root.parent/'harbor-v2.4-r2/tasks/h9n'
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
    nb = json.loads((src/'submission/Sales_Reply_Analysis.ipynb').read_text())
    memo = pages(src/'submission/Sales_Reply_Reward.pdf')
    brief = pages(next(src.glob('Take*.pdf')))
    assert len(memo)==2 and len(brief)==4 and len(nb['cells'])==35
    sections = {'Map':'''C01-C35 = 1-based notebook cells including narrative. O = saved output for that position. P1-P2 = all two memo pages. B1-B3 = assignment pages, fourth has only print furniture. Proposed repository root: submission/Sales_Reply_Analysis.ipynb and submission/Sales_Reply_Reward.pdf plus R = README.md, V = VALIDATION.md, U = run.py, D = requirements.txt, G = .gitattributes. PDF text whitespace normalized, print headers and URLs removed. All cell sources and saved streams included, links stripped. Saved PNGs in O18 and O26 omitted. The plotted metrics are available in text and plotting code. No metadata, archive, raw rows or independent rerun. Template dictionaries and authored probes are code.'''}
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
    sections.update({k:(src/f).read_text() for k,f in [('V','VALIDATION.md'),('U','run.py'),('D','requirements.txt'),('G','.gitattributes')]})
    assert len([k for k in sections if k.startswith('O')])==16
    packet=''.join('@@ '+key+'\n'+value.strip()+'\n\n' for key,value in sections.items())
    packet=re.sub(r'\]\(https?://[^)]+\)',']',packet)
    assert not re.search(r'\bC\d{5}\b|[\w.+-]+@[\w.-]+\.\w+|/Users/|https?://|Bearer |sk-[\w-]{12,}',packet)
    return packet.replace('\u00ad','-'),counts


package=['.gitattributes','README.md','VALIDATION.md','requirements.txt','run.py',
         'submission/Sales_Reply_Analysis.ipynb','submission/Sales_Reply_Reward.pdf']
leak=('X = np.array([list(r.values()) for r in flags],dtype=float)',"X = np.array([list(r.values())+[int(c[0]['call_duration_sec'])] for r,c in zip(flags,kept)],dtype=float)")
flip=('return (observed-base).numpy()','return (base-observed).numpy()')
cases={'bridge':{'c8x':'w6r','z4t':'h9n'},'tasks':{'p7b':flip,'s2y':None,'j5k':leak}}
extra="""
Before finalizing, reconcile both pages of the memo. In plan.strength explicitly name P1 and P2 and explain what each says about the decision, even if a page supplies no rule. Cite a literal memo fragment in the plan row. Apply the existing plan standard to that combined evidence. Distinguish the existence of a stop rule from the strength of the future validation sample. Assess gaming from its own exploit evidence and mitigation design. Separate evidence for the live candidate function from the code used to reproduce historical results. Give no unrelated bonus or penalty for an error elsewhere. When supporting files are present, reconcile them with the primary deliverables in constraints. Report material disagreements there without inventing requirements. Use literal single-line quotations and copy punctuation exactly.
"""
def packets():
    current,counts=render()
    assert counts==[20,18]
    for phase,group in cases.items():
        for key,edit in group.items():
            if phase=='bridge':
                body=(prior.parent/edit/'environment/packet.txt').read_text()
            else:
                if edit: assert current.count(edit[0])==1 and edit[1] not in current
                body=current.replace(*edit) if edit else current
            assert not re.search(r'\bC\d{5}\b|[\w.+-]+@[\w.-]+\.\w+|/Users/|https?://|Bearer |sk-[\w-]{12,}',body)
            yield phase,key,body
if __name__=='__main__':
    src.mkdir()
    (src/'submission').mkdir()
    brief,=repo.glob('Take-Home Task*.pdf')
    shutil.copyfile(brief,src/brief.name)
    for f in package:
        blob=subprocess.check_output(['git','show',':_archive/v5/'+f],cwd=repo)
        assert blob==(artifact/f).read_bytes()
        (src/f).write_bytes(blob)
    old=prior.parents[1]
    meta=dict(protocol=sha(root/'Protocol.md'),frozen=tree(src),
              package={name:sha(artifact/name) for name in package},cases={},
              code_cells=20,streams=18,text_cells=16,plots_omitted=[18,26],
              generator=sha(root/'prepare.py'),data_sha256=sha(repo/'_data/candidate_sales_calls.csv'),
              previous_manifest=sha(old/'manifest.json'),
              model='Native OpenAI Codex, GPT-6 family, inherited host settings. Exact build, seed, temperature, effort and model cost unavailable. One new isolated-context reviewer per case, no selection.',
              environment='Harbor 0.25.0, local Docker oracle, --no-stream, separate no-network verifier, no external model or Hub, no trial retries')
    for phase,k,body in packets():
        dest=root/phase/k
        shutil.copytree(prior,dest,ignore=shutil.ignore_patterns('ballot.json','.DS_Store','__pycache__'))
        (dest/'environment/packet.txt').write_text(body)
        (dest/'instruction.md').write_text((prior/'instruction.md').read_text()+extra)
        (dest/'task.toml').write_text((prior/'task.toml').read_text().replace('2.4.0','2.5.0'))
        meta['cases'][k]=tree(dest)
        print(k,meta['cases'][k]['environment/packet.txt'],len(body))
    (root/'inputs.json').write_text(json.dumps(meta,sort_keys=True,indent=2)+'\n')
