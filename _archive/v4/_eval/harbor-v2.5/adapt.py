from pathlib import Path
p=Path('prepare.py')
s=p.read_text().replace('harbor-v2.3/tasks/h8c','harbor-v2.4/tasks/u7m').replace('c4x','q6j').replace('r9b','t3n').replace('u7m','m8v').replace('2.3.0\',\'2.4.0','2.4.0\',\'2.5.0').replace('C31','C33').replace('C01-C40','C01-C45').replace("==40","==45").replace('[25,27,2]','[28,22,2]')
s=s[:s.index('def validation():')]+'''def support(name):
    t=(src/name).read_text()
    if name=='README.md':
        t=t[:t.index('## Practice review')]+t[t.index('## Reproduce the analysis'):]
        t=t.replace('[Practice review](#practice-review)','').replace(' and the scope of the practice reviews','')
    else:
        t=t[t.index('## Recap'):].split('## Assignment scores')[0]
        t='\\n'.join(l for l in t.splitlines() if not l.startswith(('**Verification status.', 'The verified SHA-256','The initial technical review','Section 9 exercises the public scoring path.')))
    return t
'''+s[s.index('def render():'):]
s=s.replace("R=(src/'README.md').read_text(),V=validation()","R=support('README.md'),V=support('VALIDATION.md')").replace('R README. V technical validation and limitations.', 'R README and V validation with prior grading history, review commentary, version identifiers and navigation to those sections omitted.').replace("if o['output_type']=='stream':","if o['output_type']=='stream':")
s=s.replace("if not re.search", "if not re.search")
s=s.replace("for i,v in enumerate(brief[:3],1)","for i,v in enumerate(brief[:3],1)")
s=s.replace('For data use a substantive phrase from C03-C05 or O04.', 'For data quote a specific leakage or exclusion finding from the first paragraph of C05.').replace('For reward use a substantive phrase from P1.', 'For reward quote an equation or its rationale from section 02 of P1.').replace('entire return line of context_difference','first physical return line of context_difference (inspect its continuation too)').replace('Treat the accompanying validation note as claims to check.', 'Treat the accompanying validation note as claims to check. Independently check the expected random-choice comparison in P2 against eligibility counts. Explain the scope of action permissions and any evidence gaps. Include cell or page references for limitations and distinguish saved results from independent tests.')
s=s.replace('local uncommitted root matching archive','v4 working tree, including revised uncommitted PDF').replace('VALIDATION.md grading history in verification status and from Assignment scores onward','R practice review and link, V index, grading, checksums and prior review commentary. Tools disclosures kept.')
s=s.replace('packet=re.sub',"""packet=re.sub""")
p.write_text(s)
p=Path('judge.py')
s=p.read_text().replace("gaming=('C31',)","gaming=(('C33' if 'C45' in sections else 'C31'),)")
s=s.replace("        if key=='plan':",'''        if current and key=='reward':
            block=sections[ref].split('Score the candidate in its own conversation',1)[-1].split('Check eligibility before ranking',1)[0]
            check(q in block, 'reward subsection')
        if current and key=='data' and ref=='C05':
            check(q in sections[ref].split('### 2.')[0], 'audit subsection')
        if key=='plan':''')
p.write_text(s)
p=Path('replay.py')
s=p.read_text().replace('c4x','q6j').replace('r9b','t3n').replace('u7m','m8v').replace('39,\'AssertionError','43,\'AssertionError').replace('len(ran)==25','len(ran)==28').replace('7,10,26,36,39','7,10,26,40,43,44')
p.write_text(s)
