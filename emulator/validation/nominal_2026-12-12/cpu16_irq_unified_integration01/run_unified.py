#!/usr/bin/env python3
"""Synthetic running-boundary IRQ1..7 through recognition, IACK, vector and RTI."""
import argparse, hashlib, json, subprocess, sys, tempfile
from dataclasses import asdict, replace
from pathlib import Path
import run_arbitration as arb
import run_integration as iack
import run_entry as entry

ID='CPU16-G05-IRQ-UNIFIED-INTEGRATION-01-20261212'
PINS={'run_arbitration.py':'9e54115fca085fbd0663528c9df742258bc8344f7d4c1b35d09eae6ab9a68338',
      'run_integration.py':'f5842342513020c71726bf47e0c61934f59b1be2e809b138d8308250fef96d71'}
def sha(b):return hashlib.sha256(b).hexdigest()
def ck(ok,msg):
    if not ok:raise AssertionError(msg)
for name,h in PINS.items():
    ck(sha((Path(__file__).resolve().parent/name).read_bytes())==h,('pin',name))

class Unified:
    """Host-only serialized adapter; no actual hardware IACK, wake, or reset."""
    def __init__(self,c,epoch):
        self.c=c
        self.a=arb.Arbiter(arb.Snapshot(epoch,arb.mask.begin_epoch(epoch),
            arb.nmi.begin(epoch,self.ip()),c.ccr()))
        self.frames=[];self.poisoned=False;self.events=[]
    def ip(self):return (self.c.ccr()>>5)&7
    def state(self):
        c=self.c
        return dict(pc=entry.pc(c),sp=entry.sp(c),ccr=c.ccr(),steps=c.steps,
            registers=[c.d,c.e,c.ix,c.iy,c.iz,c.k()],trace=list(c.trace),
            reads=sorted(c.reads),writes=sorted(c.writes),
            recognition=asdict(self.a.snapshot),boundary=self.a.boundary,
            revision=self.a.revision,closed=self.a.closed,poisoned=self.poisoned,
            frames=[asdict(t.s) for t in self.frames])
    def log(self,event,**kw):self.events.append(dict(event=event,state=self.state(),**kw))
    def pin(self,bits,seven):
        self.a.refresh(arb.sample(self.a.snapshot,bits,seven))
        self.log('sample',bits=bits,seven=seven)
    def ready(self,bits,seven):
        self.pin(0,False);self.pin(bits,seven);self.pin(bits,seven)
    def offer(self,level):
        o=self.a.offer();ck(o.level==level,('offer',o,level))
        self.log('offer',level=o.level,candidates=o.candidates,blockers=o.blockers,token=[o.boundary,o.revision])
        return o
    def sync(self,window,fault=False):
        s=self.a.snapshot
        self.a.refresh(replace(s,ccr=self.c.ccr(),n=replace(s.n,ip=self.ip()),window=window,fault=fault))
    def start(self,o):
        c=self.c;s=self.a.snapshot
        if (self.poisoned or o!=self.a.offer() or o.level is None or s.fault or
            s.window!='boundary' or c.suspended is not None or entry.pc(c)&1 or
            c.ccr()!=s.ccr or (self.frames and self.frames[-1].s.phase!='ready')):
            raise ValueError('entry not admitted')
        before=[entry.pc(c),entry.sp(c),c.ccr(),c.steps]
        level=self.a.commit(o)
        t=iack.Transaction(c)
        try:
            t.start(level);self.frames.append(t);self.sync('higher_exception')
            ck(c.steps==before[3] and self.a.boundary==o.boundary and self.a.closed,'entry counted as retirement')
            ck(self.a.snapshot.m.completed==self.a.snapshot.n.retired==c.steps,'entry history')
        except Exception:
            self.poisoned=True;raise
        self.log('frame',level=level,token=[o.boundary,o.revision],before=before)
    def active(self):
        if self.poisoned or not self.frames:raise ValueError('no active transaction')
        return self.frames[-1]
    def ack(self,kind,number=None):
        t=self.active();t.ack(kind,number)
        if t.s.phase=='blocked':self.sync('higher_exception',True)
        self.log('iack',kind=kind,number=number)
    def fetch(self):
        t=self.active()
        try:t.fetch()
        except ValueError:raise
        except Exception:
            self.poisoned=True;raise
        phase=t.s.phase
        self.sync('first_handler_instruction' if phase=='ready' else 'higher_exception',phase=='blocked')
        self.log('fetch',phase=phase,vector=t.s.vector,address=t.s.address,handler=t.s.handler,reason=t.s.reason)
    def step(self,mn,pc,ip):
        t=self.active();s=self.a.snapshot;c=self.c
        if t.s.phase!='ready' or s.fault or c.ccr()!=s.ccr:raise ValueError('step not admitted')
        before=[entry.pc(c),entry.sp(c),c.ccr(),c.steps]
        try:
            t.step(mn)
            ck(entry.pc(c)==pc and self.ip()==ip and c.steps==before[3]+1,('retirement',mn,pc,ip))
            nxt=arb.retire(s,mn,self.ip())
            self.a.advance(replace(nxt,ccr=c.ccr(),window='boundary'),boundary=self.a.boundary+1)
            if mn=='RTI':self.frames.pop()
            ck(self.a.snapshot.m.completed==self.a.snapshot.n.retired==c.steps,'retirement history')
        except Exception:
            self.poisoned=True;raise
        self.log('step',mnemonic=mn,before=before)
    def reject(self,fn,reason):
        before=self.state();digest=sha(self.c.mem)
        try:fn()
        except ValueError:pass
        else:raise AssertionError(('unexpected admission',reason))
        ck(before==self.state() and digest==sha(self.c.mem),'rejection side effects')
        self.log('reject',reason=reason,memorySha256=digest)

def qualify(report):
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    rows=[]
    for cls in (CPU,RawFrameCPU):
        class Traced(cls):
            def __init__(self):
                super().__init__(b'');self.trace=[];self.fail_address=None
            def ww(self,a,v):
                super().ww(a,v);self.trace.append(['write',a&0xfffff,v&0xffff])
            def rw(self,a):
                if a==self.fail_address:
                    self.trace.append(['read_fault',a&0xfffff,None]);raise iack.SyntheticVectorFault()
                v=super().rw(a);self.trace.append(['read',a&0xfffff,v]);return v
        def handler(level):return 0x3000+16*level
        def make(ip=0):
            c=Traced();c.jump(0x1fffc);c.set_ccr(0x1101|(ip<<5))
            c.set20('S',0x90000);c.d=0x1234;c.e=0xabcd
            for vector,h in [(16+l,handler(l)) for l in range(1,8)]+[(56,0x4000),(24,0x5000)]:
                c.mem[vector*2:vector*2+2]=h.to_bytes(2,'big')
                c.mem[h:h+4]=bytes.fromhex('274c2777')
            return Unified(c,'e1')
        def complete(x,kind='avec',number=None,h=None):
            x.ack('pending')
            x.reject(x.fetch,'pending_fetch')
            x.reject(lambda:x.step('NOP',0,0),'pending_dispatch')
            x.ack(kind,number)
            x.fetch()
            ck(x.active().s.handler==h,'vector handler')
        def finish(x,h,pc=0x1fffc,ip=0,stack=0x90000):
            x.step('NOP',h+2,x.ip());x.step('RTI',pc,ip)
            ck(entry.sp(x.c)==stack,'return stack')
        def done(name,x):
            rows.append(dict(cpu=cls.__name__,case=name,events=x.events,final=x.state()))
            (report/'partial.json').write_text(json.dumps(rows,indent=2)+'\n')
            print('PASS',cls.__name__,name,flush=True)

        for l in range(1,8):
            for kind in ('avec','device','berr'):
                x=make(l-1)
                x.ready((1<<l) if l<7 else 0x7e,l==7)
                o=x.offer(l);x.start(o);x.reject(lambda:x.start(o),'duplicate_selection')
                x.pin(0,False)
                h=handler(l) if kind=='avec' else 0x4000 if kind=='device' else 0x5000
                complete(x,kind,56 if kind=='device' else None,h)
                x.reject(lambda:x.start(x.a.offer()),'first_handler_boundary')
                finish(x,h,ip=l-1);x.offer(None)
                ck(not x.frames,'frame leak')
                done(f'irq{l}_{kind}',x)

        x=make();x.ready(0,True);x.start(x.offer(7));complete(x,h=handler(7))
        finish(x,handler(7));ck(x.a.snapshot.n.pending,'held IRQ7 not retriggered')
        x.start(x.offer(7));x.pin(0,False);complete(x,h=handler(7));finish(x,handler(7));x.offer(None)
        done('held_irq7',x)

        x=make();x.ready(0x0e,False);x.start(x.offer(3));complete(x,h=handler(3))
        x.ready(0,True);x.reject(lambda:x.start(x.a.offer()),'first_handler_nested')
        x.step('NOP',handler(3)+2,3)
        x.start(x.offer(7));x.pin(0,False);complete(x,h=handler(7))
        finish(x,handler(7),handler(3)+2,3,0x8fffc)
        x.step('RTI',0x1fffc,0);ck(not x.frames and entry.sp(x.c)==0x90000,'nested restoration')
        done('nested_irq3_irq7',x)

        x=make();x.ready(2,False);old=x.offer(1);x.pin(0x42,False);x.pin(0x42,False)
        x.reject(lambda:x.start(old),'stale_priority');x.start(x.offer(6));x.pin(0,False)
        complete(x,h=handler(6));finish(x,handler(6));done('stale_priority',x)

        x=make(5);x.ready(0x3e,False)
        o=x.offer(None);x.reject(lambda:x.start(o),'masked_request');done('masked',x)

        for name in ('reserved','odd','fetch_fault'):
            x=make();x.ready(0x42,True);x.start(x.offer(7));x.ack('pending')
            if name=='reserved':x.ack('device',55)
            elif name=='odd':
                x.c.mem[112:114]=bytes.fromhex('3001');x.ack('device',56);x.fetch()
            else:
                x.c.fail_address=46;x.ack('avec');x.fetch()
            ck(x.active().s.phase=='blocked' and x.a.snapshot.fault and x.c.steps==0,'blocked transaction')
            x.reject(lambda:x.step('NOP',0,0),'blocked_dispatch')
            x.reject(lambda:x.start(x.a.offer()),'blocked_reentry')
            ck(entry.sp(x.c)==0x8fffc,'partial frame not preserved')
            done(name,x)

    events=[e for row in rows for e in row['events']]
    totals={k:sum(e['event']==k for e in events) for k in ('sample','offer','frame','iack','fetch','step','reject')}
    totals.update(cases=len(rows),events=len(events),
        ready=sum(e['event']=='fetch' and e['phase']=='ready' for e in events),
        blocked=sum(bool(r['final']['frames'] and r['final']['frames'][-1]['phase']=='blocked') for r in rows))
    ck({k:totals[k] for k in ('cases','frame','ready','blocked','step')}==
       dict(cases=56,frame=58,ready=52,blocked=6,step=104),totals)
    return rows,totals

def main():
    p=argparse.ArgumentParser();p.add_argument('--firmware-repo',type=Path,required=True)
    p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    a.report.mkdir(parents=True,exist_ok=True);ck(not (a.report/'native.json').exists(),'refuse overwrite')
    with tempfile.TemporaryDirectory(prefix='cpu16_unified_') as t:
        for name,pin in entry.PINS.items():
            b=subprocess.check_output(['git','-C',str(a.firmware_repo),'show',f'{entry.REV}:tools/{name}'])
            ck((entry.blob(b),sha(b))==pin,('core pin',name));(Path(t)/name).write_bytes(b)
        sys.path.insert(0,t);rows,totals=qualify(a.report)
        for name in ('cpu16','cpu16sim','cpu16frames'):
            ck(Path(sys.modules[name].__file__).resolve().parent==Path(t).resolve(),'import pin')
    result=dict(id=ID,status='PASS',firmwareRevision=entry.REV,corePins=entry.PINS,
        runnerSha256=sha(Path(__file__).read_bytes()),pins=PINS,python=sys.version,
        totals=totals,cases=rows,newISAForms=0,physicalIackCount=0,hardwareWakeCount=0,
        nominalClt=None,observedClt=None,physicalClt=None,rom=None)
    (a.report/'native.json').write_text(json.dumps(result,indent=2)+'\n')
    (a.report/'partial.json').unlink();print(ID,'PASS',totals)
if __name__=='__main__':main()
