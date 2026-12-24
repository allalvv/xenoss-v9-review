from pathlib import Path
for f in 'prepare.py run.sh verify.py report.py test_contract.py audit.py check_controls.py'.split():
 p=Path(f)
 s=(Path('../harbor-v2.5-r10')/f).read_text()
 for k,v in [('f2w','c4n'),('v6j','w9b'),('a9c','k3v'),('harbor-v2.5-r9/','harbor-v2.5-r10/')]:s=s.replace(k,v)
 if f=='prepare.py':
    s=s.replace("cases={'tasks':", """coord=("shared = list(coordinated_deliveries(s))","shared = []")
cases={'tasks':""").replace("'k3v':tie}}","'k3v':tie,'g7p':coord}}")
 if f=='report.py':s=s.replace("'k3v':'First candidate wins ties'}", "'k3v':'First candidate wins ties','g7p':'Shared verb check disabled'}")
 if f=='run.sh':s=s.replace("tasks c4n w9b k3v","tasks c4n w9b k3v g7p")
 if f=='verify.py':
    s=s.replace("        'selection_tie':target", """        'shared_verb':target('g7p','gaming','C39','shared = []'),
        'selection_tie':target""").replace("'k3v':(39,46)}","'k3v':(39,46),'g7p':(39,46)}")
    s=s.replace("    assert '108 overlapping", """    assert 'Coordinated documents:' in replay[-1][2]
    assert (root/'joint_audit.txt').read_text().endswith('Total misses 0\\n')
    assert '108 overlapping""").replace("'overlap.txt','coordinated.txt'", "'overlap.txt','coordinated.txt','joint_audit.txt'")
 if f=='check_controls.py':s=s.replace('seven exact','eight exact')
 if f=='audit.py':
    s=s.replace("l.startswith('108 overlapping consent')","l.startswith('Coordinated documents:')").replace('from r9. Added overlapping permission checks.', 'from r10. Added coordinated document checks.')
    s+="""
assert all(a!=b for a,b in zip(pages(root/'before'/package[-1]),pages(src/package[-1])))
print('Both memo pages updated.')
"""
 p.write_text(s)

