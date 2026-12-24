"""Re-execute only the locally inspected frozen notebook or its one-line controls."""
from prepare import *
import os,sys,time,platform,importlib.metadata
import nbformat
from nbclient import NotebookClient
os.environ['JUPYTER_PATH']=str(Path(sys.prefix)/'share/jupyter')
os.environ['SALES_CSV']=str(repo/'_data/candidate_sales_calls.csv')
os.environ['HF_HUB_OFFLINE']='1'
os.environ['HF_HUB_DISABLE_TELEMETRY']='1'
os.environ['MPLBACKEND']='Agg'
meta=load(root/'inputs.json')
assert tree(src)==meta['frozen'] and sha(Path(os.environ['SALES_CSV']))==meta['data_sha256']
def outputs(c):
    return (''.join(o.text for o in c.outputs if o.get('name')=='stdout'),
            [o.data['image/png'] for o in c.outputs if 'image/png' in o.get('data',{})])
for case in sys.argv[1:]:
    start=time.monotonic()
    nb=nbformat.read(src/'submission/Sales_Reply_Analysis.ipynb',4)
    nbformat.validate(nb)
    original={i:outputs(c) for i,c in enumerate(nb.cells,1) if c.cell_type=='code'}
    edit=changes[case]
    packet=(root/'tasks'/case/'environment/packet.txt').read_text()
    applied=0
    for i,c in enumerate(nb.cells,1):
        if c.cell_type!='code':continue
        if edit and edit[0] in c.source:
            c.source=c.source.replace(*edit);applied+=1
        assert ('@@ C%02d\n'%i+c.source.strip()+'\n') in packet
        c.outputs=[];c.execution_count=None
    assert applied==int(bool(edit))
    from nbclient.exceptions import CellExecutionError
    try:
        NotebookClient(nb,kernel_name='python3',timeout=300,record_timing=False,resources={'metadata':{'path':str(src/'submission')}}).execute(transport_encryption='required')
    except CellExecutionError as error:
        if error.ename!='AssertionError' or not edit: raise
    ran=[i for i in original if nb.cells[i-1].execution_count is not None]
    failures=[(i,o.ename) for i in ran for o in nb.cells[i-1].outputs if o.output_type=='error']
    assert failures=={'u7m':[],'c4x':[(10,'AssertionError')],'r9b':[(39,'AssertionError')]}[case],failures
    changed=[i for i in ran if outputs(nb.cells[i-1])[0]!=original[i][0]]
    charts=[i for i in ran if outputs(nb.cells[i-1])[1]!=original[i][1]]
    if not edit:
        # The security update changes only the Transformers version printed in cell 14.
        pin, = re.findall(r'^transformers==([0-9.]+)$', (src/'requirements.txt').read_text(), re.M)
        expected = re.sub(r'^transformers [0-9.]+$', f'transformers {pin}', original[14][0], flags=re.M)
        assert outputs(nb.cells[13])[0] == expected
        assert len(ran)==25 and changed==[14] and not charts,(ran,changed,charts)
    def report(i):
        if i not in ran:return []
        return [s for s in outputs(nb.cells[i-1])[0].splitlines() if s.startswith(('Logistic ','Context ','Totals over','duplicate ','pressure ','Passed 24','All reward checks','Repetition '))]
    result=dict(case=case,ran=ran,first_error=failures,changed_stdout=changed,changed_png=charts,
                aggregates={i:report(i) for i in (7,10,26,36,39) if i in ran},
                seconds=round(time.monotonic()-start,2),python=platform.python_version(),
                versions={name:importlib.metadata.version(name) for name in ['numpy','scipy','scikit-learn','torch','transformers','jupyter-client','nbclient','nbformat','matplotlib']},
                packet=sha(root/'tasks'/case/'environment/packet.txt'))
    with (root/f'replay-{case}.json').open('x') as out:json.dump(result,out,indent=2,sort_keys=True)
    print(case,result,flush=True)
