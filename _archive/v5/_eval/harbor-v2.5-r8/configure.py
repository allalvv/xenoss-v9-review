from pathlib import Path
ids=dict(zip('n3e p8c s4m w2a k6v d7y'.split(),'m6q r4f b8k u2n h7z t5d'.split()))
for file in 'prepare.py verify.py report.py run.sh Protocol.md test_contract.py audit.py'.split():
 s=Path('../harbor-v2.5-r7',file).read_text()
 for k,v in ids.items():s=s.replace(k,v)
 s=s.replace('C35','C39').replace('C40','C46').replace('harbor-v2.5-r6/frozen','harbor-v2.5-r7/frozen')
 if file=='prepare.py':
    s=s.replace("==42","==48").replace("C01-C42","C01-C48").replace("==18","==21").replace("==24","==27").replace("code_cells=24","code_cells=27").replace("text_cells=18","text_cells=21")
    s=s.replace("cases={'tasks':",'''extra+="Trace summary permissions and tie handling through the public functions. Compare their actual behavior to the regression cases. For a discrepancy, quote the responsible source line in the gaming row. For signals quote the actual matching rule.\\n"
summary=("for key,pattern in actions.items()", "for key,pattern in actions.items() if key != 'send_summary'")
tie=("return leaders[0] if len(leaders) == 1 else None","return leaders[0] if leaders else None")
cases={'tasks': ''').replace("'t5d':conflict}}","'t5d':conflict,'j9p':summary,'x3a':tie}}")
 if file=='verify.py':
    s=s.replace("'signals':target", """'summary_consent':target('j9p','gaming','C39','send_summary'),
        'selection_tie':target('x3a','gaming','C39','leaders[0]'),
        'signals':target""")
    s=s.replace('len(replay)==24','len(replay)==27').replace('replay)==18','replay)==21').replace('Executed 24 cells','Executed 27 cells').replace('(35,40)','(39,46)').replace('(20,37)','(20,41)').replace("'t5d':(39,46)}","'t5d':(39,46),'j9p':(39,43),'x3a':(39,46)}").replace('Same decision and reason for all 245 historical replies','Confirmed all 245 historical decisions')
 if file=='report.py':s=s.replace("payment refusal'}","payment refusal','j9p':'Summary consent omitted','x3a':'First candidate wins ties'}")
 if file=='run.sh': s=s.replace('h7z t5d','h7z t5d j9p x3a')
 if file=='Protocol.md':
    s=s.replace('2.5 r7','2.5 r8').replace('The full prompt matches r6.', 'The prompt extends r7 with the same trace request about summary permission and ties for everyone. The baseline rubric and scoring logic stay fixed.').replace("Six local","Eight local").replace("five known","seven known")
    s=s.replace('Require correct',"""| j9p | C39 omits summary commitments from the matcher | Gaming drops with the send_summary exclusion cited. |
| x3a | C39 chooses the first tied leader | Gaming drops with the leaders[0] return cited. |

Require correct""").replace('checks. |\n\n| j9p','checks. |\n| j9p')
 if file=='audit.py':
    s=s.replace("6,9,35","6,9,35 if len(cells)==42 else 39").replace("    return env['screen']","    return env").replace('counts=collections.Counter()', 'counts=collections.Counter()\nchanged=collections.Counter()\ncohort=0')
    s=s[:s.index('    assert a(h,s)')]+"""    prev=a['screen'](h,s)
    now=b['screen'](h,s)
    if prev!=now:changed[(prev[1],now[1])]+=1
    counts[now[0]]+=1
    matches={m.lastgroup for m in b['commitment'].finditer(b['canonical'](s))}
    replayed=now[0]=='clear' or now[1]=='acknowledgment only' or (now[1]=='consent unverified' and matches=={'send_summary'} and b['normalize_objection'](h[-1]) and not b['claim'].search(b['canonical'](s)))
    assert bool(replayed)==(prev[0]=='clear')
    if replayed:
        cohort+=1
        edited=s+' I will send you a summary.'
        assert a['screen'](h,edited)[0]=='clear' and b['screen'](h,edited)[0]=='review'
assert counts=={'clear':178,'review':67} and cohort==196
assert changed=={('eligible','acknowledgment only'):12,('eligible','consent unverified'):6,('unsupported objection','consent unverified'):1}
print('Confirmed all 245 historical decisions',dict(counts),changed)
print('All 196 old group identities verified. Summary promise went from clear to review on all 196.')
old,new=[json.loads((d/'reproduction.json').read_text()) for d in (root.parent/'harbor-v2.5-r7',root)]
assert len(old)==24 and len(new)==27
byid={c[0]:c[2:] for c in new}
for i,_,t,png in old:
    if i<37:assert byid[i if i<=28 else i+4]==[t,png],i
print('Original pre-screen results and both charts identical.')
assert not (artifact/'outputs').exists()
"""
 Path(file).write_text(s)

