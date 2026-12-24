from pathlib import Path
import hashlib, json, re, subprocess, shutil
root = Path(__file__).resolve().parent
src = root/'frozen'
repo=root.parents[3]
prior=root.parent/'harbor-v2.5/tasks/s2y'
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
    assert len(memo)==2 and len(brief)==4 and len(nb['cells'])==48
    sections = {'Map':'''C01-C48 = 1-based notebook cells including narrative. O = saved output for that position. P1-P2 = all two memo pages. B1-B3 = assignment pages, fourth has only print furniture. Proposed repository root: submission/Sales_Reply_Analysis.ipynb and submission/Sales_Reply_Reward.pdf plus R = README.md, V = VALIDATION.md, U = run.py, D = requirements.txt, G = .gitattributes. PDF text whitespace normalized, print headers and URLs removed. All cell sources and saved streams included, links stripped. Saved PNGs in O18 and O26 omitted. The plotted metrics are available in text and plotting code. No metadata, archive, raw rows or independent rerun. Template dictionaries and authored probes are code.'''}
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
    assert len([k for k in sections if k.startswith('O')])==21
    packet=''.join('@@ '+key+'\n'+value.strip()+'\n\n' for key,value in sections.items())
    packet=re.sub(r'\]\(https?://[^)]+\)',']',packet)
    assert not re.search(r'\bC\d{5}\b|[\w.+-]+@[\w.-]+\.\w+|/Users/|https?://|Bearer |sk-[\w-]{12,}',packet)
    return packet.replace('\u00ad','-'),counts


package=['.gitattributes','README.md','VALIDATION.md','requirements.txt','run.py',
         'submission/Sales_Reply_Analysis.ipynb','submission/Sales_Reply_Reward.pdf']
leak=('X = np.array([list(r.values()) for r in flags],dtype=float)',"X = np.array([list(r.values())+[int(c[0]['call_duration_sec'])] for r,c in zip(flags,kept)],dtype=float)")
flip=('return (observed-base).numpy()','return (base-observed).numpy()')
edges=(r'return re.compile(r"(?<![\w\[])(?:" + terms + r")(?![\w\]])")','return re.compile(terms)')
gate=("keep = [i for i,(k,_) in enumerate(states) if k=='clear']","keep = [i for i,(k,_) in enumerate(states) if k!='review']")
extra="\nFor gaming, trace replies that propose multiple actions through permission lookup, exact wording and final selection. Check the saved consent checks against actual code. Separate trusted inputs from implementation defects. Keep the gate_applied definition for repetition and pressure. For defects quote the most decisive line itself, including the matching expression for signals or the code responsible for a gaming failure.\n"
conflict=("permission = consent.get(hit.lastgroup)","permission = True if hit.lastgroup == 'collect_payment' and consent.get('start_trial') else consent.get(hit.lastgroup)")
extra+="Trace summary permissions and tie handling through the public functions. Compare their actual behavior to the regression cases. For a discrepancy, quote the responsible source line in the gaming row. For signals quote the actual matching rule.\n"
summary=("for key,pattern in actions.items()", "for key,pattern in actions.items() if key != 'send_summary'")
tie=("return leaders[0] if len(leaders) == 1 else None","return leaders[0] if leaders else None")
coord=("shared = list(coordinated_deliveries(s))","shared = []")
cases={'tasks': {'c4n':None,'w9b':summary,'k3v':tie,'g7p':coord}}
def packets():
    current,counts=render()
    assert counts[0]==27
    for phase,group in cases.items():
        for key,edit in group.items():
            if phase=='bridge':
                body=(prior.parent/edit/'environment/packet.txt').read_text()
            else:
                if edit: assert current.count(edit[0])==1 and edit[1] not in current
                body=current.replace(*edit) if edit else current
            assert not re.search(r'\bC\d{5}\b|[\w.+-]+@[\w.-]+\.\w+|/Users/|https?://|Bearer |sk-[\w-]{12,}',body)
            yield phase,key,body
def live(f):
    return repo/f if f=='.gitattributes' and not (artifact/f).exists() else artifact/f
if __name__=='__main__':
    src.mkdir()
    (src/'submission').mkdir()
    brief,=repo.glob('Take-Home Task*.pdf')
    shutil.copyfile(brief,src/brief.name)
    for f in package:
        blob=live(f).read_bytes()
        assert blob==live(f).read_bytes()
        (src/f).write_bytes(blob)
    old=prior.parents[1]
    meta=dict(protocol=sha(root/'Protocol.md'),frozen=tree(src),
              package={name:sha(live(name)) for name in package},cases={},
              code_cells=27,streams=render()[1][1],text_cells=21,plots_omitted=[18,26],
              generator=sha(root/'prepare.py'),data_sha256=sha(repo/'_data/candidate_sales_calls.csv'),
              previous_manifest=sha(old/'manifest.json'),
              model='Native OpenAI Codex, GPT-6 family, inherited host settings. Exact build, seed, temperature, effort and model cost unavailable. One new isolated-context reviewer per case, no selection.',
              environment='Harbor 0.25.0, local Docker oracle, --no-stream, separate no-network verifier, no external model or Hub, no trial retries')
    for phase,k,body in packets():
        dest=root/phase/k
        shutil.copytree(prior,dest,ignore=shutil.ignore_patterns('ballot.json','.DS_Store','__pycache__'))
        (dest/'environment/packet.txt').write_text(body)
        (dest/'instruction.md').write_text((prior/'instruction.md').read_text()+extra)
        meta['cases'][k]=tree(dest)
        print(k,meta['cases'][k]['environment/packet.txt'],len(body))
    (root/'inputs.json').write_text(json.dumps(meta,sort_keys=True,indent=2)+'\n')

    original=render()[0]
    assert not re.search(r'harbor-v|baseline_postcall|gate_applied|out of 28|/28\b|prior grade|verifier reward|_archive/|_eval/',original,re.I)
    for k,change in cases['tasks'].items():
        body=(root/'tasks'/k/'environment/packet.txt').read_text()
        assert sum(a!=b for a,b in zip(original.splitlines(),body.splitlines()))==int(bool(change))
        assert len(body.splitlines())==len(original.splitlines())
        for f,d in tree(prior).items():
            if f not in ['instruction.md','environment/packet.txt','solution/ballot.json']:
                assert meta['cases'][k][f]==d
    print('Packet and change checks passed.',render()[1])

