#!/usr/bin/env python3
"""Offline CPU16 reset projection and host epoch integration fixture."""
import argparse, hashlib, json, subprocess, sys, tempfile
from collections import Counter
from dataclasses import asdict, replace
from pathlib import Path

ID='CPU16-G05-RESET-CPU-INTEGRATION-01-20261212'
PINS={'run_reset.py':'3e31af153ced9bf53c126a551d4caac0191ae1abd60d197599b5a33cbd978a9d',
      'run_composite.py':'937c109948e90b163ea90283ba58dfd0ba2653a8af775cf1f40b17f28df86075'}
def sha(b):return hashlib.sha256(b).hexdigest()
def ck(ok,msg):
    if not ok:raise AssertionError(msg)
for name,h in PINS.items():ck(sha(Path(__file__).with_name(name).read_bytes())==h,('pin',name))
import run_reset as reset
import run_composite as comp
import run_entry as entry
import run_iarb as iarb
import run_ownership as ownership
import run_unified as unified

class VectorFault(Exception):pass

class ResetFixture:
    """Serialized fixture boundary; raw CPU and old adapters are not public APIs."""
    def __init__(self,c,old):
        self.c=c;self.old=old;self.new=None;self.r=None;self.events=[];self.archive=None
    def state(self):
        c=self.c
        return dict(reset=None if self.r is None else asdict(self.r),pc=entry.pc(c),sp=entry.sp(c),
                    iz=c.iz,k=c.k(),ccr=c.ccr(),steps=c.steps,suspended=c.suspended,
                    registers=[c.d,c.e,c.ix,c.iy],trace=list(c.trace),reads=sorted(c.reads),
                    writes=sorted(c.writes),memory=sha(c.mem),
                    new=None if self.new is None else self.new.state())
    def log(self,event,**kw):self.events.append(dict(event=event,state=self.state(),**kw))
    def assert_reset(self,kind):
        if self.r is not None:raise ValueError('reset already in progress')
        c=self.c;self.archive=self.old.state()
        self.r=reset.assertion(2,kind,c.ccr(),65535)
        # Preserve archived history; steps is a NEW epoch counter, not rollback.
        self.old=None
        c.set_ccr(self.r.ccr);c.set_k(0);c.sk=0
        c.suspended=None;c._lpstop_ip=None;c.steps=0
        self.log('assert')
    def release(self):
        if self.r is None:raise ValueError('no reset')
        self.r=reset.release(self.r);self.log('release')
    def vector(self,address):
        r=self.r
        if r is None or r.phase!='vectors' or type(address) is not int or address!=reset.ADDR[len(r.words)]:
            raise ValueError('vector admission')
        try:w=self.c.rw(address)
        except VectorFault:self.r=reset.read(r,address,fault=True);self.log('vector',address=address,word=None);return
        self.r=reset.read(r,address,w);self.log('vector',address=address,word=w)
    def commit(self):
        if self.new is not None:raise ValueError('already committed')
        p=reset.projection(self.r);c=self.c
        c.set_k(p['k']);c.set20('S',p['sp']);c.iz=p['iz'];c.set_ccr(p['ccr']);c.jump(p['pc'])
        self.new=unified.Unified(c,'reset-e2')
        self.new.a.refresh(replace(self.new.a.snapshot,known=p['known']))
        self.log('commit')
    def step_nop(self):
        if self.new is None or self.r.phase!='ready' or self.r.known!=65535:
            raise ValueError('no fully known admitted CPU epoch')
        c=self.c;s=self.new.a.snapshot;before=entry.pc(c)
        c.step(before);ck(c.ins.mn=='NOP','fixture instruction')
        n=unified.arb.retire(s,'NOP',self.new.ip())
        self.new.a.advance(replace(n,ccr=c.ccr(),window='boundary'),boundary=self.new.a.boundary+1)
        self.log('step')
    def reject(self,fn,reason):
        before=self.state()
        try:fn()
        except ValueError:pass
        else:raise AssertionError(('unexpected admission',reason))
        ck(self.state()==before,('rejection changed state',reason));self.log('reject',reason=reason)

def qualify(report):
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    rows=[]
    contexts=('idle','offered','await_iack','await_fetch','handler','retired','blocked')
    faults=('fault0','fault2','fault4','fault6')
    invalid=('reserved','odd_pc','odd_sp')
    for cls in (CPU,RawFrameCPU):
        class Traced(cls):
            def __init__(self):
                super().__init__(b'');self.trace=[];self.fail_address=None
            def ww(self,a,v):
                super().ww(a,v);self.trace.append(['write',a&0xfffff,v&0xffff])
            def rw(self,a):
                if a==self.fail_address:
                    self.trace.append(['read_fault',a&0xfffff,None]);raise VectorFault()
                v=super().rw(a);self.trace.append(['read',a&0xfffff,v]);return v
        for kind in ('warm','por'):
            for name in contexts+faults+invalid:
                c=Traced();c.jump(0x1fffc);c.set_ccr(0x5501);c.set20('S',0x90000)
                c.d=0x1234;c.e=0xabcd;c.ix=0x3456;c.iy=0x789a;c.set_k(0x1234)
                words=[0x0a92,0x1000,0x2000,0x3456]
                if name=='reserved':words[0]|=0xf000
                if name=='odd_pc':words[1]|=1
                if name=='odd_sp':words[2]|=1
                for a,w in zip(reset.ADDR,words):c.mem[a:a+2]=w.to_bytes(2,'big')
                c.mem[0x21000:0x21002]=bytes.fromhex('274c')
                c.mem[0x2e:0x30]=bytes.fromhex('3000')
                c.mem[0x3000:0x3004]=bytes.fromhex('274c2777')
                old=comp.Composite(c);irq=None;token=None
                modules=(iarb.Module('A',7,2,True),iarb.Module('B',7,12,True))
                if name in contexts[1:]:
                    old.ready(7);irq=old.u.a.offer()
                if name in contexts[2:]:
                    old.start(7,modules);token=old.active().offer()
                    if name=='blocked':old.respond(token,'B','device',55)
                    elif name in ('await_fetch','handler','retired'):
                        old.respond(token,'B','avec')
                        if name in ('handler','retired'):old.fetch()
                        if name=='retired':old.step('NOP',0x3002,7)
                if name in faults:c.fail_address=int(name[5:])
                x=ResetFixture(c,old);initial=x.state();oldccr=c.ccr()
                before=old.state();x.assert_reset(kind)
                ck(x.archive==before and x.old is None,'archive/epoch boundary')
                ck(c.ccr()==((oldccr&0x7f00) if kind=='warm' else 0)|0x80e0,'assert CCR')
                ck(c.k()==0 and c.sk==0 and c.steps==0,'assert state')
                x.reject(lambda:x.vector(0),'before_release');x.reject(x.step_nop,'asserted_step')
                x.release();x.reject(x.release,'duplicate_release')
                x.reject(lambda:x.vector(2),'out_of_order')
                for a in reset.ADDR:
                    x.vector(a)
                    if x.r.phase=='blocked':break
                expected_fault=name in faults+invalid
                ck((x.r.phase=='blocked')==expected_fault,'terminal phase')
                n=int(name[5:])//2 if name in faults else 4
                ck(tuple(x.r.words)==tuple(words[:n]),'successful word prefix')
                reads=[['read',a,w] for a,w in zip(reset.ADDR[:n],words[:n])]
                if name in faults:reads.append(['read_fault',int(name[5:]),None])
                ck(c.trace[len(initial['trace']):]==reads,'reset-only vector trace')
                ck(sha(c.mem)==initial['memory'] and sorted(c.writes)==initial['writes'],'no reset writes')
                if expected_fault:
                    x.reject(x.commit,'blocked_commit');x.reject(x.step_nop,'blocked_step')
                    x.reject(lambda:x.vector(0),'blocked_vector')
                    ck(x.new is None and c.steps==0,'blocked dispatch')
                else:
                    x.commit();p=reset.projection(x.r)
                    ck((entry.pc(c),entry.sp(c),c.iz,c.k(),c.ccr())==(0x21000,0x92000,0x3456,10,p['ccr']),'CPU projection')
                    ck(x.new.a.snapshot.known==p['known'] and x.new.a.boundary==0 and c.steps==0,'new epoch')
                    ck(not x.new.frames and x.new.a.snapshot.m.completed==0 and x.new.a.snapshot.n.retired==0,'no inherited IRQ')
                    x.reject(x.commit,'duplicate_commit')
                    if irq is not None:
                        x.reject(lambda:x.new.a.commit(irq),'old_irq_offer')
                    if token is not None:
                        # New ownership probe tests identity rejection; no IRQ is dispatched.
                        probe=ownership.Ownership(7,modules);s=probe.snapshot()
                        try:probe.respond(token,'B','avec')
                        except ValueError:pass
                        else:raise AssertionError('old IARB offer accepted')
                        ck(probe.snapshot()==s,'old owner mutation')
                        x.log('owner_probe')
                    if kind=='warm':
                        x.step_nop();ck(entry.pc(c)==0x21002 and c.steps==x.new.a.boundary==1,'first real NOP')
                    else:x.reject(x.step_nop,'unknown_por_flags')
                rows.append(dict(cpu=cls.__name__,kind=kind,case=name,initial=initial,archived=before,
                                 events=x.events,final=x.state()))
                (report/'partial.json').write_text(json.dumps(rows)+'\n')
                print('PASS',cls.__name__,kind,name,flush=True)
    events=[e for r in rows for e in r['events']]
    totals=dict(Counter(e['event'] for e in events))
    totals.update(cases=len(rows),events=len(events),blocked=sum(r['final']['reset']['phase']=='blocked' for r in rows))
    expected={'cases':56,'assert':56,'release':56,'commit':28,'blocked':28,'step':14,'owner_probe':20}
    ck(all(totals[k]==v for k,v in expected.items()),('totals',totals))
    pairs={}
    for r in rows:
        key=(r['kind'],r['case']);v={k:x for k,x in r.items() if k!='cpu'}
        if key in pairs:ck(pairs[key]==v,('cross core',key))
        else:pairs[key]=v
    ck(len(pairs)==28,'pair count')
    return rows,totals

def main():
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--firmware-repo',type=Path);g.add_argument('--core-dir',type=Path)
    p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    a.report.mkdir(parents=True,exist_ok=True);ck(not (a.report/'native.json').exists(),'refuse overwrite')
    with tempfile.TemporaryDirectory(prefix='cpu16_reset_cpu_') as t:
        for name,pin in entry.PINS.items():
            b=(a.core_dir/name).read_bytes() if a.core_dir is not None else subprocess.check_output(
                ['git','-C',str(a.firmware_repo),'show',f'{entry.REV}:tools/{name}'])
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
