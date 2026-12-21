#!/usr/bin/env python3
"""Synthetic WAI retirement -> qualified IRQ wake -> logical IACK -> RTI."""
import argparse, hashlib, json, subprocess, sys, tempfile
from dataclasses import asdict, replace
from pathlib import Path
from collections import Counter
import run_arbitration as arb
import run_integration as vi
import run_entry as entry

ID='CPU16-G05-WAI-WAKE-INTEGRATION-01-20261212'
PINS={
 'run_arbitration.py':'9e54115fca085fbd0663528c9df742258bc8344f7d4c1b35d09eae6ab9a68338',
 'run_integration.py':'f5842342513020c71726bf47e0c61934f59b1be2e809b138d8308250fef96d71',
 'run_entry.py':'7efb805b96f741ff216e908b1f7a9b6043f2487b3ec4d848c91ccd479f44de50',
}
def sha(b):return hashlib.sha256(b).hexdigest()
def ck(ok,msg):
    if not ok:raise AssertionError(msg)
for n,h in PINS.items():ck(sha(Path(__file__).with_name(n).read_bytes())==h,('pin',n))

def admitted(a,o):
    s=a.snapshot
    if s.mode!='WAI' or s.known!=0xffff or s.window!='boundary' or s.fault or o!=a.offer() or o.level is None:
        raise ValueError('WAI wake not admitted')
    # WAI glossary says higher than IP; IRQ7 is nonmaskable in general.
    # IP=7 wake interpretation remains explicitly unqualified here.
    if o.level<=((s.ccr>>5)&7):raise ValueError('wake priority not qualified')
    return o.level

class Wake:
    def __init__(self,c):
        self.c=c;self.t=vi.Transaction(c);self.events=[];self.failed=False
        self.phase='running'
        self.a=arb.Arbiter(arb.Snapshot('wai',arb.mask.begin_epoch('wai'),arb.nmi.begin('wai',self.ip()),c.ccr()))
    def ip(self):return (self.c.ccr()>>5)&7
    def state(self):
        return dict(cpu=self.t.snapshot(),phase=self.phase,failed=self.failed,
                    recognition=asdict(self.a.snapshot),boundary=self.a.boundary,
                    revision=self.a.revision,closed=self.a.closed,memorySha256=sha(self.c.mem))
    def log(self,event,**kw):self.events.append(dict(event=event,state=self.state(),**kw))
    def retire(self,mn):
        c=self.c;s=arb.retire(self.a.snapshot,mn,self.ip())
        self.a.advance(replace(s,ccr=c.ccr(),mode=c.suspended or 'running',window='boundary'),boundary=self.a.boundary+1)
        ck(self.a.snapshot.m.completed==self.a.snapshot.n.retired==c.steps,'retirement coherence')
    def wai(self):
        if self.phase!='running':raise ValueError('WAI already executed')
        self.c.step(entry.pc(self.c));ck(self.c.ins.mn=='WAI' and self.c.suspended=='WAI','actual WAI')
        self.retire('WAI');self.phase='waiting';self.log('wai')
    def sample(self,bits,seven):
        if self.failed:raise ValueError('sealed')
        self.a.refresh(arb.sample(self.a.snapshot,bits,seven));self.log('sample',bits=bits,seven=seven)
    def offer(self):
        o=self.a.offer();self.log('offer',level=o.level,candidates=o.candidates,token=[o.boundary,o.revision]);return o
    def wake(self,o):
        c=self.c
        if self.failed or self.phase!='waiting' or c.suspended!='WAI' or c.ccr()!=self.a.snapshot.ccr or entry.pc(c)&1:
            raise ValueError('invalid wake state')
        level=admitted(self.a,o)
        try:
            self.a.commit(o);c.suspended=None;self.t.start(level)
            s=self.a.snapshot
            self.a.refresh(replace(s,ccr=c.ccr(),n=replace(s.n,ip=self.ip()),mode='running',window='higher_exception'))
            self.phase='iack';self.log('wake',level=level)
        except Exception:
            self.failed=True;self.phase='sealed';self.t.poisoned=True;raise
    def ack(self,kind):
        if self.failed or self.phase!='iack':raise ValueError('not in IACK')
        self.t.ack(kind)
        if self.t.s.phase=='await_fetch':self.phase='fetch'
        elif self.t.s.phase=='blocked':self.failed=True;self.phase='sealed'
        self.log('iack',kind=kind)
    def fetch(self):
        if self.failed or self.phase!='fetch':raise ValueError('not in vector fetch')
        self.t.fetch();ck(self.t.s.phase=='ready','expected valid vector fixture')
        self.a.refresh(replace(self.a.snapshot,ccr=self.c.ccr(),window='first_handler_instruction'))
        self.phase='handler';self.log('fetch')
    def step(self,mn):
        if self.failed or self.phase not in ('handler','returned'):raise ValueError('dispatch not admitted')
        if self.phase=='handler':self.t.step(mn)
        else:self.c.step(entry.pc(self.c));ck(self.c.ins.mn==mn,'resumed opcode')
        self.retire(mn)
        if mn=='RTI':self.phase='returned'
        self.log('step',mnemonic=mn)
    def reject(self,fn,label,exc=ValueError):
        before=self.state()
        try:fn()
        except exc:pass
        else:raise AssertionError(('admitted',label))
        ck(self.state()==before,('rejection side effects',label));self.log('reject',reason=label)

def qualify(report):
    from cpu16sim import CPU,Halt
    from cpu16frames import RawFrameCPU
    rows=[]
    for cls in (CPU,RawFrameCPU):
        class Traced(cls):
            def __init__(self):super().__init__(b'');self.trace=[]
            def ww(self,a,v):super().ww(a,v);self.trace.append(['write',a&0xfffff,v&0xffff])
            def rw(self,a):
                v=super().rw(a);self.trace.append(['read',a&0xfffff,v]);return v
        for ip in range(8):
            for level in range(1,8):
                c=Traced();p=0x1fffe;nextpc=0x20000;h=0x3000;sp=0x90000
                c.jump(p);c.set_ccr(0x1101|(ip<<5));c.set20('S',sp);c.d=0x1234;c.e=0xabcd
                c.mem[p:p+4]=bytes.fromhex('27f3274c');c.mem[h:h+4]=bytes.fromhex('274c2777')
                addr=2*(16+level);c.mem[addr:addr+2]=h.to_bytes(2,'big')
                x=Wake(c);initial=x.state();x.wai();wait=x.state();saved=0x1102|(ip<<5)
                ck((entry.pc(c),entry.sp(c),c.ccr(),c.steps,c.suspended)==(nextpc,sp,saved,1,'WAI'),'WAI entry')
                ck(not c.trace and wait['memorySha256']==initial['memorySha256'],'WAI no frame')
                x.reject(lambda:c.step(nextpc),'core_suspended',Halt)
                x.reject(lambda:x.step('NOP'),'dispatch_waiting')
                bits=1<<level if level<7 else 0;seven=level==7
                x.sample(0,False);x.sample(bits,seven);stale=x.offer();ck(stale.level is None,'one sample not qualified')
                x.reject(lambda:x.wake(stale),'one_sample')
                x.sample(bits,seven);o=x.offer()
                expected=level if level>ip or level==7 else None
                ck(o.level==expected,'priority selection')
                x.reject(lambda:x.wake(stale),'stale_offer')
                if level>ip:
                    x.wake(o);ck(c.suspended is None and c.steps==1 and x.a.boundary==1,'wake not retirement')
                    trace=[['write',sp,6],['write',sp-2,saved]]
                    ck(c.trace==trace and entry.sp(c)==sp-4 and c.ccr()==(0x1100|(level<<5)),'wake frame')
                    x.reject(lambda:x.wake(o),'duplicate_wake');x.reject(x.fetch,'early_fetch');x.reject(lambda:x.step('NOP'),'early_dispatch')
                    before=x.state();x.ack('pending');ck(x.state()==before,'pending invariance')
                    x.ack('avec');ck(c.trace==trace,'logical IACK no read')
                    x.reject(lambda:x.ack('avec'),'duplicate_ack');x.fetch()
                    trace.append(['read',addr,h]);ck(c.trace==trace and entry.pc(c)==h and c.steps==1,'transfer')
                    x.reject(x.fetch,'duplicate_fetch');x.sample(0,False)
                    x.step('NOP');x.step('RTI');trace.extend([['read',sp-2,saved],['read',sp,6]])
                    ck((entry.pc(c),entry.sp(c),c.ccr(),c.steps,c.suspended)==(nextpc,sp,saved,3,None),'RTI after WAI')
                    x.step('NOP');ck(entry.pc(c)==nextpc+2 and c.steps==4 and c.trace==trace,'resume mainline')
                    outcome='returned'
                else:
                    x.reject(lambda:x.wake(o),'masked_or_deferred');x.reject(lambda:c.step(nextpc),'still_suspended',Halt)
                    ck(c.suspended=='WAI' and c.steps==1 and c.trace==[] and x.state()['memorySha256']==wait['memorySha256'],'no wake')
                    outcome='irq7_ip7_deferred' if level==7 else 'masked'
                final=x.state();ck(final['cpu']['registers']==initial['cpu']['registers'],'register preservation')
                rows.append(dict(cpu=cls.__name__,ip=ip,level=level,outcome=outcome,initial=initial,events=x.events,final=final))
                (report/'partial.json').write_text(json.dumps(rows)+'\n')
                print('PASS',cls.__name__,ip,level,outcome,flush=True)
    events=[e for row in rows for e in row['events']]
    totals=dict(Counter(e['event'] for e in events));totals.update(cases=len(rows),events=len(events),outcomes=dict(Counter(r['outcome'] for r in rows)))
    ck({k:totals[k] for k in ('cases','wai','wake','iack','fetch','step','reject')}==dict(cases=112,wai=112,wake=56,iack=112,fetch=56,step=168,reject=840),totals)
    ck(totals['outcomes']==dict(returned=56,masked=54,irq7_ip7_deferred=2),'outcomes')
    pairs={}
    for r in rows:
        key=(r['ip'],r['level']);value={k:v for k,v in r.items() if k!='cpu'}
        if key in pairs:ck(pairs[key]==value,('core pair',key))
        else:pairs[key]=value
    ck(len(pairs)==56,'pair count');return rows,totals

def main():
    p=argparse.ArgumentParser();p.add_argument('--firmware-repo',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    a.report.mkdir(parents=True,exist_ok=True);ck(not (a.report/'native.json').exists(),'refuse overwrite')
    with tempfile.TemporaryDirectory(prefix='cpu16_wai_') as t:
        for name,pin in entry.PINS.items():
            b=subprocess.check_output(['git','-C',str(a.firmware_repo),'show',f'{entry.REV}:tools/{name}'])
            ck((entry.blob(b),sha(b))==pin,('core pin',name));(Path(t)/name).write_bytes(b)
        sys.path.insert(0,t);rows,totals=qualify(a.report)
        for name in ('cpu16','cpu16sim','cpu16frames'):ck(Path(sys.modules[name].__file__).resolve().parent==Path(t).resolve(),'import pin')
    r=dict(id=ID,status='PASS',firmwareRevision=entry.REV,corePins=entry.PINS,runnerSha256=sha(Path(__file__).read_bytes()),pins=PINS,python=sys.version,totals=totals,cases=rows,newISAForms=0,physicalIackCount=0,nominalClt=None,observedClt=None,physicalClt=None,rom=None)
    (a.report/'native.json').write_text(json.dumps(r,indent=2)+'\n');(a.report/'partial.json').unlink();print(ID,'PASS',totals)
if __name__=='__main__':main()
