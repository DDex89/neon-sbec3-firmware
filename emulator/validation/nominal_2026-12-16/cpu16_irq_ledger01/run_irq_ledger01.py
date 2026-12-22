"""Accepted maskable IRQ host seam, not recognition or physical timing."""
import hashlib,itertools,json,sys
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parent
pins={'core/cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085','core/cpu16sim.py':'f5c4cfb51094d65720a95ce361888025dac3b65c','core/cpu16frames.py':'eb61ab99665496de6c06d94efd42b32c1cb49e58','core/cpu16_isa.json':'63f0b9ba88564ec65ea8768e58d8545180a14047','dependencies/mmio_routing.py':'355562da3a1812c59b210fb2a0957e6a22c1f31c','dependencies/mmio_integration.py':'8ca747bd85f17f76391676e123d870cd4e3ec42c','dependencies/mmio_fault.py':'9bd40fb4a0faff6510f0cc724212eb9588fde89f','dependencies/run_mmio_clock_binding.py':'457cfc8db819ba7f3fe641c8a86a60d50a049136'}
for n,h in pins.items():
 b=(root/n).read_bytes()
 if hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest()!=h:raise ValueError(n)
sys.path[:0]=[str(root/'core'),str(root/'dependencies')]
from cpu16 import decode
from cpu16frames import RawFrameCPU
from mmio_routing import Region,Kind,AddressMap,RouteError
from mmio_integration import RoutedDataMixin,RegisterFixture
from mmio_fault import FaultSession
import run_mmio_clock_binding as ledger
ledger.DUR={'274C':2,'37FE':10,'2777':12}
counts=Counter()
def ck(ok,msg):
 if not ok:raise AssertionError(msg)
 counts['assertions']+=1
class Routed(RoutedDataMixin,RawFrameCPU):pass
class Device(RegisterFixture):
 def __init__(self,value,mode):super().__init__([value]);self.mode=mode
 def read(self,o,w):
  v=super().read(o,w)
  if self.mode=='read_fault':self.data[0]^=1;raise RouteError('device_fault')
  return v
 def write(self,o,w,v):
  super().write(o,w,v)
  if self.mode=='write_fault':raise RouteError('device_fault')
for mode,stackfault,period,seed,level in itertools.product(('ok','route','read_fault','write_fault'),(False,True),(2,5),(0,253),(1,6)):
 c=Routed(bytes.fromhex('274c37fe40004010274c'));c.mem[0x3000:0x3004]=bytes.fromhex('274c2777');c.set20('S',0x9000);c.set_ccr(0)
 src=Device(0x80,mode);dst=Device(0x33,mode);one=frozenset({1});two=frozenset({2});none=frozenset()
 c.bind_data_bus(AddressMap((Region('src',0x4000,0x4001,Kind.MMIO,one,none,False),Region('dst',0x4010,0x4011,Kind.MMIO,one,none if mode=='route' else one,False),Region('stack_low',0x8ffe,0x9000,Kind.RAM,two,none if stackfault else two,True),Region('stack_high',0x9000,0x9002,Kind.RAM,two,two,True))),{'src':src,'dst':dst})
 counter=RegisterFixture([seed]);old=ledger.Ledger(c,FaultSession(c),decode,counter,period);active=old;absolute=0
 def step(which):
  if which is not active:raise ValueError('closed session')
  return which.dispatch(True)
 def snapshot():return (c.steps,c.pc,c.sp,c.ccr(),bytes(c.mem[0x8ffe:0x9002]),bytes(src.data),bytes(dst.data),bytes(counter.data),list(c.data_bus.trace),old.known,old.coordinate,old.completed,list(old.events),dict(old.session.totals))
 def deny(f):
  before=snapshot()
  try:f()
  except ValueError:pass
  else:raise AssertionError('unexpected admission')
  ck(snapshot()==before,'rejection mutation');counts['denials']+=1
 def irq():
  global active,absolute
  if active is not old or old.session.latched or old.coordinate is None or old.session.boundary()!=old.session.expected:raise ValueError('unqualified boundary')
  active=None;absolute=None
  c.enter_accepted_irq(0x3000,level)
 ck(step(old)['outcome']=='completed','prefix');r=step(old);ok=mode=='ok';ck(r['outcome']==('completed' if ok else 'access_fault'),'move')
 ck((old.known,old.coordinate,old.completed)==((12,12,2) if ok else (2,None,1)),'old ledger')
 before=old.known;trace=len(c.data_bus.trace);device=bytes(counter.data);steps=c.steps;old_ccr=c.ccr()
 if not ok:
  absolute=None
  deny(irq);ck(step(old)['outcome']=='latched_denial','latched');counts['mmio_faults']+=1
  ck(len(c.data_bus.trace)==trace and bytes(counter.data)==device,'no IRQ effects');ck(absolute is None and c.sp==0x9000,'fault boundary')
 else:
  archived=json.dumps(old.rows,sort_keys=True);oldtot=dict(old.session.totals);old_events=list(old.events)
  try:irq()
  except RouteError as e:
   ck(stackfault and e.code=='permission_or_width','entry fault');counts['entry_faults']+=1
   ck(c.pc==8 and c.sp==0x8ffe and bytes(c.mem[0x9000:0x9002])==b'\x00\x0e','partial frame')
   ck(len(c.data_bus.trace)==trace+1 and c.steps==steps and bytes(counter.data)==device,'entry prefix');deny(irq);deny(lambda:step(old))
  else:
   ck(not stackfault and c.pc==0x3000 and c.sp==0x8ffc and (c.ccr()>>5)&7==level,'entry')
   ck([x['address'] for x in c.data_bus.trace[trace:]]==[0x9000,0x8ffe],'frame trace');counts['entries']+=1
   deny(irq);deny(lambda:step(old));ck(c.steps==steps,'entry not retirement')
   ck(bytes(counter.data)==device,'no inferred entry events');local=ledger.Ledger(c,FaultSession(c),decode,counter,period);active=local
   for mnemonic,subtotal,pc in [('NOP',2,0x3002),('RTI',14,8),('NOP',16,10)]:
    x=step(local);ck(x['outcome']=='completed' and c.ins.mn==mnemonic and c.pc==pc,'handler/return step');ck(local.known==subtotal,'local subtotal');ck(all(a['nominalAccessClt'] is None for a in x['accesses']),'unknown phases')
   ck(c.sp==0x9000 and c.ccr()==old_ccr,'return state');ck(local.events==list(range(period,17,period)),'local events');ck(counter.data[0]==(device[0]+16//period)&255,'local counter');counts['post_entry_completed']+=local.completed
  ck(absolute is None,'absolute unknown');ck(old.known==before and old.rows and json.dumps(old.rows,sort_keys=True)==archived and old.session.totals==oldtot and old.events==old_events,'sealed history')
 counts['scenarios']+=1;counts['pre_entry_completed']+=old.completed
print(json.dumps({'status':'PASS','counts':dict(counts),'physicalClt':None,'observedClt':None,'newISAForms':0},sort_keys=True))
