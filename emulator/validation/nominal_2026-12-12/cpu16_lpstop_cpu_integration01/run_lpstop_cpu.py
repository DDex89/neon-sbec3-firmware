#!/usr/bin/env python3
"""Offline synthetic LPSTOP CPU integration; externally qualified requests only."""
import argparse, hashlib, json, sys
from collections import Counter
from dataclasses import asdict
from pathlib import Path
import run_entry as entry
import run_integration as vi
import run_lpstop as lp
from cpu16sim import CPU, Halt
from cpu16frames import RawFrameCPU

ID='CPU16-G05-LPSTOP-CPU-INTEGRATION-01-20261212'
def sha(b):return hashlib.sha256(b).hexdigest()
def ck(ok,msg):
    if not ok:raise AssertionError(msg)
ROOT=Path(__file__).resolve().parent
for name,pin in entry.PINS.items():
    b=(ROOT/name).read_bytes();ck((entry.blob(b),sha(b))==pin,('core pin',name))
for name,h in {'run_lpstop.py':'67da68d19cdbcbf51093df24428bfef92fc942f469afcfd990521cfa1d123f5b','run_integration.py':'f5842342513020c71726bf47e0c61934f59b1be2e809b138d8308250fef96d71','run_entry.py':'7efb805b96f741ff216e908b1f7a9b6043f2487b3ec4d848c91ccd479f44de50'}.items():
    ck(sha((ROOT/name).read_bytes())==h,('source pin',name))
class Fixture:
    def __init__(self,c):
        self.c=c;self.t=vi.Transaction(c);self.events=[];self.stop=None
        self.phase='running';self.request=(0,False);self.revision=0;self._identity=object()
    def state(self):
        return dict(cpu=self.t.snapshot(),phase=self.phase,saved_ip=self.c._lpstop_ip,
                    stop=None if self.stop is None else asdict(self.stop),request=self.request,
                    revision=self.revision,memory=sha(self.c.mem))
    def log(self,event,**kw):self.events.append(dict(event=event,state=self.state(),**kw))
    def enter(self):
        if self.phase!='running':raise ValueError('entry phase')
        self.stop=lp.enter(self.c.ccr());self.c.step(entry.pc(self.c))
        ck(self.c.ins.mn=='LPSTOP','opcode')
        ck((self.c.suspended,self.c._lpstop_ip)==('LPSTOP',self.stop.saved_ip) if self.stop.stopped else (self.c.suspended,self.c._lpstop_ip)==(None,None),'entry projection')
        self.phase='waiting' if self.stop.stopped else 'inhibited';self.log('lpstop')
    def update(self,bits,seven=False):
        if self.phase!='waiting':raise ValueError('request phase')
        lp.decide(self.stop,bits,seven,live_ccr=self.c.ccr())
        self.request=(bits,seven);self.revision+=1;self.log('request')
    def offer(self):
        d=lp.decide(self.stop,*self.request,live_ccr=self.c.ccr())
        self.log('offer',decision=d);return (self._identity,self.revision,d)
    def wake(self,o):
        c=self.c
        if self.phase!='waiting' or c.suspended!='LPSTOP' or c._lpstop_ip!=self.stop.saved_ip:
            raise ValueError('wake phase')
        d=lp.decide(self.stop,*self.request,live_ccr=c.ccr())
        if o!=(self._identity,self.revision,d) or d[0]!='wake_admitted' or ((c.ccr()>>5)&7)!=self.stop.saved_ip:
            raise ValueError('wake admission')
        # Isolated host transition, not a clock restart or actual SIM bus cycle.
        c.suspended=None;c._lpstop_ip=None;self.t.start(d[1]);self.phase='iack';self.log('wake',level=d[1])
    def ack(self,kind):
        if self.phase!='iack':raise ValueError('ack phase')
        self.t.ack(kind)
        if self.t.s.phase=='await_fetch':self.phase='fetch'
        self.log('ack',kind=kind)
    def fetch(self):
        if self.phase!='fetch':raise ValueError('fetch phase')
        self.t.fetch();ck(self.t.s.phase=='ready','fixture vector');self.phase='handler';self.log('fetch')
    def step(self,mn):
        if self.phase=='handler':self.t.step(mn)
        elif self.phase in ('returned','inhibited'):
            self.c.step(entry.pc(self.c));ck(self.c.ins.mn==mn,'mainline')
        else:raise ValueError('dispatch phase')
        if mn=='RTI':self.phase='returned'
        self.log('step',mnemonic=mn)
    def reject(self,fn,reason,exc=ValueError):
        before=self.state()
        try:fn()
        except exc:pass
        else:raise AssertionError(('unexpected admission',reason))
        ck(self.state()==before,('side effect',reason));self.log('reject',reason=reason)

def qualify(report):
    rows=[]
    for cls in (CPU,RawFrameCPU):
        class Traced(cls):
            def __init__(self):super().__init__(b'');self.trace=[]
            def ww(self,a,v):super().ww(a,v);self.trace.append(['write',a&0xfffff,v&0xffff])
            def rw(self,a):
                v=super().rw(a);self.trace.append(['read',a&0xfffff,v]);return v
        for ip in range(8):
            for case in ('irq1','irq2','irq3','irq4','irq5','irq6','inhibited','irq7','withdrawn','multiple'):
                c=Traced();p=0x1fffe;nextpc=0x20000;sp=0x90000;h=0x3000
                c.jump(p);c.set_ccr(0x1101|(ip<<5)|(0x8000 if case=='inhibited' else 0));c.set20('S',sp)
                c.d=0x1234;c.e=0xabcd;c.mem[p:p+4]=bytes.fromhex('27f1274c');c.mem[h:h+4]=bytes.fromhex('274c2777')
                for l in range(1,7):c.mem[2*(16+l):2*(16+l)+2]=h.to_bytes(2,'big')
                x=Fixture(c);initial=x.state();x.enter();saved=c.ccr()
                ck(entry.pc(c)==nextpc and entry.sp(c)==sp and c.steps==1 and not c.trace and sha(c.mem)==initial['memory'],'entry no frame')
                if case=='inhibited':
                    x.reject(lambda:x.wake(None),'not_stopped');x.step('NOP');ck(c.steps==2 and entry.pc(c)==nextpc+2,'inhibited mainline');outcome='inhibited'
                else:
                    x.reject(lambda:c.step(nextpc),'core_stopped',Halt);x.reject(lambda:x.step('NOP'),'stopped_dispatch')
                    x.update(0);old=x.offer();x.reject(lambda:x.wake(old),'no_request')
                    bits=1<<int(case[-1]) if case.startswith('irq') and case!='irq7' else 0x7e
                    x.update(bits,case=='irq7');o=x.offer();x.reject(lambda:x.wake(old),'stale_offer')
                    if case=='withdrawn':
                        x.update(0);x.reject(lambda:x.wake(o),'withdrawn_offer');o=x.offer()
                    l=max((n for n in range(1,7) if bits&(1<<n) and n>ip),default=None)
                    if case in ('irq7','withdrawn'):l=None
                    if l is None:
                        x.reject(lambda:x.wake(o),'not_admitted');x.reject(lambda:c.step(nextpc),'still_stopped',Halt)
                        ck(c.suspended=='LPSTOP' and c._lpstop_ip==ip and c.steps==1 and not c.trace and sha(c.mem)==initial['memory'],'held stop')
                        outcome={'irq7':'irq7_deferred','withdrawn':'withdrawn'}.get(case,'masked')
                    else:
                        x.wake(o);trace=[['write',sp,6],['write',sp-2,saved]]
                        ck(c.trace==trace and c.steps==1 and c._lpstop_ip is None and c.suspended is None and entry.sp(c)==sp-4,'wake frame')
                        x.reject(lambda:x.wake(o),'duplicate_wake');x.reject(x.fetch,'early_fetch');x.reject(lambda:x.step('NOP'),'early_dispatch')
                        before=x.state();x.ack('pending');ck(before==x.state(),'pending invariant');x.ack('avec');ck(c.trace==trace,'logical ack no read')
                        x.reject(lambda:x.ack('avec'),'duplicate_ack');x.fetch();trace.append(['read',2*(16+l),h]);ck(c.trace==trace and entry.pc(c)==h,'handler')
                        x.reject(x.fetch,'duplicate_fetch');x.step('NOP');x.step('RTI');trace.extend([['read',sp-2,saved],['read',sp,6]])
                        ck((entry.pc(c),entry.sp(c),c.ccr(),c.steps)==(nextpc,sp,saved,3),'RTI restore')
                        x.step('NOP');ck(entry.pc(c)==nextpc+2 and c.steps==4 and c.trace==trace,'resume');outcome='returned'
                ck(x.state()['cpu']['registers']==initial['cpu']['registers'],'registers')
                rows.append(dict(cpu=cls.__name__,ip=ip,case=case,outcome=outcome,initial=initial,events=x.events,final=x.state()))
                (report/'partial.json').write_text(json.dumps(rows)+'\n');print('PASS',cls.__name__,ip,case,outcome,flush=True)
    pairs={}
    for r in rows:
        key=(r['ip'],r['case']);v={k:x for k,x in r.items() if k!='cpu'}
        if key in pairs:ck(pairs[key]==v,('pair',key))
        else:pairs[key]=v
    ck(len(pairs)==80,'pair count')
    events=[e for r in rows for e in r['events']];totals=dict(Counter(e['event'] for e in events))
    totals.update(cases=len(rows),events=len(events),outcomes=dict(Counter(r['outcome'] for r in rows)))
    ck(totals['outcomes']==dict(returned=54,masked=58,inhibited=16,irq7_deferred=16,withdrawn=16),'outcomes')
    return rows,totals
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--report',type=Path,required=True);a=p.parse_args();a.report.mkdir(parents=True,exist_ok=True)
    ck(not (a.report/'native.json').exists(),'refuse overwrite');rows,totals=qualify(a.report)
    d=dict(id=ID,status='PASS',firmwareRevision=entry.REV,corePins=entry.PINS,runnerSha256=sha(Path(__file__).read_bytes()),python=sys.version,totals=totals,cases=rows,newISAForms=0,physicalWakeCount=0)
    (a.report/'native.json').write_text(json.dumps(d,indent=2)+'\n');(a.report/'partial.json').unlink();print(ID,'PASS',totals)
