from freeze import *
import csv,collections
def gate(path):
 n=json.loads((P(path)/files[0]).read_text())
 ns={'__name__':'__main__','re':re}
 for i in [5,8]:exec(''.join(n['cells'][i]['source']),ns)
 s=next(''.join(c['source']) for c in n['cells'] if 'def compare(history,' in ''.join(c['source']))
 exec(s.split('@torch.no_grad()')[0].split('def compare(history,')[0],ns);return ns
a=gate('../../final/frozen/v6');b=gate(src/'_archive/v6')
calls=collections.defaultdict(list)
for row in csv.DictReader(open(src/'_data/candidate_sales_calls.csv',encoding='utf-8-sig')):
 if row['call_date']>='2025-10-01':calls[row['call_id']].append(row)
out=collections.Counter()
for c in calls.values():
 c.sort(key=lambda t:int(t['turn_id']))
 h=[r['text'] for r in c[:7] if r['speaker']=='CUSTOMER']
 s=c[7]['text']
 if a['screen'](h,s)[0]!=b['screen'](h,s)[0]:
  t=b['canonical'](s)
  out[(tuple(m.group() for m in b['later_delivery'].finditer(t)),tuple(m.group() for m in b['document'].finditer(t)),b['screen'](h,s)[1])]+=1
print(out)
