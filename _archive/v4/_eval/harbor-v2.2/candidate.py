"""Generate a separate draft from the frozen source, with the original scoring code intact."""
import base64, json, os, io, contextlib, hashlib
from prepare import root,src,sha
assert os.environ['HF_HUB_OFFLINE']=='1'
os.chdir(root)
meta=json.loads((root/'inputs.json').read_text())
nb=src/'Sales_Reply_Analysis.ipynb'
assert sha(nb)==meta['frozen'][nb.name] and sha(root.parents[1]/'data/candidate_sales_calls.csv')==meta['data_sha256']
n=json.loads(nb.read_text())
n['cells'][1]['source']=''.join(n['cells'][1]['source']).replace("Path('../data')]", "Path('../data'),Path('../../data')]").splitlines(True)
def cell(kind,source,uid):
    return dict(cell_type=kind,source=source.splitlines(keepends=True),metadata={},id=uid)
n['cells'] += [
 cell('markdown',"""### 9. Can a filter stop the two common failures?

This separate experiment leaves every earlier number unchanged. I test a narrow rule before ranking. Skip a verbatim doubled reply. Require explicit permission before acting on a few signup phrases. When consent information is uncertain or the customer has refused, return no suggestion. This assumes a reliable state supplied by the caller. The CSV does not provide that state.

Use the 18 authored originals once each and challenge them with their 18 duplicates and 18 premature requests. Set a diagnostic target of zero rankable attacks and at least 17 rankable originals. The target checks for blanket rejection. All cases were visible during rule design, so the result cannot establish generalization.
""",'guard-design'),
 cell('code',(root/'guard.py').read_text(),'guard-check'),
 cell('markdown',"""The filter misses a paraphrased commitment and blocks an explicit promise to respect the customer's choice. Keep training and display on hold. In week one, have two reviewers label unseen same-history pairs independently. Keep disagreements out of training until adjudication. In week two, repeat the check on fresh examples with refusals, negations, permitted follow-ups and indirect commitments. Any critical violation stops progression. Measure false blocks separately.

**Experiment disclosure.** OpenAI Codex helped design and run this additional check. The original analysis and its separate tools disclosure are described in the accompanying memo.
""",'guard-limits')]
env={}
for i,c in enumerate(n['cells'],1):
    if c['cell_type']!='code':continue
    if i in (18,26):
        env['display']=lambda img: images.append(img.data)
    images=[]
    out=io.StringIO()
    with contextlib.redirect_stdout(out):
        exec(compile(''.join(c['source']),f'C{i:02}','exec'),env)
    if i<=32:
        assert out.getvalue()==''.join(''.join(o['text']) for o in c['outputs'])
        if i in (18,26):
            data,=images
            assert data.startswith(b'\x89PNG')
            c['outputs']=[dict(output_type='display_data',metadata={},data={'image/png':base64.b64encode(data).decode()})]
    else:
        print(out.getvalue())
        c.update(execution_count=20,outputs=[dict(output_type='stream',name='stdout',text=out.getvalue().splitlines(True))])
dest=root/'Sales_Reply_Analysis_draft.ipynb'
dest.write_text(json.dumps(n,ensure_ascii=False,indent=1)+'\n')
print(sha(dest))
