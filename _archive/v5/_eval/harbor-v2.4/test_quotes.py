"""Regression tests on the original evidence. Never rewrite a saved ballot."""
import json, re, runpy, unittest
from pathlib import Path

root=Path(__file__).resolve().parent
def check_case(task, criterion=None, **fields):
    judge=runpy.run_path(str(task/'tests/judge.py'))['validate']
    ballot=json.loads((task/'solution/ballot.json').read_text())
    if criterion:
        ballot['criteria'][criterion].update(fields)
    packet=(task/'environment/packet.txt').read_text()
    rubric=json.loads((task/'environment/rubric.json').read_text())
    return judge(json.dumps(ballot),packet,rubric)

class Quotes(unittest.TestCase):
    def setUp(self):
        self.task=root/'bridge/p3z'
        self.sections=dict(re.findall(r'^@@ (\w+)\n(.*?)(?=^@@ |\Z)',
                            (self.task/'environment/packet.txt').read_text(),re.M|re.S))

    def test_old_failure_reproduced(self):
        for k in ('p3z','j6d'):
            with self.assertRaisesRegex(ValueError,'^plan quote$'):
                check_case(root.parent/'harbor-v2.3/tasks'/k)

    def test_all_originals(self):
        for k in ('p3z','j6d','q8m'):
            with self.subTest(case=k):
                check_case(root/'bridge'/k)

    def test_wrapped_brief(self):
        check_case(self.task,'plan',ref='B1',quote='a business and pitches a spend-management platform.')

    def test_exact_quote_outside_pdf(self):
        check_case(self.task,'plan',ref='C20',quote='return (observed-base).numpy()')

    def test_wrong_sum(self):
        with self.assertRaisesRegex(ValueError,'^total$'):
            check_case(self.task,'signals',mark=2)

    def test_rejections(self):
        s=self.sections
        for label,ref,quote in [
            ('wrong page','P2','I would keep this reward offline until it passes tests'),
            ('cross page','P1',s['P1'].strip()[-25:]+' '+s['P2'].strip()[:25]),
            ('new wording','P1','I would keep this score offline until it passes tests'),
            ('multiline','P1','offline until it passes\ntests for repetition'),
            ('trailing newline','C20','return (observed-base).numpy()\n'),
            ('reversed code','C20','return (base-observed).numpy()'),
            ('extra space','P1','offline until it passes  tests for repetition'),
            ('wrong punctuation','P1','tests for repetition and sales pressure!'),
            *[(k,k,s[k].splitlines()[0][-28:]+' '+s[k].splitlines()[1][:28]) for k in ('C20','O02','R')]]:
            with self.subTest(label=label),self.assertRaisesRegex(ValueError,'^plan quote$'):
                self.assertTrue(12<=len(quote)<=155)
                check_case(self.task,'plan',ref=ref,quote=quote)

if __name__=='__main__':
    unittest.main()
