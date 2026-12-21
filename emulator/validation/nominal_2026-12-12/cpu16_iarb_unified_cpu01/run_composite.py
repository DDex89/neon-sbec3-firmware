#!/usr/bin/env python3
"""Synthetic composition of qualified IRQ CPU and IARB ownership adapters."""
import argparse, hashlib, json, subprocess, sys, tempfile
from collections import Counter
from dataclasses import replace
from pathlib import Path
import run_unified as unified
import run_ownership as ownership
import run_iarb as iarb
import run_entry as entry
import run_integration as integration

ID='CPU16-G05-IARB-UNIFIED-CPU-01-20261212'
PINS={'run_unified.py':'7afa2f4beff41645064b8654fb8bd5b9c7a5569460f82ff8cda2da0ee4b49f46',
      'run_ownership.py':'a2ab44fcfec701c8cc9dcc1a7b8124f58fe6c54acc8a5c448f2f469a70ae9978'}
def sha(b):return hashlib.sha256(b).hexdigest()
def ck(ok,msg):
    if not ok:raise AssertionError(msg)
for name,h in PINS.items():
    ck(sha((Path(__file__).resolve().parent/name).read_bytes())==h,('pin',name))

class Composite:
    """Test adapter, serialized inputs; not a general CPU scheduler."""
    def __init__(self,c):
        self.u=unified.Unified(c,'e1');self.owners=[];self.events=[];self.sealed=False
    def state(self):
        return dict(cpu=self.u.state(),ownership=[o.snapshot() for o in self.owners],sealed=self.sealed)
    def log(self,event,**kw):
        self.events.append(dict(event=event,state=self.state(),**kw))
    def check_pair(self):
        ck(len(self.owners)==len(self.u.frames),'frame/owner depth')
        for o,t in zip(self.owners,self.u.frames):
            ck(o.snapshot()['state']==t.snapshot()['transaction'],'IACK state divergence')
    def active(self):
        if self.sealed or not self.owners:raise ValueError('no healthy active ownership')
        self.check_pair()
        return self.owners[-1]
    def pin(self,bits,seven):
        if self.sealed:raise ValueError('sealed')
        self.u.pin(bits,seven);self.log('sample',bits=bits,seven=seven)
    def ready(self,l):
        for bits,seven in ((0,False),((1<<l) if l<7 else 0,l==7),((1<<l) if l<7 else 0,l==7)):
            self.pin(bits,seven)
    def start(self,level,modules):
        if self.sealed:raise ValueError('sealed')
        o=self.u.offer(level)
        owner=ownership.Ownership(level,modules)
        self.u.start(o)
        self.owners.append(owner)
        self.check_pair();self.log('frame',level=level)
        ck(self.u.a.boundary==self.u.c.steps,'entry retirement')
    def refresh(self,modules):
        o=self.active();o.refresh(modules);self.check_pair();self.log('refresh')
    def respond(self,token,origin,kind,number=None):
        o=self.active()
        o.respond(token,origin,kind,number)
        try:
            self.u.ack(kind,number);self.check_pair()
        except Exception:
            self.sealed=True;raise
        self.log('iack',origin=origin,kind=kind,number=number,offerRevision=token.revision)
    def fetch(self):
        o=self.active();s=o.snapshot()['state']
        if s['phase']!='await_fetch':raise ValueError('fetch phase')
        n=len(self.u.c.trace)
        try:
            self.u.fetch()
            trace=self.u.c.trace[n:]
            ck(len(trace)==1 and trace[0][1]==s['address'],'one vector word')
            op,address,word=trace[0]
            ck(op in ('read','read_fault'),'vector read kind')
            o.fetch(space='data',address=address,width=2,outcome='fault' if op=='read_fault' else 'word',word=word)
            self.check_pair()
        except Exception:
            self.sealed=True;raise
        self.log('fetch',address=address,word=word,outcome=op)
    def step(self,mn,pc,ip):
        o=self.active()
        if o.snapshot()['state']['phase']!='ready':raise ValueError('ownership not ready')
        try:
            self.u.step(mn,pc,ip)
            if mn=='RTI':self.owners.pop()
            self.check_pair()
        except Exception:
            self.sealed=True;raise
        self.log('step',mnemonic=mn)
    def reject(self,fn,reason):
        before=self.state();digest=sha(self.u.c.mem)
        try:fn()
        except ValueError:pass
        else:raise AssertionError(('unexpected admission',reason))
        ck(self.state()==before and sha(self.u.c.mem)==digest,'rejection side effect')
        self.log('reject',reason=reason,memoryBefore=digest,memoryAfter=sha(self.u.c.mem))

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
                    self.trace.append(['read_fault',a&0xfffff,None]);raise integration.SyntheticVectorFault()
                v=super().rw(a);self.trace.append(['read',a&0xfffff,v]);return v
        def handler(l):return 0x3000+16*l
        def make(ip):
            c=Traced();c.jump(0x1fffc);c.set_ccr(0x1101|(ip<<5));c.set20('S',0x90000)
            c.d=0x1234;c.e=0xabcd
            for v,h in [(16+l,handler(l)) for l in range(1,8)]+[(56,0x4000),(24,0x5000)]:
                c.mem[2*v:2*v+2]=h.to_bytes(2,'big');c.mem[h:h+4]=bytes.fromhex('274c2777')
            return Composite(c)
        def modules(l,a=2,b=12):
            return (iarb.Module('A',l,a,True),iarb.Module('B',l,b,True),
                    iarb.Module('C',l%7+1,15,True))
        def pending(x):
            o=x.active().offer();x.respond(o,None,'pending')
            x.reject(x.fetch,'pending_fetch')
            x.reject(lambda:x.step('NOP',0,0),'pending_dispatch')
            return o
        def finish(x,h,l,ret=0x1fffc,ip=0,stack=0x90000):
            x.fetch();ck(entry.pc(x.u.c)==h,'handler')
            x.step('NOP',h+2,l);x.step('RTI',ret,ip)
            ck(entry.sp(x.u.c)==stack,'stack restored')
        def done(name,l,x):
            rows.append(dict(cpu=cls.__name__,case=name,level=l,events=x.events,final=x.state()))
            (report/'partial.json').write_text(json.dumps(rows)+'\n')
            print('PASS',cls.__name__,l,name,flush=True)
        for l in range(1,8):
            for name in ('owner_device','withdrawal_avec','zero_spurious','duplicate','mixed','empty','reserved'):
                x=make(l-1);m=modules(l,0,0) if name=='zero_spurious' else modules(l,1,1) if name=='duplicate' else modules(l,0,1) if name=='mixed' else modules(l)
                x.ready(l);x.start(l,m);token=pending(x)
                if name=='owner_device':
                    x.reject(lambda:x.respond(token,'A','device',56),'loser_response')
                    x.reject(lambda:x.respond(token,'C','device',56),'other_level_response')
                    foreign=ownership.Ownership(l,m).offer()
                    x.reject(lambda:x.respond(foreign,'B','device',56),'foreign_token')
                    x.respond(token,'B','device',56)
                    ck(x.active().snapshot()['modules']==[ownership.asdict(v) for v in m],'requests preserved')
                    x.reject(lambda:x.respond(token,'B','device',56),'duplicate_response')
                    x.pin(0,False);finish(x,0x4000,l,ip=l-1)
                elif name=='withdrawal_avec':
                    x.refresh((m[0],replace(m[1],asserted=False),m[2]))
                    x.reject(lambda:x.respond(token,'B','avec'),'stale_token')
                    new=x.active().offer();ck(new.decision.owner=='A','new owner')
                    x.reject(lambda:x.respond(new,'B','avec'),'withdrawn_owner')
                    x.respond(new,'A','avec');x.pin(0,False);finish(x,handler(l),l,ip=l-1)
                elif name=='zero_spurious':
                    x.reject(lambda:x.respond(token,'A','device',56),'zero_owner_response')
                    x.respond(token,None,'berr');x.pin(0,False);finish(x,0x5000,l,ip=l-1)
                elif name=='reserved':
                    x.respond(token,'B','device',55)
                    ck(x.u.a.snapshot.fault,'blocked vector')
                    x.reject(x.fetch,'blocked_fetch');x.reject(lambda:x.step('NOP',0,0),'blocked_dispatch')
                else:
                    if name=='empty':
                        x.refresh(tuple(replace(v,asserted=False) for v in m));x.pin(0,False);token=x.active().offer()
                    expected={'duplicate':'duplicate_positive_blocked','mixed':'mixed_zero_blocked','empty':'empty_unqualified'}[name]
                    ck(token.decision.outcome==expected,'unsupported class')
                    x.reject(lambda:x.respond(token,None,'berr'),'unqualified_spurious')
                    x.reject(lambda:x.respond(token,'B','device',56),'unqualified_owner')
                    x.reject(lambda:x.step('NOP',0,0),'unqualified_dispatch')
                    ck(x.u.c.steps==0 and entry.sp(x.u.c)==0x8fffc,'pending frame')
                done(name,l,x)
        x=make(0);m=modules(3);x.ready(3);x.start(3,m);o=pending(x);x.respond(o,'B','avec');x.fetch()
        x.step('NOP',handler(3)+2,3)
        outer=x.owners[0].snapshot()
        x.ready(7);x.start(7,modules(7));q=pending(x)
        x.reject(lambda:x.respond(o,'B','avec'),'outer_token')
        x.respond(q,'B','avec');x.pin(0,False);finish(x,handler(7),7,handler(3)+2,3,0x8fffc)
        ck(x.owners[0].snapshot()==outer,'outer ownership changed')
        x.step('RTI',0x1fffc,0);ck(not x.owners and entry.sp(x.u.c)==0x90000,'nested return')
        done('nested',7,x)
    events=[e for r in rows for e in r['events']]
    totals=dict(Counter(e['event'] for e in events))
    totals.update(cases=len(rows),events=len(events),terminal=sum(e['event']=='iack' and e['kind']!='pending' for e in events),
                  ready=sum(e['event']=='fetch' and e['state']['ownership'][-1]['state']['phase']=='ready' for e in events))
    ck({k:totals[k] for k in ('cases','frame','terminal','fetch','ready','step')}==
       dict(cases=100,frame=102,terminal=60,fetch=46,ready=46,step=92),totals)
    pairs={}
    for r in rows:
        key=(r['case'],r['level']);v={k:x for k,x in r.items() if k!='cpu'}
        if key in pairs:ck(pairs[key]==v,('cpu pair',key))
        else:pairs[key]=v
    ck(len(pairs)==50,'pairs')
    return rows,totals

def main():
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--firmware-repo',type=Path);g.add_argument('--core-dir',type=Path)
    p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    a.report.mkdir(parents=True,exist_ok=True);ck(not (a.report/'native.json').exists(),'refuse overwrite')
    with tempfile.TemporaryDirectory(prefix='cpu16_iarb_cpu_') as t:
        for name,pin in entry.PINS.items():
            b=(a.core_dir/name).read_bytes() if a.core_dir is not None else subprocess.check_output(['git','-C',str(a.firmware_repo),'show',f'{entry.REV}:tools/{name}'])
            ck((entry.blob(b),sha(b))==pin,('core pin',name));(Path(t)/name).write_bytes(b)
        sys.path.insert(0,t);rows,totals=qualify(a.report)
        for name in ('cpu16','cpu16sim','cpu16frames'):
            ck(Path(sys.modules[name].__file__).resolve().parent==Path(t).resolve(),'import pin')
    r=dict(id=ID,status='PASS',firmwareRevision=entry.REV,corePins=entry.PINS,pins=PINS,
           runnerSha256=sha(Path(__file__).read_bytes()),python=sys.version,totals=totals,cases=rows,
           newISAForms=0,physicalIackCount=0,hardwareWakeCount=0,nominalClt=None,observedClt=None,physicalClt=None,rom=None)
    (a.report/'native.json').write_text(json.dumps(r,indent=2)+'\n')
    (a.report/'partial.json').unlink();print(ID,'PASS',totals)
if __name__=='__main__':main()
