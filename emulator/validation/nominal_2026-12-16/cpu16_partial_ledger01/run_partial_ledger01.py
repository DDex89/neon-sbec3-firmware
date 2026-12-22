"""Group 05: bounded logical multi-transfer retirement, not physical timing."""
import hashlib, itertools, json, sys
from collections import Counter
from pathlib import Path
root=Path(sys.argv[1]).resolve()
pins={'core/cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085','core/cpu16sim.py':'f5c4cfb51094d65720a95ce361888025dac3b65c','core/cpu16frames.py':'eb61ab99665496de6c06d94efd42b32c1cb49e58','core/cpu16_isa.json':'63f0b9ba88564ec65ea8768e58d8545180a14047','dependencies/mmio_routing.py':'355562da3a1812c59b210fb2a0957e6a22c1f31c','dependencies/mmio_integration.py':'8ca747bd85f17f76391676e123d870cd4e3ec42c','dependencies/mmio_fault.py':'9bd40fb4a0faff6510f0cc724212eb9588fde89f','dependencies/run_mmio_clock_binding.py':'457cfc8db819ba7f3fe641c8a86a60d50a049136'}
for n,h in pins.items():
 b=(root/n).read_bytes()
 if hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest()!=h:raise ValueError(n)
sys.path[:0]=[str(root/'core'),str(root/'dependencies')]
from cpu16 import decode
from cpu16sim import CPU
from cpu16frames import RawFrameCPU
from mmio_routing import Region,Kind,AddressMap,RouteError
from mmio_integration import RoutedDataMixin,RegisterFixture
from mmio_fault import FaultSession
import run_mmio_clock_binding as ledger
# Reference v1 blob 5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14, individually reviewed rows.
ledger.DUR={'37FE':10,'37FF':10,'1709':8,'2709':10,'274C':2}
forms=[('37FE','37fe40004010',1,True,10),('37FF','37ff40004010',2,True,10),('1709','17090f00',1,False,8),('2709','270900000f0f',2,False,10)]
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
for core,(key,code,width,move,duration),mode,period,initial in itertools.product((CPU,RawFrameCPU),forms,('ok','route','read_fault','write_fault'),(2,5),(0,253)):
 class Routed(RoutedDataMixin,core):pass
 image=bytes.fromhex('274c'+code+'274c');c=Routed(image);c.set20('X',0x4000)
 ck(decode(c.mem,2).key==key,'opcode')
 value=0x8080 if width==2 else 0x80;mask=0x0f0f if width==2 else 0x0f
 source=Device(value,width,mode if mode=='read_fault' or not move else 'ok');target=Device(0x33,width,mode if mode=='write_fault' else 'ok') if move else source
 w=frozenset({width});none=frozenset();dst=0x4010 if move else 0x4000
 regs=[Region('source',0x4000,0x4000+width,Kind.MMIO,w,none if not move and mode=='route' else w,False)];devices={'source':source}
 if move:regs.append(Region('target',dst,dst+width,Kind.MMIO,w,none if mode=='route' else w,False));devices['target']=target
 c.bind_data_bus(AddressMap(tuple(regs)),devices);counter=RegisterFixture([initial]);session=FaultSession(c);run=ledger.Ledger(c,session,decode,counter,period)
 def snapshot():return (c.steps,c.pc,c.ccr(),bytes(source.data),bytes(target.data),bytes(counter.data),tuple(source.calls),tuple(target.calls),list(c.data_bus.trace),run.known,run.coordinate,run.completed,list(run.events))
 def dispatch(admitted,outcome,subtotal,coordinate,completed,ops):
  before=snapshot();row=run.dispatch(admitted);counts['decisions']+=1
  ck(row['outcome']==outcome,'outcome');ck((row['knownSubtotal'],row['coordinate'],row['completed'])==(subtotal,coordinate,completed),'ledger')
  ck([x['operation'] for x in row['accesses']]==ops,'trace prefix');ck(all(x['nominalAccessClt'] is None and x['observedAccessClt'] is None for x in row['accesses']),'access phase')
  ck(row['observedClt'] is None and row['physicalClt'] is None,'unmeasured');ck(run.events==list(range(period,subtotal+1,period)),'events');ck(counter.data[0]==(initial+subtotal//period)&255,'counter')
  if outcome in ('denied','latched_denial'):ck(snapshot()==before,'denial mutation')
  return row
 dispatch(True,'completed',2,2,1,[]);dispatch(False,'denied',2,2,1,[])
 ok=mode=='ok';ops=['read','write'] if ok else [] if mode=='read_fault' else ['read']
 row=dispatch(True,'completed' if ok else 'access_fault',2+duration if ok else 2,2+duration if ok else None,2 if ok else 1,ops)
 ck(row['code']==(None if ok else 'permission_or_width' if mode=='route' else 'device_fault'),'fault code')
 expected=value if move else value|mask
 want=expected if mode in ('ok','write_fault') else value^(1<<(8*(width-1))) if not move and mode=='read_fault' else 0x33 if move else value
 ck(int.from_bytes(target.data,'big')==want,'target effect');ck(c.reads==(set() if mode=='read_fault' else set(range(0x4000,0x4000+width))),'read set');ck(c.writes==(set(range(dst,dst+width)) if ok else set()),'write set')
 if move:ck(int.from_bytes(source.data,'big')==(value^(1<<(8*(width-1))) if mode=='read_fault' else value),'source effect')
 if ok:dispatch(True,'completed',4+duration,4+duration,3,[])
 else:
  dispatch(True,'latched_denial',2,None,1,[]);dispatch(False,'latched_denial',2,None,1,[])
  ck(c.pc==2+len(bytes.fromhex(code)),'suffix not executed')
 ck(session.totals['attempts']==c.steps,'attempts');ck(session.totals['completed']==run.completed,'retirement conservation');ck(sum(len(r['accesses']) for r in run.rows)==len(c.data_bus.trace),'trace conservation')
 counts['scenarios']+=1;counts[mode]+=1;counts['completed']+=run.completed;counts['attempts']+=session.totals['attempts'];counts['events']+=len(run.events);counts['referenceClt']+=run.known;counts['traceEntries']+=len(c.data_bus.trace)
print(json.dumps(dict(status='PASS',counts=dict(counts),observedClt=None,physicalClt=None,newISAForms=0),sort_keys=True))
