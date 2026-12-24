from prepare import *
record=json.loads((root/'manifest.json').read_text())
print(record['calibration'])
order={'z6v':'Current revision','e3g':'Summary consent omitted','q8s':'First candidate wins ties'}
rows=[]
for k,label in order.items():
    job='tasks-'+k
    d=record['reports'][job]
    t=f"jobs/{job}/{d['trial_name']}"
    j=d['job_id']
    assert d['verifier_result']['rewards']=={'reward':1.0}
    rows.append(f"| [{label}](tasks/{k}/environment/packet.txt) | [{d['total']}/28](tasks/{k}/solution/ballot.json) | [1.0]({t}/verifier/review.json) | [Task](tasks/{k}/task.toml) · [{j}](jobs/{job}/result.json) · [Trial]({t}/result.json) · [Log]({t}/trial.log) | {d['seconds']:.1f} s |")
text=(root/'review.template').read_text().replace('TABLE_ROWS','\n'.join(rows))
for link in re.findall(r'\]\(([^)]+)\)',text):assert (root/link).exists(),link
(root/'Review.md').write_text(text)
print('Verified',len(rows),'rows and all review links.')
