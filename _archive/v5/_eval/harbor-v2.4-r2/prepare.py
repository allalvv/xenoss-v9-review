from pathlib import Path
import hashlib, json, re, subprocess, shutil
root = Path(__file__).resolve().parent
src = root/'frozen'
repo=root.parents[3]
prior=root.parent/'harbor-v2.4/tasks/p3z'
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

changes = {'g2a':('return (observed-base).numpy()','return (base-observed).numpy()'),
           'h9n':None,
           'w6r':('X = np.array([list(r.values()) for r in flags],dtype=float)',"X = np.array([list(r.values())+[int(c[0]['call_duration_sec'])] for r,c in zip(flags,kept)],dtype=float)")}


package=['.gitattributes','README.md','VALIDATION.md','requirements.txt','run.py',
         'submission/Sales_Reply_Analysis.ipynb','submission/Sales_Reply_Reward.pdf']
if __name__=='__main__':
    src.mkdir()
    for f in [next(repo.glob('Take*.pdf')),artifact/'README.md',artifact/package[-1],artifact/package[-2]]:
        shutil.copyfile(f,src/f.name)
    packet,counts=render()
    assert counts[0]==19
    assert (artifact/package[-2]).read_bytes()==(artifact/'outputs/Sales_Reply_Analysis.executed.ipynb').read_bytes()
    meta=dict(protocol=sha(root/'Protocol.md'),frozen=tree(src),
              package={name:sha(artifact/name) for name in package},cases={},
              code_cells=counts[0],streams=counts[1],plots_omitted=[18,26],
              generator=sha(root/'prepare.py'),data_sha256=sha(repo/'_data/candidate_sales_calls.csv'),
              previous_manifest=sha(prior.parents[1]/'manifest.json'),
              model=json.loads((prior.parents[1]/'inputs.json').read_text())['model'])
    for k,change in changes.items():
        dest=root/'tasks'/k
        shutil.copytree(prior,dest,ignore=shutil.ignore_patterns('ballot.json','.DS_Store','__pycache__'))
        if change: assert packet.count(change[0])==1 and change[1] not in packet
        (dest/'environment/packet.txt').write_text(packet.replace(*change) if change else packet)
        meta['cases'][k]=tree(dest)
        print(k,meta['cases'][k]['environment/packet.txt'],counts)
    (root/'inputs.json').write_text(json.dumps(meta,sort_keys=True,indent=2)+'\n')
