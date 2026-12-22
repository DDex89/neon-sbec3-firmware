import itertools,json,sys
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parent
sys.path[:0]=[str(root/'core'),str(root/'dependencies')]
from cpu16 import decode
from cpu16frames import RawFrameCPU
from mmio_routing import Region,Kind,AddressMap,RouteError
from mmio_integration import RoutedDataMixin,RegisterFixture
import run_mmio_clock_binding as ledger
from lowpower_coordinator import LowPower,LowLedger,AdmissionError
from iarb_contract_excerpt import Module
from audit import verify
ledger.DUR={'274C':2,'2777':12,'27F3':8}
counts=Counter()
def ck(ok,msg):
    if not ok:raise AssertionError(msg)
    counts['assertions']+=1
class Routed(RoutedDataMixin,RawFrameCPU):pass
class Vectors(RegisterFixture):
    def read(self,o,w):
        if o==self.fail:raise RouteError('vector_fixture_fault')
        return super().read(o,w)
def make(op,ip,sbit,bdm,case,level):
    c=Routed(b'');p=0x1fffc;c.mem[p:p+6]=bytes.fromhex('274c'+op+'274c');c.mem[0x3000:0x3004]=bytes.fromhex('274c2777');c.mem[0x2000:0x2002]=bytes.fromhex('274c');c.jump(p);c.set_ccr(0x1101|ip<<5|sbit<<15);c.set20('S',0x9000);c.bdm_enabled=bdm;c.mem[0x8ffe:0x9002]=b'\xa5'*4
    v=Vectors(bytearray(512));v.data[:8]=bytes.fromhex('0000200092003456');a=2*(16+level) if op=='27f1' else 14;v.data[a:a+2]=(0x3001 if case=='odd' else 0x3000).to_bytes(2,'big');v.fail=a if case=='vector' else None
    two=frozenset({2});none=frozenset();c.bind_data_bus(AddressMap((Region('vectors',0,512,Kind.MMIO,two,none,True),Region('low',0x8ffe,0x9000,Kind.RAM,two,none if case=='second' else two,True),Region('high',0x9000,0x9002,Kind.RAM,two,none if case=='first' else two,True))),{'vectors':v})
    t=RegisterFixture([253]);x=LowPower(c,lambda s:LowLedger(c,s,decode,t,2),(Module('A',level,2,True),Module('B',level,12,True)));return x,v,t

def wait(x,t,mode):
    before=x._fingerprint();seed=t.data[0];ck(x.cycle()==('wait',mode),'wait');ck(before==x._fingerprint() and seed==t.data[0],'wait inert');r=x.receipts[-1].read();ck(r['retired']==0 and not r['dispatchRows'],'wait receipt');counts['waits']+=1

def rejected(fn):
    try:fn()
    except AdmissionError:pass
    else:raise AssertionError('unexpected admission')
    counts['denials']+=1

def recover(x,v,kind):
    old=x.receipts;head=verify(old);v.fail=None;ck(x.reset(kind).phase=='ready' and x.cpu.suspended is None and x.cpu._lpstop_ip is None,'reset')
    if kind=='warm':ck(x.cycle()==('step','completed') and x.active.known==2,'reset NOP');counts['warm']+=1
    else:rejected(x.cycle);counts['por']+=1
    ck(verify(x.receipts[:len(old)],head)==head and verify(x.receipts)==x.receipts[-1].sha256,'chain');ck(sum(r.read()['retired'] for r in x.receipts)==x.total,'retirement conservation');counts['completed']+=x.total;counts['cases']+=1
for ip,level,sbit,case in itertools.product(range(8),range(1,8),(0,1),('ok','first','second','odd','vector')):
    if case!='ok' and (sbit or level==7 or level<=ip):continue
    x,v,t=make('27f1',ip,sbit,False,case,level);c=x.cpu;l=x.active
    ck(x.cycle()==('step','completed') and x.cycle()==('step','completed'),'prefix and LPSTOP');ck(c.pk==2 and c.pc==0 and x.total==2 and l.completed==2,'retirement and bank carry');r=l.rows[-1];ck(r['entryReferenceClt']==(4 if sbit else 20) and r['timingClass']=='entry_only','entry reference');counts['lpstop']+=1
    if sbit:
        ck(c.suspended is None and c._lpstop_ip is None and l.known==6 and l.coordinate==6,'inhibited');ck(t.data[0]==0,'synthetic ticks');ck(x.cycle()==('step','completed') and l.known==8,'mainline');counts['inhibited']+=1
    else:
        ck(c.suspended=='LPSTOP' and c._lpstop_ip==ip and l.known==2 and l.coordinate is None and t.data[0]==254,'stopped accounting');wait(x,t,'LPSTOP')
        for seven in (False,level==7,level==7):x.sample((1<<level) if level<7 else 0,seven)
        o=x.offer();ck(o.level==(level if ip<level<7 else None),'wake selection')
        if level==7 or level<=ip:
            rejected(lambda:x.accept(o));wait(x,t,'LPSTOP');counts['irq7_deferred' if level==7 else 'masked']+=1
        else:
            try:tag,ticket=x.cycle()
            except RouteError:
                ck(case in ('first','second') and x.state=='fault' and x.total==2,'frame fault');ck(len(c.data_bus.trace)==int(case=='second'),'partial trace');counts['frame_faults']+=1
            else:
                ck(tag=='irq' and c.suspended is None and c._lpstop_ip is None and x.total==2,'wake');ck(bytes(c.mem[0x8ffe:0x9002])==(0x1102|ip<<5).to_bytes(2,'big')+b'\x00\x06','saved frame');o=x.owner_offer(ticket);x.acknowledge(ticket,o,'B','avec');r=x.fetch(ticket);counts['fetch']+=1
                if case in ('odd','vector'):ck(r.phase=='blocked' and x.state=='fault','vector fault');counts['vector_blocked']+=1
                else:
                    ck(r.phase=='ready' and x.active.known==0,'handler');x.sample(0,False);ck(x.cycle()==('step','completed') and x.cycle()==('step','completed') and c.pk==2 and c.pc==0 and c.sp==0x9000,'RTI');ck(x.cycle()==('step','completed') and x.active.known==16,'resume');counts['returned']+=1
    recover(x,v,'por' if ip%2 else 'warm')
for bdm,case,kind in itertools.product((False,True),('ok','first','second','vector','odd'),('warm','por')):
    if bdm and case!='ok':continue
    x,v,t=make('37a6',3,0,bdm,case,6);c=x.cpu;l=x.active;ck(x.cycle()==('step','completed'),'prefix');r=x.cycle();ok=case in ('ok','odd');ck(r==('step','completed' if ok else 'access_fault'),'BGND outcome');row=l.rows[-1];ck(row['timingClass']=='not_applicable' and row['entryReferenceClt'] is None and l.known==2 and l.coordinate is None and t.data[0]==254,'BGND no scalar');counts['bgnd']+=1
    if bdm:
        ck(c.suspended=='BGND' and c.pk==2 and c.pc==0 and not c.data_bus.trace,'debug entry');x.sample(0x40,False);x.sample(0x40,True);x.sample(0x40,True);ck(x.offer().level is None,'debug no wake');wait(x,t,'BGND');rejected(lambda:x.accept(x.offer()));counts['debug']+=1
    else:
        ck(x.state==('bgnd_boundary' if ok else 'fault') and x.active is None,'exception sealed');ck(len(c.data_bus.trace)=={'first':0,'second':1,'vector':2,'ok':3,'odd':3}[case],'BGND trace');ck(x.total==1+int(ok),'BGND retirement');ck(bytes(c.mem[0x9000:0x9002])==(b'\xa5\xa5' if case=='first' else b'\x00\x06'),'BGND first word');ck(bytes(c.mem[0x8ffe:0x9000])==(b'\xa5\xa5' if case in ('first','second') else (0x1102|3<<5).to_bytes(2,'big')),'BGND second word');ck(((c.pk<<16)|c.pc)==(0x3001 if case=='odd' else 0x3000 if case=='ok' else 0x20000),'BGND target');rejected(x.cycle);counts['sync']+=1
    recover(x,v,kind)
# Qualified IRQ7 defers LPSTOP even when a higher maskable request is qualified.
# Releasing IRQ7 permits the maskable source; withdrawing that source invalidates its offer.
for ip,level in ((0,1),(3,6),(5,6)):
    x,v,t=make('27f1',ip,0,False,'ok',level);c=x.cpu;x.cycle();x.cycle()
    for seven in (False,True,True):x.sample(1<<level,seven)
    ck(x.offer().level is None,'mixed IRQ7 deferral');wait(x,t,'LPSTOP');x.sample(1<<level,False);o=x.offer();ck(o.level==level,'maskable after IRQ7 release');x.sample(0,False);rejected(lambda:x.accept(o));wait(x,t,'LPSTOP')
    x.sample(1<<level,False);x.sample(1<<level,False);ticket=x.cycle()[1];owner=x.owner_offer(ticket);x.acknowledge(ticket,owner,'B','avec');ck(x.fetch(ticket).phase=='ready','fresh wake');x.sample(0,False);ck(x.cycle()==('step','completed') and x.cycle()==('step','completed') and c.pk==2 and c.pc==0,'resume');counts['mixed_release_cases']+=1;recover(x,v,'warm')
print(json.dumps(dict(status='PASS',counts=dict(counts),newISAForms=0,observedClt=None,physicalClt=None),sort_keys=True))
