import itertools,json,sys
from collections import Counter
from dataclasses import replace
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path[:0]=[str(root/'core'),str(root/'dependencies')]
from cpu16 import decode
from cpu16frames import RawFrameCPU
from mmio_routing import Region,Kind,AddressMap
from mmio_integration import RoutedDataMixin,RegisterFixture
import run_mmio_clock_binding as ledger
from hardened import Hardened,AdmissionError,ReentryError
ledger.DUR={'37FE':10,'274C':2,'2777':12}
counts=Counter()
def ck(ok,msg):
 if not ok:raise AssertionError(msg)
 counts['assertions']+=1
class Routed(RoutedDataMixin,RawFrameCPU):pass
class Hook(RegisterFixture):
 def __init__(self,b):super().__init__(b);self.hook=None
 def read(self,o,w):
  v=super().read(o,w)
  if self.hook:self.hook()
  return v
 def write(self,o,w,v):
  super().write(o,w,v)
  if self.hook:self.hook()
def make(odd=None):
 c=Routed(b'');c.mem[0x1000:0x1008]=bytes.fromhex('37fe40004010274c');c.mem[0x3000:0x3004]=bytes.fromhex('274c2777');c.mem[0x2000:0x2002]=bytes.fromhex('274c');c.jump(0x1000);c.set20('S',0x9000);c.set_ccr(0)
 if odd=='pc':c.pc+=1
 if odd=='sp':c.sp+=1
 devices={'src':Hook([0x80]),'dst':Hook([0x33]),'stack':Hook([0xa5]*4),'vectors':Hook(bytes.fromhex('0000200092003456'))}
 one=frozenset({1});two=frozenset({2});none=frozenset()
 c.bind_data_bus(AddressMap((Region('vectors',0,8,Kind.MMIO,two,none,True),Region('src',0x4000,0x4001,Kind.MMIO,one,none,False),Region('dst',0x4010,0x4011,Kind.MMIO,one,one,False),Region('stack',0x8ffe,0x9002,Kind.MMIO,two,two,True))),devices)
 timer=RegisterFixture([253]);x=Hardened(c,lambda s:ledger.Ledger(c,s,decode,timer,2));return x,devices,timer
def ready(x):
 for s in (False,True,True):x.sample(0x40,s)
def fingerprint(x):return x._fingerprint()
for phase,action,swallow in itertools.product(('src','dst','stack','vectors'),('sample','offer','accept','cycle','reset'),(False,True)):
 x,d,t=make();c=x.cpu;old=x.active;calls=[]
 if phase=='stack':ready(x)
 token=x.offer()
 def callback():
  before=fingerprint(x);fn={'sample':lambda:x.sample(0,False),'offer':x.offer,'accept':lambda:x.accept(token,0x3000),'cycle':lambda:x.cycle(0x3000),'reset':lambda:x.reset('warm')}[action]
  try:fn()
  except ReentryError:
   ck(fingerprint(x)==before,'nested mutation');calls.append(action);counts['nested_denials']+=1
   if not swallow:raise
  else:raise AssertionError('nested admitted')
 d[phase].hook=callback
 if phase=='vectors' or phase=='stack':
  try:out=x.reset('warm') if phase=='vectors' else x.cycle(0x3000)
  except ReentryError:ck(not swallow and x.state=='fault' and x.active is None,'propagated entry/reset fault')
  else:ck(swallow and x.state=='running' and (out.phase=='ready' if phase=='vectors' else out==('irq',7)),'outer success')
 else:
  out=x.cycle(0x3000)
  ck(out==('step','completed' if swallow else 'internal_fault'),'outer step');ck(x.total==int(swallow) and old.completed==int(swallow),'retirement')
  ck(x.state==('running' if swallow else 'fault'),'step state')
 ck(len(calls)==(4 if phase=='vectors' and swallow else 2 if phase=='stack' and swallow else 1),'callback count')
 ck(not x._busy,'guard release');ck(x.total==(1 if phase in ('src','dst') and swallow else 0),'no extra retirement')
 if not swallow:ck(x.active is None and x.absolute is None,'sealed')
 d[phase].hook=None
 r=x.reset('warm');ck(r.phase=='ready' and x.state=='running','recovery');ck(x.cycle(0x3000)==('step','completed'),'recovered NOP');counts['callback_cases']+=1

def mutate(x,name):
 c=x.cpu;l=x.active
 if name=='pc':c.pc+=2
 elif name=='sp':c.sp-=2
 elif name=='d':c.d=0x1234
 elif name=='ccr':c.set_ccr(c.ccr()^0x100)
 elif name=='memory':c.mem[0x4321]^=1
 elif name=='reads':c.reads.add(0x4567)
 elif name=='trace':c.data_bus.trace[0]['value']^=1
 elif name=='mask_history':x.m=replace(x.m,completed=x.m.completed+1)
 elif name=='nmi_history':x.n=replace(x.n,ip=1)
 elif name=='ledger':l.known+=1
 elif name=='records':l.session.records.clear()
 elif name=='counter':l.session.totals['completed']+=1
 elif name=='archived':x.history[0].known+=1
 elif name=='device_binding':c.data_bus.devices['dst']=Hook([0x33])
 else:raise AssertionError(name)
for name,op in itertools.product(('pc','sp','d','ccr','memory','reads','trace','mask_history','nmi_history','ledger','records','counter','archived','device_binding'),('offer','sample','cycle','accept')):
 x,d,t=make();ck(x.cycle(0x3000)==('step','completed'),'setup move');ready(x)
 if name=='archived':ck(x.cycle(0x3000)==('irq',7),'setup history')
 o=x.offer();mutate(x,name);before=(x.cpu.pc,x.cpu.sp,x.cpu.steps,bytes(x.cpu.mem),json.dumps(x.cpu.data_bus.trace),x.total,bytes(t.data));old=x.active
 try:{'offer':x.offer,'sample':lambda:x.sample(0,False),'cycle':lambda:x.cycle(0x3000),'accept':lambda:x.accept(o,0x3000)}[op]()
 except AdmissionError as e:ck(str(e)=='integrity','integrity code')
 else:raise AssertionError('mutation admitted '+name)
 ck(x.state=='fault' and x.active is None and x.history[-1] is old,'sealed');ck(before==(x.cpu.pc,x.cpu.sp,x.cpu.steps,bytes(x.cpu.mem),json.dumps(x.cpu.data_bus.trace),x.total,bytes(t.data)),'no dispatch');counts['mutation_cases']+=1
for odd in ('pc','sp'):
 x,_,_=make(odd);before=x.cpu.steps
 try:x.cycle(0x3000)
 except AdmissionError as e:ck(str(e)=='integrity' and x.cpu.steps==before and x.state=='fault','alignment')
 else:raise AssertionError('odd boundary admitted')
 counts['alignment_cases']+=1
print(json.dumps(dict(status='PASS',counts=dict(counts),newISAForms=0,observedClt=None,physicalClt=None),sort_keys=True))
