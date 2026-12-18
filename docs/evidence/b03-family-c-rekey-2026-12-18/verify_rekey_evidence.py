"""Independent deterministic consistency check of the native JSONL records."""
import collections, json, pathlib
ROOT=pathlib.Path(__file__).parent
load=lambda f:[json.loads(l) for l in (ROOT/f).read_text().splitlines()]
w=load('rekey_windows.jsonl');r=load('rekey_restore.jsonl')
assert len(w)==236 and len(r)==184
names=('05007038','05293148AA')
for name in names:
 a=[x for x in w if x['rom']==name]; b=[x for x in r if x['rom']==name]
 wc=[x for x in a if x['kind']=='case'];rc=[x for x in b if x['kind']=='case']
 assert len(wc)==116 and len(rc)==89 and len({x['case'] for x in wc})==116
 assert set(x['fail_at'] for x in rc)==set(range(-1,88))
 assert collections.Counter(x['end'] for x in wc)=={0x7762:32,0x739a:83,0x7736:1}
 for x in wc:
  label=x['case'];v=x['visits'];ev=x.get('hits',[])
  if label.startswith('early-cancel'):
   n=int(label.split('-')[-1]);assert v['07646']==n and x['end']==0x7762 and '06a00' not in v
   assert ev[0][:3]==[0x7646,n,False]
  elif label.startswith('power-hold'):
   n=int(label.split('-')[-1]);assert v['0a390']==n and v['07746']==64
  elif label.startswith('wait-rekey'):
   n=int(label.split('-')[-1]);assert v['0773a']==n and v['07746']==64
  elif label.startswith('debounce-bounce'):
   n=int(label.split('-')[-1]);assert v['07746']==n+64 and v['0773a']==3
   assert [e[:3] for e in ev]==[[0x7746,n,True],[0x773a,3,False]]
  elif label=='after-final-poll':
   assert v['07746']==64 and '0773a' not in v
  elif label=='persistent-off-256':
   assert x['polls']==256 and x['steps']==1536
  else:raise AssertionError(label)
  if x['end']==0x739a:assert v['06a00']==v['06a60']==1 and x['marker']==0x4ab5
 table=b[0]['table'];assert len(table)==88
 for x in rc:
  n=x['fail_at'];k=88 if n==-1 else n
  assert x['attempted']==[u for u,v in table[:88 if n==-1 else n+1]]
  assert x['committed']==[[v,(u*37+0x29)&255] for u,v in table[:k]]
  assert x['restore_stop']==(0x1ec9c if n==-1 else 0x1ecc0)
  assert x['first_main']==0x739a and x['marker']==0x4ab5
 cold=[x for x in b if x['kind']=='cold_blocked'];assert len(cold)==1 and cold[0]['pc']==0x6df2
 assert cold[0]['accepted_marker']==0x4ab6 and cold[0]['instruction_bytes'].startswith('277128e9')
 assert cold[0]['status']=='BLOCKED'
 assert a[-1]['native_suffix_steps']==sum(x['steps'] for x in wc)
 assert b[-1]['warm_suffix_steps']==sum(x['suffix_steps'] for x in rc)
 print(name,'116 window records + 89 restore records, cold blocker, domains and summaries verified')
# Compare cross-ROM outcomes independent of execution-count differences.
for data,kind,key,ignore in [(w,'case','case',{'rom','steps','hits'}),(r,'case','fail_at',{'rom','restore_steps','suffix_steps'})]:
 d=[{x[key]:{k:v for k,v in x.items() if k not in ignore} for x in data if x['rom']==n and x['kind']==kind} for n in names]
 assert d[0]==d[1]
print('All cross-ROM functional outcome records match (timing and ROM ID omitted).')
g=load('g05_restore_candidate.jsonl')
assert len(g)==364
for name in names:
 old={x['fail_at']:x for x in r if x['rom']==name and x['kind']=='case'}
 for mode in ('warm','cold'):
  block=[x for x in g if x['rom']==name and x['mode']==mode]
  assert len(block)==91 and block[0]['kind']=='prefix'
  assert (block[0]['lded'] is not None)==(mode=='cold')
  if mode=='cold':
   l=block[0]['lded'];assert l['pc']==0x6df2 and l['opcode']=='277128e9' and l['address']==0x28e9
  cases=[x for x in block if x['kind']=='case'];assert set(x['fail_at'] for x in cases)==set(range(-1,88))
  for x in cases:
   y=old[x['fail_at']]
   if mode=='warm':assert {k:v for k,v in x.items() if k!='mode'}==y
   else:
    assert x['marker']==0x4ab6
    for k in ('attempted','committed','restore_stop','first_main','restore_steps'):
     assert x[k]==y[k],(name,x['fail_at'],k)
  assert block[-1]['status']=='CANDIDATE_PASS' and block[-1]['suffix_steps']==sum(x['suffix_steps'] for x in cases)
  print(name,mode,'89 G05 candidate records verified; warm exact, cold functional')
print('Candidate pass: 178 warm replay + 178 cold new path cases.')
