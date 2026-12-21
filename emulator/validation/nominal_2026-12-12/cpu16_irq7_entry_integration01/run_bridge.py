#!/usr/bin/env python3
"""Synthetic running-boundary IRQ7 selection -> entry -> handler -> RTI."""
import argparse, hashlib, json, subprocess, sys, tempfile
from dataclasses import asdict, replace
from pathlib import Path
import run_arbitration as arb
import run_entry as entry

ID='CPU16-G05-IRQ7-ENTRY-INTEGRATION-01-20261212'
PINS={'run_arbitration.py':'9e54115fca085fbd0663528c9df742258bc8344f7d4c1b35d09eae6ab9a68338',
      'run_entry.py':'7efb805b96f741ff216e908b1f7a9b6043f2487b3ec4d848c91ccd479f44de50'}
def ck(ok,msg):
    if not ok:raise AssertionError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
for name,h in PINS.items():
    ck(sha((Path(__file__).resolve().parent/name).read_bytes())==h,('pin',name))

class Bridge:
    """Serialized host adapter; supplied handler, no IACK or wake.
    Unexpected dispatch exception poisons this instance; no rollback claim."""
    def __init__(self,c,epoch):
        self.c=c
        self.a=arb.Arbiter(arb.Snapshot(epoch,arb.mask.begin_epoch(epoch),
            arb.nmi.begin(epoch,self.ip()),c.ccr(),mode=c.suspended or 'running'))
        self.events=[];self.poisoned=False
    def ip(self):return (self.c.ccr()>>5)&7
    def state(self):
        c=self.c
        return dict(pc=entry.pc(c),sp=entry.sp(c),ccr=c.ccr(),steps=c.steps,
            mode=c.suspended,registers=[c.d,c.e,c.ix,c.iy,c.iz,c.k()],
            trace=list(c.trace),reads=sorted(c.reads),writes=sorted(c.writes),
            recognition=asdict(self.a.snapshot),boundary=self.a.boundary,
            revision=self.a.revision,closed=self.a.closed,poisoned=self.poisoned)
    def log(self,event,**kw):
        self.events.append(dict(event=event,state=self.state(),**kw))
    def pin(self,bits,seven):
        self.a.refresh(arb.sample(self.a.snapshot,bits,seven))
        self.log('sample',bits=bits,seven=seven)
    def ready(self,bits=0x42):
        self.pin(0,False);self.pin(bits,True);self.pin(bits,True)
    def offer(self,level):
        o=self.a.offer()
        ck(o.level==level,('offer',level,o))
        self.log('offer',level=o.level,candidates=o.candidates,blockers=o.blockers,
            token=[o.boundary,o.revision])
        return o
    def accept(self,o,handler):
        c=self.c;s=self.a.snapshot
        if (self.poisoned or o!=self.a.offer() or o.level!=7 or
            s.mode!='running' or s.window!='boundary' or s.fault or
            c.suspended is not None or c.ccr()!=s.ccr or entry.pc(c)&1 or
            type(handler) is not int or not 0<=handler<=0xfffe or handler&1):
            raise ValueError('IRQ7 entry precondition')
        old=(entry.pc(c),entry.sp(c),c.ccr(),c.steps)
        raw=(old[0]+6)&0xfffff;word=(old[2]&0xfff0)|(raw>>16)
        trace=len(c.trace)
        ck(self.a.commit(o)==7,'selected level')
        try:
            entry.enter_accepted_irq7(c,handler)
            # IP rise is an entry transition, NOT a completed instruction.
            s=self.a.snapshot
            self.a.refresh(replace(s,ccr=c.ccr(),n=replace(s.n,ip=7),
                                   window='first_handler_instruction'))
            ck((entry.pc(c),entry.sp(c),c.ccr(),c.steps)==
               (handler,old[1]-4,(old[2]&0xff10)|0xe0,old[3]),'entry state')
            ck(c.trace[trace:]==[['write',old[1],raw&0xffff],['write',old[1]-2,word]],'entry trace')
            ck(self.a.snapshot.m==s.m and self.a.snapshot.n.retired==s.n.retired and
               self.a.boundary==o.boundary and self.a.closed,'entry counted as retirement')
        except Exception:
            self.poisoned=True
            self.log('entry_error',handler=handler)
            raise
        self.log('entry',handler=handler,token=[o.boundary,o.revision],before=list(old))
    def reject(self,o,handler,reason):
        before=self.state();digest=sha(self.c.mem)
        try:self.accept(o,handler)
        except ValueError:pass
        else:raise AssertionError(('unexpected acceptance',reason))
        ck(self.state()==before and sha(self.c.mem)==digest,'rejection changed state')
        self.log('reject',reason=reason,token=[o.boundary,o.revision],handler=handler,
                 memoryBefore=digest,memoryAfter=sha(self.c.mem))
    def step(self,mn,expected_pc,expected_ip):
        ck(not self.poisoned,'poisoned session')
        c=self.c;s=self.a.snapshot
        ck(not s.fault and s.ccr==c.ccr() and c.suspended is None,'step precondition')
        before=[entry.pc(c),entry.sp(c),c.ccr(),c.steps]
        c.step(entry.pc(c))
        ck(c.ins.mn==mn and entry.pc(c)==expected_pc and self.ip()==expected_ip and
           c.steps==before[3]+1,('instruction',mn,expected_pc))
        nxt=arb.retire(s,mn,self.ip())
        self.a.advance(replace(nxt,ccr=c.ccr(),window='boundary'),boundary=self.a.boundary+1)
        ck(self.a.snapshot.m.completed==self.a.snapshot.n.retired==c.steps and
           not self.a.closed,'retirement count')
        self.log('step',mnemonic=mn,before=before)

def qualify(report):
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    rows=[]
    for cls in (CPU,RawFrameCPU):
        class Traced(cls):
            def __init__(self):
                super().__init__(b'');self.trace=[]
            def ww(self,a,v):
                super().ww(a,v);self.trace.append(['write',a&0xfffff,v&0xffff])
            def rw(self,a):
                v=super().rw(a);self.trace.append(['read',a&0xfffff,v]);return v
        def make(ip=0,epoch='e1',mode=None):
            c=Traced();c.jump(0x1fffc);c.set_ccr(0x1101|(ip<<5))
            c.set20('S',0x90000);c.d=0x1234;c.e=0xabcd;c.suspended=mode
            for h in (0x3000,0x4000):c.mem[h:h+4]=bytes.fromhex('274c2777')
            return Bridge(c,epoch)
        def enter(x,h=0x3000):x.accept(x.offer(7),h)
        def finish(x,h=0x3000,ret=0x1fffc,ip=0,stack=0x90000):
            x.step('NOP',h+2,7);x.step('RTI',ret,ip)
            ck(entry.sp(x.c)==stack,'return stack')
        def done(name,x):
            rows.append(dict(cpu=cls.__name__,case=name,events=x.events,final=x.state()))
            (report/'partial.json').write_text(json.dumps(rows,indent=2)+'\n')
            print('PASS',cls.__name__,name,flush=True)

        x=make();x.ready();o=x.offer(7);x.accept(o,0x3000);x.reject(o,0x3000,'consumed')
        finish(x);ck(x.a.snapshot.n.pending,'held IRQ7 after IP drop')
        enter(x);x.pin(0,False);finish(x);x.offer(None)
        done('held_ip_drop',x)

        x=make(7);x.ready();enter(x);finish(x,ip=7)
        x.reject(x.offer(None),0x3000,'held_at_ip7')
        done('held_ip7',x)

        x=make();x.ready();enter(x);x.ready()
        x.reject(x.offer(None),0x4000,'first_handler_boundary')
        x.step('NOP',0x3002,7);enter(x,0x4000)
        finish(x,0x4000,0x3002,7,0x8fffc)
        x.pin(0,False);x.step('RTI',0x1fffc,0)
        ck(entry.sp(x.c)==0x90000,'nested return stack')
        done('nested_reassert',x)

        x=make();x.pin(0,False);x.pin(0x42,False);x.pin(0x42,False)
        stale=x.offer(6);x.pin(0x42,True);x.pin(0x42,True)
        x.reject(stale,0x3000,'stale_priority');enter(x);x.pin(0,False);finish(x)
        done('stale_priority',x)

        x=make();x.pin(0x42,False);x.pin(0x42,False)
        x.reject(x.offer(6),0x3000,'maskable_out_of_scope')
        ck(x.offer(6).level==6 and not x.a.closed,'lower offer consumed')
        done('lower_only',x)

        x=make();x.ready();o=x.offer(7)
        x.reject(o,0x3001,'invalid_handler');x.accept(o,0x3000)
        x.pin(0,False);finish(x)
        done('invalid_handler',x)

        x=make(mode='WAI');x.ready()
        x.reject(x.offer(7),0x3000,'wake_out_of_scope')
        ck(x.c.suspended=='WAI','unexpected wake')
        done('suspended',x)

        x=make();x.ready();x.a.refresh(replace(x.a.snapshot,fault=True))
        x.log('fault_guard',synthetic=True)
        x.reject(x.offer(None),0x3000,'fault_latched')
        done('fault_guard',x)

        old=make();old.ready();o=old.offer(7)
        x=make(epoch='e2');x.ready();x.reject(o,0x3000,'foreign_epoch')
        enter(x);x.pin(0,False);finish(x)
        done('fresh_session',x)

    events=[e for row in rows for e in row['events']]
    counts={k:sum(e['event']==k for e in events) for k in
            ('entry','step','reject','sample','offer','fault_guard')}
    ck(len(rows)==18 and counts['entry']==16 and counts['step']==32 and
       counts['reject']==18,counts)
    return rows,counts

def main():
    p=argparse.ArgumentParser();p.add_argument('--firmware-repo',type=Path,required=True)
    p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    a.report.mkdir(parents=True,exist_ok=True)
    ck(not (a.report/'native.json').exists(),'refuse overwrite')
    with tempfile.TemporaryDirectory(prefix='cpu16_bridge_') as t:
        for name,pin in entry.PINS.items():
            b=subprocess.check_output(['git','-C',str(a.firmware_repo),'show',f'{entry.REV}:tools/{name}'])
            ck((entry.blob(b),sha(b))==pin,('core pin',name));(Path(t)/name).write_bytes(b)
        sys.path.insert(0,t);rows,counts=qualify(a.report)
        for name in ('cpu16','cpu16sim','cpu16frames'):
            ck(Path(sys.modules[name].__file__).resolve().parent==Path(t).resolve(),'import pin')
    result=dict(id=ID,status='PASS',firmwareRevision=entry.REV,corePins=entry.PINS,
        runnerSha256=sha(Path(__file__).read_bytes()),pins=PINS,python=sys.version,
        totals=counts,cases=rows,newISAForms=0,iackCount=0,vectorFetchCount=0,
        hardwareWakeCount=0,nominalClt=None,observedClt=None,physicalClt=None,rom=None)
    (a.report/'native.json').write_text(json.dumps(result,indent=2)+'\n')
    (a.report/'partial.json').unlink()
    print(ID,'PASS',counts)
if __name__=='__main__':main()
