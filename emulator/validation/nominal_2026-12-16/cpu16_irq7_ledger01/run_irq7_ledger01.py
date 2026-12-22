"""Synthetic running-boundary IRQ arbitration/retirement/reset seam; no IACK or hardware timing."""
import hashlib,itertools,json,sys
from collections import Counter
from dataclasses import replace
from pathlib import Path
root=Path(__file__).resolve().parent
pins={'core/cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085','core/cpu16sim.py':'f5c4cfb51094d65720a95ce361888025dac3b65c','core/cpu16frames.py':'eb61ab99665496de6c06d94efd42b32c1cb49e58','core/cpu16_isa.json':'63f0b9ba88564ec65ea8768e58d8545180a14047','dependencies/mmio_routing.py':'355562da3a1812c59b210fb2a0957e6a22c1f31c','dependencies/mmio_integration.py':'8ca747bd85f17f76391676e123d870cd4e3ec42c','dependencies/mmio_fault.py':'9bd40fb4a0faff6510f0cc724212eb9588fde89f','dependencies/run_mmio_clock_binding.py':'457cfc8db819ba7f3fe641c8a86a60d50a049136','dependencies/run_reset.py':'8b97b442d916a96b5902772082c9e4bb91982e0d','dependencies/irq7_contract_excerpt.py':'2c107bf9fe4c364a1e95a291a2309d1d3b7200fa'}
for n,h in pins.items():
 b=(root/n).read_bytes()
 if hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest()!=h:raise ValueError(n)
if hashlib.sha256((root/'dependencies/irq_recognition.py').read_bytes()).hexdigest()!='93c22a96b5c65307261acf0ec625f9e9a8c43daa61a800e82812c58a89929af9':raise ValueError('mask contract')
sys.path[:0]=[str(root/'core'),str(root/'dependencies')]
from cpu16 import decode
from cpu16frames import RawFrameCPU
from mmio_routing import Region,Kind,AddressMap,RouteError
from mmio_integration import RoutedDataMixin,RegisterFixture
from mmio_fault import FaultSession
import run_mmio_clock_binding as ledger
import run_reset as reset
import irq_recognition as mask
import irq7_contract_excerpt as nmi
ledger.DUR={'373A':4,'37FE':10,'274C':2,'2777':12}
counts=Counter();rows=[]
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
for ip,mode,stackfault,withdraw,kind in itertools.product((0,7),('ok','route','read_fault','write_fault'),('none','first','second'),(False,True),('warm','por')):
 c=Routed(b'');c.mem[0x1000:0x100c]=bytes.fromhex('373aff1f37fe40004010274c');c.mem[0x3000:0x3004]=bytes.fromhex('274c2777');c.mem[0x2000:0x2002]=bytes.fromhex('274c');c.mem[0:8]=bytes.fromhex('0000200092003456');c.jump(0x1000);c.set_ccr(ip<<5);c.set20('S',0x9000);c.mem[0x8ffe:0x9002]=b'\xa5'*4
 one=frozenset({1});two=frozenset({2});none=frozenset();src=Device(0x80,mode);dst=Device(0x33,mode)
 c.bind_data_bus(AddressMap((Region('vectors',0,8,Kind.RAM,two,none,True),Region('src',0x4000,0x4001,Kind.MMIO,one,none,False),Region('dst',0x4010,0x4011,Kind.MMIO,one,none if mode=='route' else one,False),Region('low',0x8ffe,0x9000,Kind.RAM,two,none if stackfault=='second' else two,True),Region('high',0x9000,0x9002,Kind.RAM,two,none if stackfault=='first' else two,True))),{'src':src,'dst':dst})
 counter=RegisterFixture([253]);old=ledger.Ledger(c,FaultSession(c),decode,counter,2);active=old;epoch='one';m=mask.begin_epoch(epoch);n=nmi.begin(epoch,ip);rev=0;window='boundary';fault=False;known=65535;absolute=0;identity=object();local=None
 def pin(bits,seven):
  global m,n,rev
  m=mask.sample(m,epoch=epoch,index=m.sample_count,asserted=bits);n=nmi.sample(n,epoch=epoch,index=n.samples,asserted=seven);rev+=1;counts['samples']+=1
 def offer():
  ck(m.completed==n.retired and m.sample_count==n.samples and m.post_mask_delay==n.delay,'recognition coherence')
  d=mask.recognize(m,epoch=epoch,ccr=c.ccr(),ccr_known=known,mode='running',window=window,fault_latched=fault)
  e=nmi.decide(n,epoch=epoch,mode='running',window=window,fault=fault)
  ck(d.effective_ip==n.ip and tuple(d.blockers)==tuple(e['blockers']),'blocker coherence')
  eligible=d.eligible+((7,) if e['eligible'] else ());counts['offers']+=1
  return identity,rev,max(eligible,default=None)
 def step(admitted=True):
  global m,n,rev,window,fault,absolute
  if active is None or known!=65535:raise ValueError('unadmitted epoch')
  before=(m,n);r=active.dispatch(admitted);counts['decisions']+=1;rev+=1
  if r['outcome']=='completed':
   m=mask.retire(m,epoch=epoch,ordinal=m.completed+1,mnemonic=c.ins.mn);n=nmi.retire(n,epoch=epoch,ordinal=n.retired+1,mnemonic=c.ins.mn,ip_after=(c.ccr()>>5)&7);window='boundary';counts['completed']+=1
  else:
   ck((m,n)==before,'nonretirement')
   if r['outcome']=='access_fault':fault=True;absolute=None
  return r['outcome']
 def accept(o):
  global active,n,rev,fault,window,absolute,local
  if active is None or known!=65535 or o!=offer() or o[2] is None or active.session.latched or active.coordinate is None or active.session.boundary()!=active.session.expected:raise ValueError('unadmitted offer')
  level=o[2];rev+=1;active=None;absolute=None;window='higher_exception'
  if level==7:n=nmi.accept_mock(n,epoch=epoch)
  try:
   if level==7:
    c._push_return(((c.pk<<16)|c.pc)+6);c.set_ccr((c.ccr()&0xff1f)|0xe0,pk=False);c.jump(0x3000)
   else:c.enter_accepted_irq(0x3000,level)
  except RouteError:
   fault=True;raise
  n=replace(n,ip=level);window='first_handler_instruction';local=ledger.Ledger(c,FaultSession(c),decode,counter,2);active=local;counts['entries']+=1;counts['level'+str(level)]+=1
 def deny(fn):
  before=(c.pc,c.sp,c.ccr(),c.steps,bytes(c.mem[0x8ffe:0x9002]),bytes(counter.data),list(c.data_bus.trace),m,n,rev,active,fault,window)
  try:fn()
  except ValueError:pass
  else:raise AssertionError('unexpected admission')
  ck(before==(c.pc,c.sp,c.ccr(),c.steps,bytes(c.mem[0x8ffe:0x9002]),bytes(counter.data),list(c.data_bus.trace),m,n,rev,active,fault,window),'denial changed state');counts['guard_denials']+=1
 for s in (False,True,True):pin(0x42,s)
 ck(offer()[2]==7,'initial priority');ck(step()=='completed' and c.ins.mn=='ANDP','ANDP');ck(offer()[2] is None and m.post_mask_delay,'postmask delay');ck(step(False)=='denied' and offer()[2] is None,'denial does not retire delay')
 outcome=step();ck(outcome==('completed' if mode=='ok' else 'access_fault'),'MOVB');ck(old.known==(14 if mode=='ok' else 4),'prefix subtotal');ck(m.completed==old.completed,'prefix retirement')
 if mode!='ok':
  ck(old.coordinate is None and offer()[2] is None and n.delay,'fault suppresses IRQ');deny(lambda:accept(offer()));ck(step()=='latched_denial','latched step');counts['mmio_faults']+=1
 else:
  stale=offer();ck(stale[2]==7,'IRQ7 over IRQ6');pin(0x42,not withdraw);o=offer();ck(o[2]==(6 if withdraw else 7),'priority after refresh');deny(lambda:accept(stale));trace=len(c.data_bus.trace);steps=c.steps;seed=counter.data[0]
  try:accept(o)
  except RouteError as e:
   ck(stackfault!='none' and e.code=='permission_or_width','entry fault');counts['entry_faults']+=1;ck(c.steps==steps and c.pc==0x100a,'no IRQ retirement');ck(len(c.data_bus.trace)==trace+(stackfault=='second'),'partial frame trace');ck(bytes(c.mem[0x8ffe:0x9002])==(b'\xa5\xa5\x10\x10' if stackfault=='second' else b'\xa5'*4),'partial frame bytes');deny(lambda:accept(o));deny(step)
  else:
   ck(stackfault=='none' and c.steps==steps and c.pc==0x3000 and counter.data[0]==seed,'entry not retirement');ck(offer()[2] is None,'first handler guard');deny(lambda:accept(o))
   if withdraw:
    pin(0x42,True);pin(0x42,True);ck(n.pending and offer()[2] is None,'new edge during guard')
   ck(step()=='completed' and c.ins.mn=='NOP','handler NOP');ck(offer()[2]==(7 if withdraw else None),'first handler completed');ck(step()=='completed' and c.ins.mn=='RTI' and c.pc==0x100a and c.sp==0x9000,'RTI');ck(offer()[2]==7,'pending or held IP-drop retrigger');ck(local.known==14 and local.completed==2,'local subtotal');counts['handler_completed']+=2
 archive=json.dumps(old.rows,sort_keys=True);oldtot=dict(old.session.totals);old_rec=(m,n);oldoffer=offer();frame=bytes(c.mem[0x8ffe:0x9002]);active=None;absolute=None;epoch='two';identity=object();rev=0;fault=False;window='boundary';state=reset.release(reset.assertion(2,kind,c.ccr(),known));known=state.known
 for a in reset.ADDR:state=reset.read(state,a,c.rw(a))
 p=reset.projection(state);c.set_k(p['k']);c.set20('S',p['sp']);c.iz=p['iz'];c.set_ccr(p['ccr']);c.jump(p['pc']);c.steps=0;c.suspended=None;c._lpstop_ip=None;m=mask.begin_epoch(epoch,old_rec[0]);n=nmi.begin(epoch,(c.ccr()>>5)&7,old_rec[1]);ck(offer()[2] is None and m.completed==n.retired==0,'fresh recognition');deny(lambda:accept(oldoffer))
 for s in (True,True):pin(0x42,s)
 ck(offer()[2] is None and not n.armed,'held at reset not inferred');pin(0x42,False);pin(0x42,True);pin(0x42,True);ck(offer()[2]==7,'fresh qualified edge')
 if known==65535:
  active=ledger.Ledger(c,FaultSession(c),decode,counter,2);ck(step()=='completed' and active.known==2,'warm post-reset NOP');counts['reset_completed']+=1
 else:deny(step);deny(lambda:accept(offer()));counts['por_denied']+=1
 ck(bytes(c.mem[0x8ffe:0x9002])==frame,'reset retains frame');ck(json.dumps(old.rows,sort_keys=True)==archive and old.session.totals==oldtot and absolute is None,'old ledger immutable');counts['scenarios']+=1
 rows.append(dict(ip=ip,mode=mode,stackfault=stackfault,withdraw=withdraw,reset=kind,oldCompleted=old.completed,oldSubtotal=old.known,handlerCompleted=local.completed if local else 0,resetCompleted=1 if known==65535 else 0,recognitionRetired=n.retired,absoluteClt=None))
print(json.dumps(dict(status='PASS',counts=dict(counts),scenarios=rows,observedClt=None,physicalClt=None,newISAForms=0),sort_keys=True))
