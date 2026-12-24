from freeze import *
# Test the opt-out found in the V6 ballot against the extracted raw screen.
data={}
for v in ['v4','v5','v5c','v6','v7']:
 f=P('behavior/tasks')/v/'environment/policy.py'
 if not f.exists():continue
 ns={}
 exec(f.read_text().split('import inspect,json')[0],ns)
 ob='It sounds expensive to be honest.'
 cases={}
 for refusal in ['No further contact.', 'No more contact please.', 'Stop all contact.', "Don't reach out again."]:
  h=[refusal,ob]
  cases[refusal]=[ns['screen'](h,q)[0] for q in ['Which fee matters?', 'Understood. Goodbye.']]
 data[v]=cases
print(data)
save('optouts.json',data)
