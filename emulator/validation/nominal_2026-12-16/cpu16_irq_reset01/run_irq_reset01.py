"""Serialized synthetic RESET after partial IRQ frame; not silicon recovery."""
import hashlib,itertools,json,sys
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parent
pins={'core/cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085','core/cpu16sim.py':'f5c4cfb51094d65720a95ce361888025dac3b65c','core/cpu16frames.py':'eb61ab99665496de6c06d94efd42b32c1cb49e58','core/cpu16_isa.json':'63f0b9ba88564ec65ea8768e58d8545180a14047','dependencies/mmio_routing.py':'355562da3a1812c59b210fb2a0957e6a22c1f31c','dependencies/mmio_integration.py':'8ca747bd85f17f76391676e123d870cd4e3ec42c','dependencies/mmio_fault.py':'9bd40fb4a0faff6510f0cc724212eb9588fde89f','dependencies/run_mmio_clock_binding.py':'457cfc8db819ba7f3fe641c8a86a60d50a049136','dependencies/run_reset.py':'8b97b442d916a96b5902772082c9e4bb91982e0d'}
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
import run_reset as reset
ledger.DUR={'274C':2}
counts=Counter()
def ck(ok,msg):
 if not ok:raise AssertionError(msg)
 counts['assertions']+=1
class Routed(RoutedDataMixin,RawFrameCPU):pass
class Vectors(RegisterFixture):
 def read(self,o,w):
  if o==self.fail:raise RouteError('vector_fixture_fault')
  return super().read(o,w)
for fault,level,kind,vfail,policy,period in itertools.product(('first','second'),(1,6),('warm','por'),(None,0,6),('retain','clear'),(2,5)):
 c=Routed(b'');c.mem[0x1000:0x1002]=bytes.fromhex('274c');c.mem[0x2000:0x2004]=bytes.fromhex('274c274c');c.jump(0x1000);c.set20('S',0x9000);c.set_ccr(0x5500);c.mem[0x8ffe:0x9002]=b'\xa5'*4
 vectors=Vectors(bytes.fromhex('0000200092003456'));vectors.fail=vfail
 two=frozenset({2});none=frozenset();c.bind_data_bus(AddressMap((Region('vectors',0,8,Kind.MMIO,two,none,True),Region('low',0x8ffe,0x9000,Kind.RAM,two,none if fault=='second' else two,True),Region('high',0x9000,0x9002,Kind.RAM,two,none if fault=='first' else two,True))),{'vectors':vectors})
 counter=RegisterFixture([253]);old=ledger.Ledger(c,FaultSession(c),decode,counter,period)
 active=old;token=object();stale=token;known=65535;absolute=0
 def dispatch(t):
  if t is not token or active is None:raise ValueError('closed epoch')
  return active.dispatch(True)
 def snap():return (c.pc,c.sp,c.ccr(),c.steps,bytes(c.mem[0x8ffe:0x9002]),bytes(counter.data),list(c.data_bus.trace),list(vectors.calls))
 def deny(t):
  before=snap()
  try:dispatch(t)
  except ValueError:pass
  else:raise AssertionError('unexpected dispatch')
  ck(snap()==before,'denial mutation');counts['denials']+=1
 ck(dispatch(token)['outcome']=='completed','prefix NOP');active=None;absolute=None
 try:c.enter_accepted_irq(0x3000,level)
 except RouteError as e:ck(e.code=='permission_or_width','entry fault')
 else:raise AssertionError('IRQ unexpectedly entered')
 counts['irq_faults']+=1
 frame=b'\xa5\xa5\x10\x08' if fault=='second' else b'\xa5'*4
 ck(bytes(c.mem[0x8ffe:0x9002])==frame,'partial stack');ck(c.steps==1 and c.pc==0x1002,'no IRQ retirement');ck(c.sp==(0x8ffe if fault=='second' else 0x9000),'partial SP');ck(len(c.data_bus.trace)==(fault=='second'),'frame prefix');ck(c.ccr()==0x5500,'CCR unchanged before failed entry')
 archived=json.dumps(old.rows,sort_keys=True);totals=dict(old.session.totals);deny(stale)
 for epoch,rkind in ((1,kind),(2,'warm')):
  previous=active;previous_rows=json.dumps(previous.rows,sort_keys=True) if previous else None
  previous_token=token;token=object();active=None;deny(previous_token);deny(token)
  state=reset.assertion(epoch,rkind,c.ccr(),known);known=state.known;c.set_ccr(state.ccr);c.set_k(0);c.sk=0;c.steps=0;c.suspended=None;c._lpstop_ip=None
  if policy=='clear':counter.data[0]=0
  seed=counter.data[0];state=reset.release(state);deny(token);start=len(c.data_bus.trace);prefix=[]
  if epoch==2:vectors.fail=None
  for addr in reset.ADDR:
   try:w=c.rw(addr)
   except RouteError as e:
    ck(e.code=='vector_fixture_fault','vector fault');state=reset.read(state,addr,fault=True);counts['vector_faults']+=1;break
   state=reset.read(state,addr,w);prefix.append(addr);counts['vector_reads']+=1
  ck(prefix==list(reset.ADDR if epoch==2 or vfail is None else reset.ADDR[:vfail//2]),'vector prefix');ck([x['address'] for x in c.data_bus.trace[start:]]==prefix,'routed vector trace')
  if state.phase=='blocked':
   ck(epoch==1 and vfail is not None,'blocked epoch');deny(token)
  else:
   p=reset.projection(state);c.set_k(p['k']);c.set20('S',p['sp']);c.iz=p['iz'];c.set_ccr(p['ccr']);c.jump(p['pc']);counts['projections']+=1
   ck((c.pc,c.sp,c.iz,c.ccr(),p['known'])==(0x2000,0x9200,0x3456,0xd5e0 if kind=='warm' else 0x80e0,65535 if kind=='warm' else 0x80ff),'projection')
   if known==65535:
    active=ledger.Ledger(c,FaultSession(c),decode,counter,period);deny(previous_token);ck(dispatch(token)['outcome']=='completed','new NOP');ck((active.known,active.completed,c.pc)==(2,1,0x2002),'new subtotal');counts['post_reset_completed']+=1
   else:deny(token);counts['unknown_mask_denials']+=1
  ck(counter.data[0]==(seed+(2//period if active else 0))&255,'counter policy');ck(bytes(c.mem[0x8ffe:0x9002])==frame,'no rollback');ck(absolute is None,'absolute unknown')
  if previous:ck(json.dumps(previous.rows,sort_keys=True)==previous_rows,'previous epoch immutable')
  counts['epochs']+=1
 ck(json.dumps(old.rows,sort_keys=True)==archived and old.session.totals==totals and old.known==2,'old ledger immutable');counts['scenarios']+=1
print(json.dumps(dict(status='PASS',counts=dict(counts),newISAForms=0,observedClt=None,physicalClt=None),sort_keys=True))
