import itertools,json,sys,hashlib
from pathlib import Path
from collections import Counter
root=Path(sys.argv[1]).resolve()
pins={'core/cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085','core/cpu16sim.py':'f5c4cfb51094d65720a95ce361888025dac3b65c','core/cpu16frames.py':'eb61ab99665496de6c06d94efd42b32c1cb49e58','core/cpu16_isa.json':'63f0b9ba88564ec65ea8768e58d8545180a14047','dependencies/mmio_routing.py':'355562da3a1812c59b210fb2a0957e6a22c1f31c','dependencies/mmio_integration.py':'8ca747bd85f17f76391676e123d870cd4e3ec42c','dependencies/mmio_fault.py':'9bd40fb4a0faff6510f0cc724212eb9588fde89f'}
for n,h in pins.items():
 b=(root/n).read_bytes();assert hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest()==h,n
sys.path[:0]=[str(root/'core'),str(root/'dependencies')]
from cpu16sim import CPU
from cpu16frames import RawFrameCPU
from mmio_routing import Region,Kind,AddressMap,RouteError
from mmio_integration import RoutedDataMixin,RegisterFixture
from mmio_fault import FaultSession
counts=Counter()
def ck(ok,msg):
 if not ok:raise AssertionError(msg)
 counts['assertions']+=1
class Device(RegisterFixture):
 def __init__(self,value,width,mode):super().__init__(value.to_bytes(width,'big'));self.mode=mode
 def read(self,o,w):
  v=super().read(o,w)
  if self.mode=='read_fault':self.data[0]^=1;raise RouteError('device_fault')
  return v
 def write(self,o,w,v):
  super().write(o,w,v)
  if self.mode=='write_fault':raise RouteError('device_fault')
for core,width,op,mode,value in itertools.product((CPU,RawFrameCPU),(1,2),('move','rmw'),('ok','route','read_fault','write_fault'),(0,0x80,0x55)):
 class Routed(RoutedDataMixin,core):pass
 mask=0x0f if width==1 else 0x0f0f;value=value if width==1 else value*257
 if op=='move':image=bytes.fromhex(('37fe' if width==1 else '37ff')+'40004010');dst=0x4010
 else:image=bytes.fromhex('17090f00' if width==1 else '270900000f0f');dst=0x4000
 c=Routed(image);c.set20('X',0x4000);source=Device(value,width,mode if mode=='read_fault' or op=='rmw' else 'ok');target=source if op=='rmw' else Device(0x33,width,mode if mode=='write_fault' else 'ok');w=frozenset({width});none=frozenset()
 regs=[Region('source',0x4000,0x4000+width,Kind.MMIO,w,none if op=='rmw' and mode=='route' else w,False)];devices={'source':source}
 if op=='move':regs.append(Region('target',dst,dst+width,Kind.MMIO,w,none if mode=='route' else w,False));devices['target']=target
 c.bind_data_bus(AddressMap(tuple(regs)),devices);s=FaultSession(c);r=s.step(admitted=True)
 expected=value if op=='move' else value|mask
 ck(r.outcome==('completed' if mode=='ok' else 'access_fault'),'outcome');ck(r.code==(None if mode=='ok' else 'permission_or_width' if mode=='route' else 'device_fault'),'code')
 trace=c.data_bus.trace;ck([x['operation'] for x in trace]==([] if mode=='read_fault' else ['read','write'] if mode=='ok' else ['read']),'trace prefix')
 ck(c.reads==(set() if mode=='read_fault' else set(range(0x4000,0x4000+width))),'read set');ck(c.writes==(set(range(dst,dst+width)) if mode=='ok' else set()),'write set')
 want=expected if mode in ('ok','write_fault') else (value^(1<<(8*(width-1)))) if op=='rmw' and mode=='read_fault' else value if op=='rmw' else 0x33
 ck(int.from_bytes(target.data,'big')==want,'target effect');ck(c.steps==1 and c.pc==len(image),'attempt advances core');ck(s.latched==(mode!='ok'),'latch')
 if op=='move':ck(int.from_bytes(source.data,'big')==(value^(1<<(8*(width-1))) if mode=='read_fault' else value),'source effect')
 if mode!='ok':
  before=(c.steps,c.pc,c.ccr(),bytes(source.data),bytes(target.data),list(trace),list(source.calls),list(target.calls));ck(s.step(admitted=True).outcome=='latched_denial','latched denial');ck(before==(c.steps,c.pc,c.ccr(),bytes(source.data),bytes(target.data),list(trace),list(source.calls),list(target.calls)),'no retry effect');counts['latchedDenials']+=1
 counts['scenarios']+=1;counts[mode]+=1;counts['traceEntries']+=len(trace)
print(json.dumps(dict(status='PASS',counts=dict(counts),observedClt=None,physicalClt=None,newISAForms=0),sort_keys=True))
