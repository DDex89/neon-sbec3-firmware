import hashlib,itertools,json,sys
from pathlib import Path
from collections import Counter
from dataclasses import replace
root=Path(__file__).resolve().parent
sys.path[:0]=[str(root/'core'),str(root/'dependencies')]
from cpu16 import decode
from cpu16frames import RawFrameCPU
from mmio_routing import Region,Kind,AddressMap,RouteError
from mmio_integration import RoutedDataMixin,RegisterFixture
import run_mmio_clock_binding as ledger
from hardened import Hardened as Coordinator,AdmissionError
ledger.DUR={'373A':4,'37FE':10,'274C':2,'2777':12}
counts=Counter()
def ck(ok,msg):
 if not ok:raise AssertionError(msg)
 counts['assertions']+=1
class Routed(RoutedDataMixin,RawFrameCPU):pass
class Device(RegisterFixture):
 def write(self,o,w,v):
  super().write(o,w,v)
  if self.fail:raise RouteError('device_fault')
def make(mode,stack,ip=7):
 c=Routed(b'');c.mem[0x1000:0x100c]=bytes.fromhex('373aff1f37fe40004010274c');c.mem[0x3000:0x3004]=bytes.fromhex('274c2777');c.mem[0x2000:0x2002]=bytes.fromhex('274c');c.mem[0:8]=bytes.fromhex('0000200092003456');c.jump(0x1000);c.set_ccr(ip<<5);c.set20('S',0x9000);c.mem[0x8ffe:0x9002]=b'\xa5'*4
 src=RegisterFixture([0x80]);dst=Device([0x33]);dst.fail=mode=='device';counter=RegisterFixture([253]);one=frozenset({1});two=frozenset({2});none=frozenset()
 c.bind_data_bus(AddressMap((Region('vectors',0,8,Kind.RAM,two,none,True),Region('src',0x4000,0x4001,Kind.MMIO,one,none,False),Region('dst',0x4010,0x4011,Kind.MMIO,one,none if mode=='route' else one,False),Region('low',0x8ffe,0x9000,Kind.RAM,two,none if stack=='second' else two,True),Region('high',0x9000,0x9002,Kind.RAM,two,none if stack=='first' else two,True))),{'src':src,'dst':dst})
 return Coordinator(c,lambda s:ledger.Ledger(c,s,decode,counter,2)),dst,counter
def fingerprint(x):
 c=x.cpu;return (c.pc,c.sp,c.ccr(),c.steps,bytes(c.mem[0x8ffe:0x9002]),list(c.data_bus.trace),x.m,x.n,x.revision,x.state,x.active,x.total)
def reject(x,fn,code):
 before=fingerprint(x)
 try:fn()
 except AdmissionError as e:ck(str(e)==code,('guard',str(e),code))
 else:raise AssertionError('accepted '+code)
 ck(fingerprint(x)==before,'denial mutation');counts['guard_'+code]+=1
def ready(x,seven):
 for v in (False,seven,seven):x.sample(0x40,v)
for mode,stack,seven,kind in itertools.product(('ok','route','device'),('none','first','second'),(False,True),('warm','por')):
 x,dst,counter=make(mode,stack);c=x.cpu;old=x.active
 ck(x.cycle(0x3000)==('step','completed'),'ANDP');ready(x,seven);ck(x.offer().level is None,'delay')
 ck(x.cycle(0x3000,False)==('step','denied') and x.m.completed==1,'no retirement')
 ck(x.cycle(0x3000)==('step','completed' if mode=='ok' else 'access_fault'),'move')
 if mode!='ok':
  ck(x.state=='fault' and x.total==1 and old.known==4 and old.coordinate is None,'fault');reject(x,lambda:x.cycle(0x3000),'closed');counts['mmio_faults']+=1
 else:
  ck(x.offer().level==(7 if seven else 6),'selection');o=x.offer();x.sample(0x40,seven);reject(x,lambda:x.accept(o,0x3000),'stale');o=x.offer();other,_,_=make('ok','none');reject(x,lambda:x.accept(other.offer(),0x3000),'foreign');reject(x,lambda:x.accept(o,0x3001),'handler');before=x.total;seed=counter.data[0]
  try:out=x.cycle(0x3000)
  except RouteError:
   ck(stack!='none' and x.state=='fault' and x.total==before,'entry failure');ck(bytes(c.mem[0x8ffe:0x9002])==(b'\xa5\xa5\x10\x10' if stack=='second' else b'\xa5'*4),'partial frame');counts['entry_faults']+=1
  else:
   ck(stack=='none' and out==('irq',7 if seven else 6),'scheduler entry');ck(x.total==before and counter.data[0]==seed and x.offer().level is None,'entry no retirement');reject(x,lambda:x.accept(x.offer(),0x3000),'empty');ck(x.cycle(0x3000)==('step','completed'),'NOP');ck(x.offer().level is None,'handler masked');ck(x.cycle(0x3000)==('step','completed') and c.pc==0x100a,'RTI');ck(x.offer().level==(7 if seven else 6),'held after RTI');ck(x.active.known==14 and x.active.completed==2,'handler ledger');counts['entries']+=1
 old_token=x.offer();archive=json.dumps(old.rows,sort_keys=True);frame=bytes(c.mem[0x8ffe:0x9002]);r=x.reset(kind);ck(r.phase=='ready' and x.active is not None and x.offer().level is None,'reset ready');ck(bytes(c.mem[0x8ffe:0x9002])==frame,'frame preserved');ready(x,True);ck(x.offer().level==7,'fresh IRQ7')
 if kind=='warm':
  reject(x,lambda:x.accept(old_token,0x3000),'epoch');ck(x.active.session.boundary()==x.active.session.expected and x.known==65535,'independent epoch guard');current=x.offer();reject(x,lambda:x.accept(replace(current,epoch=current.epoch-1),0x3000),'epoch');reject(x,lambda:x.accept(replace(current,owner=object()),0x3000),'foreign');x.sample(0,False);ck(x.cycle(0x3000)==('step','completed') and x.active.known==2,'warm resume');counts['warm']+=1
 else:
  ck(x.active.session.boundary()==x.active.session.expected and x.known==0x80ff,'independent mask guard');reject(x,lambda:x.accept(x.offer(),0x3000),'unknown_ccr');reject(x,lambda:x.cycle(0x3000),'unknown_ccr');counts['por']+=1
 ck(json.dumps(old.rows,sort_keys=True)==archive and x.absolute is None,'history');counts['scenarios']+=1;counts['completed']+=x.total
# Blocked vector reset must not expose an active ledger; following RESET may recover.
for address in (0,2,4,6):
 x,_,_=make('ok','none');c=x.cpu;old=x.active;original=c.data_bus.address_map
 rs=tuple(r for r in original.regions if r.name!='vectors');two=frozenset({2});none=frozenset()
 for a in range(0,8,2):
  if a!=address:rs+=(Region('v'+str(a),a,a+2,Kind.RAM,two,none,True),)
 c.data_bus.address_map=AddressMap(rs);r=x.reset('warm');ck(r.phase=='blocked' and x.active is None and len(r.words)==address//2,'blocked vector');reject(x,lambda:x.cycle(0x3000),'closed');c.data_bus.address_map=original;r=x.reset('warm');ck(r.phase=='ready' and x.active is not None and x.history==[old],'second reset');ck(x.cycle(0x3000)==('step','completed'),'recovered NOP');counts['vector_faults']+=1;counts['completed']+=x.total
# Boundary corruption is a sealing event rather than a side-effect-free rejection.
for kind in ('pc','ip'):
 x,_,_=make('ok','none');old=x.active
 if kind=='pc':x.cpu.pc+=2
 else:x.cpu.set_ccr(0)
 try:x.cycle(0x3000)
 except AdmissionError as e:ck(str(e)=='integrity' and x.state=='fault' and x.history==[old] and x.total==0,'boundary seal')
 else:raise AssertionError('external boundary admitted')
 counts['boundary_faults']+=1
print(json.dumps(dict(status='PASS',counts=dict(counts),newISAForms=0,observedClt=None,physicalClt=None),sort_keys=True))
