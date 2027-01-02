"""Independent verification of recorded domains, expected outcomes and hashes."""
import collections,hashlib,itertools,json,pathlib
ROOT=pathlib.Path(__file__).parent
def load(f):return [json.loads(l) for l in (ROOT/f).read_text().splitlines()]
C=load('composition.jsonl');P=load('pending.jsonl');S=load('sibling.jsonl');R=load('sibling_restore.jsonl')
assert len(C)==2280 and len(P)==140 and len(S)==996 and len(R)==427
names=['05007038','05293148AA']; siblings=['05269833AH','05269833AI','05293190AC','05032017AA']
fails=(-1,0,2,44,87);vals=(0x1234,0x9c3f,0x9c40,0xffff)
modes=('ok','enable','program','busy_retry','busy_stuck','mismatch','read_timeout')
pattern=bytes((a*37+0x29)&255 for a in range(512))
summaries=[]
groups={}
for name,cold,fail in itertools.product(names,(False,True),fails):
 key=(name,cold,fail);a=[x for x in C if (x['rom'],x['cold'],x['restore_fail'])==key]
 b=[x for x in P if (x['rom'],x['cold'],x['restore_fail'])==key]
 cases=[x for x in a if x['kind']=='case']
 assert len(a)==114 and len(cases)==112 and len(b)==7
 assert set((x['slot'],x['value'],x['mode']) for x in cases)==set(itertools.product(range(4),vals,modes))
 for x in cases:
  slot,value,mode=x['slot'],x['value'],x['mode']
  first=mode not in ('enable','program');failure=mode not in ('ok','busy_retry')
  a1=0xc4+2*slot;a2=0xc4+2*((slot+1)%4);v2=value^65535
  expected=bytearray(pattern);programs=[]
  if first:expected[a1:a1+2]=value.to_bytes(2,'big');programs.append([a1,f'{value:04x}'])
  expected[a2:a2+2]=v2.to_bytes(2,'big');programs.append([a2,f'{v2:04x}'])
  assert x['first_failed']==failure and x['first_programmed']==first
  assert x['programs']==programs and x['eeprom_sha256']==hashlib.sha256(expected).hexdigest()
  assert x['next_slot']==(slot+1)%4 and x['next_value']==v2
  t=x['trace'];assert x['steps']==sum(row[-1] for row in t)
  assert t[0][:4]==t[1][:4]==[0x7df8,a1,value,0xc0]
  assert t[-1][0]==0x1ebe0 and t[-1][1]==65535 and t[-1][3]==0
  assert t[-1][5]==(0x3100 if failure else 0) and t[-1][6]==(0x100 if failure else 0)
 assert a[-1]['cases']==112 and a[-1]['first_failed']==80 and a[-1]['second_success']==112
 assert a[-1]['native_suffix_steps']==sum(x['steps'] for x in cases)
 assert {x['mode'] for x in b if x['kind']=='pending'}=={'free','second','full','age'}
 assert {x['clear'] for x in b if x['kind']=='split'}=={False,True}
 for x in b:
  if x['kind']=='pending':
   assert len(x['trace'])==12 and x['recovered']
   assert [y[3] for y in x['trace']]==[x['mode'] in ('free','second') and i>=8 for i in range(12)]
  if x['kind']=='split':
   assert x['programs']==[[0x97,'4a'],[0xc4,'1234'] if x['clear'] else [0xc5,'3434']]
 groups[key]={(x['slot'],x['value'],x['mode']):(x['programs'],x['first_failed'],x['eeprom_sha256']) for x in cases}
 summaries.append(a[-1])
assert all(v==next(iter(groups.values())) for v in groups.values())
print('C: 2240 two-request compositions, 120 supplementary cases; all 20 preconditions cross-match')
ss=[];rs=[]
for name in siblings:
 a=[x for x in S if x['rom']==name];b=[x for x in R if x['rom']==name]
 su=a[-1];ru=b[-1];ss.append(su);rs.append({k:v for k,v in ru.items() if k!='table'})
 markers=[x for x in a if x['kind']=='marker'];admission=[x for x in a if x['kind']=='admission-ref'];gates=[x for x in a if x['kind']=='gate']
 assert len(markers)==238 and len({(x['pattern'],x['mask']) for x in markers})==238
 assert all(x['checksum']==x['sum']&65535 and x['marker']==(0x4ab6 if x['mask'] else 0x4ab5) for x in markers)
 assert set(x['ref'] for x in admission)=={0,3,4,255}
 for x in admission:
  ref=x['ref'];h=hashlib.sha256();hist=collections.Counter()
  for delay,key in itertools.product(range(256),(False,True)):
   c=delay or (20 if ref<4 else 8);yes=key and c==1
   stop=su['admission'] if yes else su['return_pc'];want=0 if not key else delay if yes else c-1
   steps=(4 if name==siblings[0] else 2) if not key else 5 if yes else (11 if ref<4 else 12) if not delay else 7
   h.update(f'{delay},{ref},{int(key)},{stop},{want},{steps}\n'.encode());hist[steps]+=1
  assert h.hexdigest()==x['row_sha256'] and dict(hist)=={int(k):v for k,v in x['step_hist'].items()}
 assert len(gates)==(0 if name==siblings[0] else 8)
 for x in gates:
  blocked=x['negative'] and x['busy'] and x['release_after_polls']==0
  assert x['blocked']==blocked and x['endpoint']==(su['admission'] if blocked else su['post_gate'])
  assert x['visits']==(33 if blocked else x['release_after_polls']+1)
 table=ru['table'];n=len(table);cases=[x for x in b if x['kind']=='restore']
 assert n==dict(zip(siblings,(101,102,105,103)))[name]
 assert len(cases)==n+3 and set(x['fail'] for x in cases)=={-1,*range(n),'all','busy'}
 for x in cases:
  f=x['fail'];expected=bytes((u>>8) if f=='busy' else 0 if f=='all' or f==i else pattern[u] for i,(u,v) in enumerate(table))
  assert x['mapped_sha256']==hashlib.sha256(expected).hexdigest()
  assert x['writes']==n and x['requests']==(0 if f=='busy' else n)
  assert bool(x['hwerror']&2)==(f not in (-1,'busy'))
  assert bool(x['system_flags']&0x20)==(f in ('all','busy',n-1))
 assert ru['steps']==sum(x['steps'] for x in cases)
 print(name,'238 marker, 2048 admission,',len(gates),'gate,',n+3,'restore cases verified')
summary=dict(status='SCOPED_PASS',family_c=dict(cases=2240,first_failed=1600,second_success=2240,supplementary=120,
       pending_cases=80,split_cases=40,native_suffix_steps=sum(x['native_suffix_steps'] for x in summaries),
       supplement_steps=sum(x['steps'] for x in P if x['kind']!='summary'),groups=summaries),
     siblings=dict(cases=sum(x['marker_cases']+x['admission_cases']+x['gate_cases'] for x in ss),
                   restore_cases=sum(x['cases'] for x in rs),admission=ss,restore=rs),
     log_sha256={f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest() for f in ('composition.jsonl','pending.jsonl','sibling.jsonl','sibling_restore.jsonl')})
(ROOT/'summary.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
print('PASS: all records and independent oracles verified.')
