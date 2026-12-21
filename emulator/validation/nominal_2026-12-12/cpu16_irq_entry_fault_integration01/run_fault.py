#!/usr/bin/env python3
"""Fail-closed policy for a synthetic CPU16 IRQ entry adapter, not silicon fault semantics."""
import argparse, hashlib, json, subprocess, sys, tempfile
from dataclasses import replace
from pathlib import Path
import run_unified as u
import run_entry as entry
import run_iack as contract

ID='CPU16-G05-IRQ-ENTRY-FAULT-INTEGRATION-01-20261212'
PIN='2dd772af8c71b4444b6ba70312b7cf3520dbf2fa4e58ee0624cf4efce11da66e'
def sha(b):return hashlib.sha256(b).hexdigest()
def ck(ok,msg):
    if not ok:raise AssertionError(msg)
ck(sha(Path(u.__file__).read_bytes())==PIN,'unified pin')

class InjectedFault(RuntimeError):pass

class Guarded(u.Session):
    """Admission errors are checked before side effects; unexpected errors seal session."""
    def __init__(self,c,epoch):
        super().__init__(c,epoch)
        self.failure=None
    def state(self):
        s=super().state()
        s.update(failure=self.failure,suspended=self.c.suspended,
                 transactionPoison=[t.poisoned for t in self.active],
                 memorySha256=sha(self.c.mem))
        return s
    def open(self):
        if self.failed:raise ValueError('sealed session')
    def invoke(self,stage,fn,*args):
        try:return fn(*args)
        except Exception as exc:
            # Preserve partial effects; never retry or invent architectural rollback.
            self.failed=True
            self.failure=dict(stage=stage,kind=type(exc).__name__,message=str(exc))
            for t in self.active:t.poisoned=True
            s=self.a.snapshot
            self.a.refresh(replace(s,ccr=self.c.ccr(),n=replace(s.n,ip=self.ip()),
                                   fault=True,window='higher_exception'))
            self.log('sealed')
            raise
    def sample(self,bits,seven):
        self.open()
        # Validate normalized sample before guarded operation.
        u.arb.sample(self.a.snapshot,bits,seven)
        return self.invoke('sample',super().sample,bits,seven)
    def start(self,o):
        self.open();s=self.a.snapshot;c=self.c
        if (o!=self.a.offer() or o.level is None or s.fault or s.window!='boundary' or
            c.suspended is not None or c.ccr()!=s.ccr or entry.pc(c)&1 or
            (self.active and self.active[-1].s.phase!='ready')):
            raise ValueError('entry not admitted')
        return self.invoke('frame',super().start,o)
    def ack(self,kind,number=None):
        self.open();t=self.current()
        contract.acknowledge(t.s,kind,number) # immutable validation
        return self.invoke('iack',super().ack,kind,number)
    def fetch(self):
        self.open();t=self.current()
        if t.s.phase!='await_fetch':raise ValueError('fetch not admitted')
        return self.invoke('vector',super().fetch)
    def step(self,mn,pc,ip):
        self.open();t=self.current()
        if t.s.phase!='ready':raise ValueError('step not admitted')
        return self.invoke('instruction',super().step,mn,pc,ip)

def qualify(report):
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    rows=[]
    for cls in (CPU,RawFrameCPU):
        class Traced(cls):
            def __init__(self):
                super().__init__(b'');self.trace=[];self.fail_write=None
                self.fail_read=None;self.fail_step=None;self.fail_kind=InjectedFault
            def ww(self,a,v):
                if self.fail_write and a==self.fail_write[0]:
                    partial=self.fail_write[1]
                    if partial:super().wb(a,v>>8)
                    self.trace.append(['write_fault',a,v&0xffff,partial])
                    raise InjectedFault('synthetic stack write')
                super().ww(a,v);self.trace.append(['write',a&0xfffff,v&0xffff])
            def rw(self,a):
                if a==self.fail_read:
                    self.trace.append(['read_fault',a,None])
                    raise self.fail_kind('synthetic internal read')
                v=super().rw(a);self.trace.append(['read',a&0xfffff,v]);return v
            def step(self,pc):
                if self.fail_step=='before':raise InjectedFault('before CPU step')
                super().step(pc)
                if self.fail_step=='after':raise InjectedFault('after CPU step')
        def make(epoch='e1'):
            c=Traced();c.jump(0x1fffc);c.set_ccr(0x1101);c.set20('S',0x90000)
            c.d=0x1234;c.e=0xabcd
            c.mem[0x2e:0x30]=bytes.fromhex('3000')
            c.mem[0x3000:0x3004]=bytes.fromhex('274c2777')
            x=Guarded(c,epoch);x.ready(0x42,True);return x
        def rejected(x,fn,label):
            before=x.state()
            try:fn()
            except ValueError:pass
            else:raise AssertionError(('expected rejection',label))
            ck(x.state()==before,('rejected mutation',label))
            x.log('guard_reject',reason=label)
        def fail(x,fn,stage,kind=InjectedFault):
            try:fn()
            except kind:pass
            else:raise AssertionError(('missing fault',stage))
            ck(x.failed and x.failure['stage']==stage and x.failure['kind']==kind.__name__,
               'session not sealed')
            ck(x.a.snapshot.fault and all(t.poisoned for t in x.active),'latch propagation')
            ck(x.a.offer().level is None,'fault eligible')
        def setup(x,o,phase):
            x.start(o)
            if phase in ('fetch','handler'):x.ack('avec')
            if phase=='handler':x.fetch()
        for name in ('first_word','first_partial','second_word','second_partial',
                     'ack_runtime','ack_value','fetch_runtime','fetch_value',
                     'step_before','step_after','rti_second_read'):
            x=make();c=x.c;o=x.offer(7)
            if name.startswith(('first','second')):
                addr=0x90000 if name.startswith('first') else 0x8fffe
                partial=int(name.endswith('partial'))
                c.fail_write=(addr,partial)
                fail(x,lambda:x.start(o),'frame')
                first=addr==0x90000
                raw=0x20002;word=0x1102
                expected=set() if first else {0x90000,0x90001}
                if partial:expected.add(addr)
                ck(c.writes==expected and entry.sp(c)==(0x90000 if first else 0x8fffe)
                   and c.ccr()==0x1101 and c.steps==0,'partial frame footprint')
                ck(c.mem[0x90000:0x90002]==(b'\x00\x02' if not first else b'\x00\x00'),'first word')
                ck(c.mem[0x8fffe:0x90000]==(b'\x11\x00' if not first and partial else b'\x00\x00'),'second word')
                ck(c.trace==([['write_fault',addr,raw&0xffff,partial]] if first else
                    [['write',0x90000,2],['write_fault',addr,word,partial]]),'fault trace')
            elif name.startswith('ack'):
                setup(x,o,'ack')
                t=x.current();original=t.ack
                kind=ValueError if name.endswith('value') else InjectedFault
                def broken(k,n=None):
                    original(k,n)
                    raise kind('after normalized acknowledge')
                t.ack=broken
                fail(x,lambda:x.ack('avec'),'iack',kind)
                ck(t.s.phase=='await_fetch' and t.s.logical_iack==1 and c.steps==0,'ack partial')
            elif name.startswith('fetch'):
                setup(x,o,'fetch');c.fail_read=0x2e
                kind=ValueError if name.endswith('value') else InjectedFault
                c.fail_kind=kind
                fail(x,x.fetch,'vector',kind)
                ck(x.active[-1].s.phase=='await_fetch' and c.steps==0 and not c.reads,'vector fault')
            elif name.startswith('step'):
                setup(x,o,'handler');c.fail_step=name.split('_')[1]
                fail(x,lambda:x.step('NOP',0x3002,7),'instruction')
                ck(c.steps==int(name=='step_after') and x.a.snapshot.m.completed==0
                   and x.a.snapshot.n.retired==0 and x.a.boundary==0,'no fabricated retirement')
            else:
                setup(x,o,'handler');x.step('NOP',0x3002,7)
                c.fail_read=0x90000
                fail(x,lambda:x.step('RTI',0x1fffc,0),'instruction')
                ck(x.a.snapshot.m.completed==x.a.snapshot.n.retired==x.a.boundary==1
                   and c.steps==2 and entry.sp(c)==0x90000,'partial RTI')
                ck(c.trace[-2:]==[['read',0x8fffe,0x1102],['read_fault',0x90000,None]],'RTI read trace')
            for label,fn in [('old_offer',lambda:x.start(o)),('new_offer',lambda:x.start(x.a.offer())),
                ('ack',lambda:x.ack('avec')),('fetch',x.fetch),
                ('step',lambda:x.step('NOP',0x3002,7)),('sample',lambda:x.sample(0,False))]:
                rejected(x,fn,label)
            final=x.state()
            y=make('e2')
            rejected(y,lambda:y.start(o),'foreign_offer')
            setup(y,y.offer(7),'handler')
            y.sample(0,False);y.step('NOP',0x3002,7);y.step('RTI',0x1fffc,0)
            ck(not y.failed and y.a.boundary==2 and not y.active and x.state()==final,'fresh fixture isolation')
            rows.append(dict(cpu=cls.__name__,case=name,events=x.events,final=final,
                             freshEvents=y.events,freshFinal=y.state()))
            (report/'partial.json').write_text(json.dumps(rows)+'\n')
            print('PASS',cls.__name__,name,flush=True)
        # Ordinary admission failures must not poison a healthy session.
        x=make();o=x.offer(7)
        rejected(x,x.fetch,'fetch_without_entry')
        rejected(x,lambda:x.ack('avec'),'ack_without_entry')
        x.start(o)
        rejected(x,lambda:x.ack('device',256),'invalid_ack')
        rejected(x,x.fetch,'fetch_before_ack')
        x.ack('avec');rejected(x,lambda:x.ack('avec'),'duplicate_ack')
        x.fetch();rejected(x,x.fetch,'duplicate_fetch')
        x.sample(0,False);x.step('NOP',0x3002,7);x.step('RTI',0x1fffc,0)
        ck(not x.failed and x.failure is None and x.a.boundary==2,'healthy admission')
        rows.append(dict(cpu=cls.__name__,case='ordinary_rejection',events=x.events,final=x.state()))
        (report/'partial.json').write_text(json.dumps(rows)+'\n')
        print('PASS',cls.__name__,'ordinary_rejection',flush=True)
    events=[e for row in rows for e in row['events']+row.get('freshEvents',[])]
    totals=dict(cases=len(rows),events=len(events),sealed=sum(e['event']=='sealed' for e in events),
                rejected=sum(e['event']=='guard_reject' for e in events),
                fresh=sum('freshFinal' in r for r in rows),
                retirements=sum(e['event']=='step' for e in events))
    ck({k:totals[k] for k in ('cases','sealed','rejected','fresh','retirements')}==
       dict(cases=24,sealed=22,rejected=166,fresh=22,retirements=50),totals)
    return rows,totals

def main():
    p=argparse.ArgumentParser();p.add_argument('--firmware-repo',type=Path,required=True)
    p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    a.report.mkdir(parents=True,exist_ok=True)
    ck(not (a.report/'native.json').exists(),'refuse overwrite')
    with tempfile.TemporaryDirectory(prefix='cpu16_entry_fault_') as t:
        for name,pin in entry.PINS.items():
            b=subprocess.check_output(['git','-C',str(a.firmware_repo),'show',f'{entry.REV}:tools/{name}'])
            ck((entry.blob(b),sha(b))==pin,('core pin',name));(Path(t)/name).write_bytes(b)
        sys.path.insert(0,t);rows,totals=qualify(a.report)
        for name in ('cpu16','cpu16sim','cpu16frames'):
            ck(Path(sys.modules[name].__file__).resolve().parent==Path(t).resolve(),'import pin')
    result=dict(id=ID,status='PASS',firmwareRevision=entry.REV,corePins=entry.PINS,
                runnerSha256=sha(Path(__file__).read_bytes()),unifiedSha256=PIN,
                python=sys.version,totals=totals,cases=rows,newISAForms=0,
                physicalIackCount=0,hardwareWakeCount=0,nominalClt=None,
                observedClt=None,physicalClt=None,rom=None)
    (a.report/'native.json').write_text(json.dumps(result,indent=2)+'\n')
    (a.report/'partial.json').unlink()
    print(ID,'PASS',totals)
if __name__=='__main__':main()
