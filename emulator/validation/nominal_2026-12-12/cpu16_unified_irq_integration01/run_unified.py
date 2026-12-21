#!/usr/bin/env python3
"""Synthetic CPU16 selected IRQ -> frame -> logical IACK -> vector -> RTI."""
import argparse, hashlib, json, subprocess, sys, tempfile
from pathlib import Path
from dataclasses import asdict, replace
import run_arbitration as arb
import run_integration as vi
import run_entry as entry

ID='CPU16-G05-UNIFIED-IRQ-INTEGRATION-01-20261212'
PINS={'run_arbitration.py':'9e54115fca085fbd0663528c9df742258bc8344f7d4c1b35d09eae6ab9a68338',
      'run_integration.py':'f5842342513020c71726bf47e0c61934f59b1be2e809b138d8308250fef96d71',
      'run_entry.py':'7efb805b96f741ff216e908b1f7a9b6043f2487b3ec4d848c91ccd479f44de50'}
def ck(ok,msg):
    if not ok:raise AssertionError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
for name,h in PINS.items():
    ck(sha((Path(__file__).resolve().parent/name).read_bytes())==h,('pin',name))

class Session:
    """Serialized host fixture. No physical IACK, wake, recovery or runtime scheduling."""
    def __init__(self,c,epoch):
        self.c=c
        self.a=arb.Arbiter(arb.Snapshot(epoch,arb.mask.begin_epoch(epoch),
             arb.nmi.begin(epoch,self.ip()),c.ccr()))
        self.active=[];self.events=[];self.failed=False
    def ip(self):return (self.c.ccr()>>5)&7
    def state(self):
        c=self.c
        return dict(pc=entry.pc(c),sp=entry.sp(c),ccr=c.ccr(),steps=c.steps,
                    registers=[c.d,c.e,c.ix,c.iy,c.iz,c.k()],trace=list(c.trace),
                    reads=sorted(c.reads),writes=sorted(c.writes),
                    recognition=asdict(self.a.snapshot),boundary=self.a.boundary,
                    revision=self.a.revision,closed=self.a.closed,failed=self.failed,
                    active=[asdict(t.s) for t in self.active])
    def log(self,event,**kw):self.events.append(dict(event=event,state=self.state(),**kw))
    def sample(self,bits,seven):
        self.a.refresh(arb.sample(self.a.snapshot,bits,seven))
        self.log('sample',bits=bits,seven=seven)
    def ready(self,bits,seven=False):
        self.sample(0,False);self.sample(bits,seven);self.sample(bits,seven)
    def offer(self,level):
        o=self.a.offer();ck(o.level==level,('offer',o,level))
        self.log('offer',level=o.level,candidates=o.candidates,blockers=o.blockers,
                 token=[o.boundary,o.revision])
        return o
    def start(self,o):
        s=self.a.snapshot;c=self.c
        if (self.failed or o!=self.a.offer() or o.level is None or s.fault or
            s.window!='boundary' or c.suspended is not None or c.ccr()!=s.ccr or entry.pc(c)&1 or
            (self.active and self.active[-1].s.phase!='ready')):
            raise ValueError('entry not admitted')
        before=self.state()
        t=vi.Transaction(c)
        level=self.a.commit(o)
        self.active.append(t)
        try:
            t.start(level)
            s=self.a.snapshot
            self.a.refresh(replace(s,ccr=c.ccr(),n=replace(s.n,ip=self.ip()),window='higher_exception'))
            ck(c.steps==before['steps'] and self.a.boundary==before['boundary'] and
               self.a.closed and self.ip()==level,'frame bookkeeping')
            raw=(before['pc']+6)&0xfffff
            ck(c.trace[len(before['trace']):]==[['write',before['sp'],raw&0xffff],
                ['write',before['sp']-2,(before['ccr']&0xfff0)|(raw>>16)]],'frame trace')
        except Exception:
            self.failed=True
            self.log('unexpected_entry_error')
            raise
        self.log('start',level=level,token=[o.boundary,o.revision])
    def current(self):
        if self.failed or not self.active:raise ValueError('no admitted entry')
        return self.active[-1]
    def block(self):
        self.failed=True
        self.a.refresh(replace(self.a.snapshot,fault=True))
    def ack(self,kind,number=None):
        t=self.current();t.ack(kind,number)
        if t.s.phase=='blocked':self.block()
        self.log('iack',kind=kind,number=number)
    def fetch(self):
        t=self.current();t.fetch()
        if t.s.phase=='blocked':self.block()
        elif t.s.phase=='ready':
            self.a.refresh(replace(self.a.snapshot,window='first_handler_instruction',ccr=self.c.ccr()))
        else:raise AssertionError('unexpected fetch phase')
        self.log('fetch')
    def step(self,mn,pc,ip):
        t=self.current()
        if t.s.phase!='ready':raise ValueError('no handler transfer')
        old=self.a.snapshot;c=self.c;steps=c.steps
        t.step(mn)
        ck((entry.pc(c),self.ip(),c.steps)==(pc,ip,steps+1),'retirement')
        nxt=arb.retire(old,mn,self.ip())
        self.a.advance(replace(nxt,ccr=c.ccr(),window='boundary'),boundary=self.a.boundary+1)
        if mn=='RTI':self.active.pop()
        ck(self.a.snapshot.m.completed==self.a.snapshot.n.retired==c.steps and not self.a.closed,'retirement accounting')
        self.log('step',mnemonic=mn)
    def reject(self,fn,reason):
        before=self.state();digest=sha(self.c.mem)
        try:fn()
        except ValueError:pass
        else:raise AssertionError(('unexpected admission',reason))
        ck(before==self.state() and digest==sha(self.c.mem),'rejection changed state')
        self.log('reject',reason=reason,memoryBefore=digest,memoryAfter=sha(self.c.mem))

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
                    self.trace.append(['read_fault',a&0xfffff,None])
                    raise vi.SyntheticVectorFault()
                v=super().rw(a);self.trace.append(['read',a&0xfffff,v]);return v
        def make(ip=0):
            c=Traced();c.jump(0x1fffc);c.set_ccr(0x1101|(ip<<5));c.set20('S',0x90000)
            c.d=0x1234;c.e=0xabcd
            for h in (0x3000,0x4000):c.mem[h:h+4]=bytes.fromhex('274c2777')
            for v in range(0x11,0x18):c.mem[2*v:2*v+2]=(0x3000).to_bytes(2,'big')
            c.mem[0x70:0x72]=(0x4000).to_bytes(2,'big')
            return Session(c,'e1')
        def dispatch(x,o,kind='avec',number=None):
            x.start(o);x.ack('pending');x.ack(kind,number);x.fetch()
            ck(x.current().s.phase=='ready','transfer')
        def done(name,x,**kw):
            rows.append(dict(cpu=cls.__name__,case=name,events=x.events,final=x.state(),**kw))
            (report/'partial.json').write_text(json.dumps(rows)+'\n')
            print('PASS',cls.__name__,name,kw,flush=True)
        for level in range(1,8):
            for ip in range(8 if level==7 else level):
                x=make(ip);bits=sum(1<<n for n in range(1,min(level,6)+1));seven=level==7
                x.ready(bits,seven);o=x.offer(level);x.start(o)
                x.reject(lambda:x.start(o),'consumed')
                x.reject(x.fetch,'before_ack')
                x.reject(lambda:x.step('NOP',0x3002,level),'before_transfer')
                old=x.state();x.ack('pending');ck(old==x.state(),'pending changed state')
                x.ack('avec')
                x.reject(lambda:x.ack('avec'),'duplicate_ack')
                x.fetch();x.reject(x.fetch,'duplicate_fetch')
                x.offer(None);x.step('NOP',0x3002,level);x.offer(None)
                x.step('RTI',0x1fffc,ip)
                expected=level if level<7 or ip<7 else None
                x.offer(expected)
                x.sample(0,False);x.offer(None)
                ck(entry.sp(x.c)==0x90000 and not x.active,'return')
                done('level_ip',x,level=level,ip=ip)
        x=make();x.ready(1<<3);stale=x.offer(3)
        x.sample((1<<3)|(1<<6),True);x.sample((1<<3)|(1<<6),True)
        x.reject(lambda:x.start(stale),'stale_priority')
        dispatch(x,x.offer(7),'device',56)
        x.sample(0,False);x.step('NOP',0x4002,7);x.step('RTI',0x1fffc,0)
        done('stale_priority',x)
        x=make();x.ready(1<<3);dispatch(x,x.offer(3))
        x.ready(1<<3,True);x.offer(None)
        x.step('NOP',0x3002,3);dispatch(x,x.offer(7),'device',56)
        x.sample(0,False);x.step('NOP',0x4002,7);x.step('RTI',0x3002,3)
        x.step('RTI',0x1fffc,0);ck(entry.sp(x.c)==0x90000 and not x.active,'nested stack')
        done('nested_3_7',x)
        for name in ('reserved','odd_handler','vector_fault'):
            x=make();x.ready(1<<6);x.start(x.offer(6))
            if name=='reserved':x.ack('device',0)
            else:
                if name=='odd_handler':x.c.mem[0x70:0x72]=b'\x30\x01'
                else:x.c.fail_address=0x70
                x.ack('device',56);x.fetch()
            ck(x.failed and x.a.snapshot.fault and x.a.closed and x.c.steps==0,'blocked entry')
            x.reject(x.fetch,'blocked_fetch');x.reject(lambda:x.step('NOP',0,0),'blocked_step')
            x.ready(1<<6,True)
            o=x.offer(None);x.reject(lambda:x.start(o),'blocked_new_irq')
            done(name,x)
    events=[e for row in rows for e in row['events']]
    totals={'cases':len(rows),'events':len(events)}
    for n in ('start','iack','fetch','step','reject','sample','offer'):
        totals[n]=sum(e['event']==n for e in events)
    totals['terminalIack']=sum(e['event']=='iack' and e['kind']!='pending' for e in events)
    totals['blocked']=sum(row['final']['failed'] for row in rows)
    ck({k:totals[k] for k in ('cases','start','terminalIack','fetch','step','blocked')}==
       dict(cases=68,start=70,terminalIack=70,fetch=68,step=128,blocked=6),totals)
    return rows,totals

def main():
    p=argparse.ArgumentParser();p.add_argument('--firmware-repo',type=Path,required=True)
    p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    a.report.mkdir(parents=True,exist_ok=True)
    ck(not (a.report/'native.json').exists(),'refuse overwrite')
    with tempfile.TemporaryDirectory(prefix='cpu16_unified_') as t:
        for name,pin in entry.PINS.items():
            b=subprocess.check_output(['git','-C',str(a.firmware_repo),'show',f'{entry.REV}:tools/{name}'])
            ck((entry.blob(b),sha(b))==pin,('core pin',name));(Path(t)/name).write_bytes(b)
        sys.path.insert(0,t);rows,totals=qualify(a.report)
        for name in ('cpu16','cpu16sim','cpu16frames'):
            ck(Path(sys.modules[name].__file__).resolve().parent==Path(t).resolve(),'import pin')
    result=dict(id=ID,status='PASS',firmwareRevision=entry.REV,corePins=entry.PINS,pins=PINS,
                runnerSha256=sha(Path(__file__).read_bytes()),python=sys.version,totals=totals,cases=rows,
                newISAForms=0,physicalIackCount=0,hardwareWakeCount=0,nominalClt=None,
                observedClt=None,physicalClt=None,rom=None)
    (a.report/'native.json').write_text(json.dumps(result,indent=2)+'\n')
    (a.report/'partial.json').unlink()
    print(ID,'PASS',totals)
if __name__=='__main__':main()
