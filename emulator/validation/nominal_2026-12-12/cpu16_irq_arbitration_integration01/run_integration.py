#!/usr/bin/env python3
"""Synthetic CPU16 priority integration; no exception entry, IACK or hardware wake."""
import argparse, hashlib, json, subprocess, sys, tempfile
from dataclasses import asdict, replace
from pathlib import Path
import run_requal as prior
import run_arbitration as arb

ID = 'CPU16-G05-IRQ-ARBITRATION-INTEGRATION-01-20261212'
ARB_SHA = '9e54115fca085fbd0663528c9df742258bc8344f7d4c1b35d09eae6ab9a68338'

def sha(b):
    return hashlib.sha256(b).hexdigest()

def check(ok, message):
    if not ok:
        raise AssertionError(message)

def qualify(report):
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    from fault_fixture import setup, snapshot
    from mmio_fault import FaultSession
    from cpu16_reset_ingress import reset_ingress

    class Session:
        def __init__(self, c, dev, epoch):
            self.c, self.dev = c, dev
            self.f = FaultSession(c)
            self.a = arb.Arbiter(arb.Snapshot(epoch, arb.mask.begin_epoch(epoch),
                arb.nmi.begin(epoch, self.ip()), c.ccr()))
            self.events = []

        def ip(self):
            return (self.c.ccr() >> 5) & 7

        def context(self, s, window='boundary'):
            mode = self.c.suspended or 'running'
            return replace(s, ccr=self.c.ccr(), mode=mode, window=window,
                fault=self.f.latched,
                lpstop_ip=self.c._lpstop_ip if mode == 'LPSTOP' else None)

        def log(self, event, **kw):
            self.events.append(dict(event=event, state=asdict(self.a.snapshot),
                boundary=self.a.boundary, revision=self.a.revision, closed=self.a.closed,
                pc=(self.c.pk << 16) | self.c.pc, cpuSteps=self.c.steps,
                cpuIP=self.ip(), **kw))

        def pin(self, bits, seven):
            before = snapshot(self.c, self.dev)
            self.a.refresh(arb.sample(self.a.snapshot, bits, seven))
            check(before == snapshot(self.c, self.dev), 'sampling mutated CPU')
            self.log('sample', bits=bits, seven=seven)

        def ready(self, bits=0x42, seven=True):
            self.pin(0, False)
            self.pin(bits, seven)
            self.pin(bits, seven)

        def ask(self, levels, blockers=()):
            before = snapshot(self.c, self.dev)
            state = self.a.snapshot
            o = self.a.offer()
            check((o.candidates, o.level, o.blockers) ==
                (levels, max(levels, default=None), blockers), ('offer', o, levels, blockers))
            check(o == self.a.offer() and self.a.snapshot == state and
                before == snapshot(self.c, self.dev), 'offer side effects')
            self.log('offer', candidates=o.candidates, level=o.level, blockers=o.blockers)
            return o

        def commit(self, o, level):
            before = snapshot(self.c, self.dev)
            s = self.a.snapshot
            meta = (self.a.boundary, self.a.revision, self.a.closed)
            try:
                selected = self.a.commit(o)
            except ValueError:
                check(level is None, 'unexpected rejection')
                check(s == self.a.snapshot and meta ==
                    (self.a.boundary, self.a.revision, self.a.closed), 'rejection mutated arbiter')
            else:
                check(level is not None and selected == level, 'unexpected selection')
                check(self.a.closed and self.a.snapshot.m == s.m and
                    self.a.snapshot.n.acknowledged == s.n.acknowledged + int(level == 7),
                    'mock acceptance accounting')
            check(before == snapshot(self.c, self.dev), 'mock commit mutated CPU')
            self.log('commit', selected=level, accepted=level is not None)

        def window(self, window):
            before = snapshot(self.c, self.dev)
            self.a.refresh(self.context(self.a.snapshot, window))
            check(before == snapshot(self.c, self.dev), 'window mutated CPU')
            self.log('window', window=window)

        def step(self, mnemonic=None, ip=None, outcome='completed', admitted=True):
            old = self.a.snapshot
            before = snapshot(self.c, self.dev)
            boundary, closed = self.a.boundary, self.a.closed
            check(old.ccr == self.c.ccr(), 'external CCR change')
            r = self.f.step(admitted=admitted)
            check(r.outcome == outcome, ('receipt', r, outcome))
            actual = None
            if outcome == 'completed':
                actual = self.c.ins.mn
                check(actual == mnemonic and self.ip() == ip, ('retire', actual, self.ip()))
                nxt = self.context(arb.retire(old, actual, self.ip()))
                self.a.advance(nxt, boundary=boundary+1)
                check(self.a.snapshot.m.completed == self.a.snapshot.n.retired ==
                      self.f.totals['completed'] and not self.a.closed, 'retirement accounting')
            else:
                self.a.refresh(self.context(old))
                check(self.a.boundary == boundary and self.a.closed == closed and
                      self.a.snapshot.m == old.m and self.a.snapshot.n == old.n,
                      'noncompletion changed recognition history')
                if outcome in ('denied','latched_denial'):
                    check(before == snapshot(self.c, self.dev), 'denial mutated CPU')
            self.log('step', receipt=asdict(r), mnemonic=actual, admitted=admitted)

    rows = []
    def make(cls, program, ip=0, bdm=False):
        c, dev, h = setup(cls, bytes.fromhex(program))
        c.set_ccr(ip << 5)
        c.bdm_enabled = bdm
        return c, dev, h, Session(c, dev, 'e1')

    def done(cls, name, x, h, prefix=()):
        rows.append(dict(cpu=cls.__name__, case=name, fixtureSha256=h,
                         events=list(prefix)+x.events, finalState=asdict(x.a.snapshot)))
        (report/'partial.json').write_text(json.dumps(rows, indent=2)+'\n')
        print('PASS', cls.__name__, name, flush=True)

    for cls in (CPU, RawFrameCPU):
        c, dev, h, x = make(cls, '274c 274c')
        x.ready(seven=False)
        low = x.ask((1,6))
        x.pin(0x42, True); x.pin(0x42, True)
        x.commit(low, None)
        seven = x.ask((1,6,7)); x.commit(seven,7)
        x.ask((),('boundary_consumed',)); x.commit(seven,None)
        x.step('NOP',0); x.commit(x.ask((1,6)),6)
        x.step('NOP',0); low = x.ask((1,6))
        x.pin(0,False); x.ask(()); x.commit(low,None)
        done(cls,'priority_withdrawal',x,h)

        c, dev, h, x = make(cls,'373aff1f 274c',7)
        x.ready(); x.commit(x.ask((7,)),7)
        x.step('ANDP',0); x.ask((),('post_mask_delay',))
        check(x.a.snapshot.n.pending,'held IRQ7 not pending after IP drop')
        x.step(outcome='denied',admitted=False); x.ask((),('post_mask_delay',))
        x.step('NOP',0); x.commit(x.ask((1,6,7)),7)
        done(cls,'ip_drop_delay',x,h)

        for target in (0,7):
            c, dev, h, x = make(cls,'2777',7)
            # Supplied synthetic frame, not generated by IRQ entry.
            c.sk,c.sp=0,0x7ffe
            c.mem[0x8000:0x8004]=bytes((0,target<<5,1,0x86))
            x.ready(); x.commit(x.ask((7,)),7)
            x.step('RTI',target)
            check(((c.pk<<16)|c.pc,c.sp,len(c.data_bus.trace)) ==
                  (0x180,0x8002,2),'RTI frame')
            if target==0: x.commit(x.ask((1,6,7)),7)
            else: x.ask(())
            done(cls,'rti_drop' if target==0 else 'rti_hold',x,h)

        c, dev, h, x = make(cls,'373aff1f 37fa01f0',7)
        x.ready(); x.commit(x.ask((7,)),7)
        x.step('ANDP',0)
        x.step(outcome='access_fault')
        x.commit(x.ask((),('fault_latched','post_mask_delay')),None)
        x.step(outcome='latched_denial')
        x.ask((),('fault_latched','post_mask_delay'))
        check(x.a.snapshot.n.pending,'fault consumed pending IRQ7')
        done(cls,'fault_boundary',x,h)

        c, dev, h, x = make(cls,'274c')
        x.ready(); old = x.ask((1,6,7)); x.commit(old,7)
        rr = reset_ingress(c,kind='warm',bkpt=(1,1),prior_known_mask=0xffff)
        check(rr.first_fetch==0x100 and c.steps==0 and ((c.ccr()>>5)&7)==7,'reset')
        y=Session(c,dev,'e2'); y.log('reset',oldEpoch=x.a.snapshot.epoch,receipt=asdict(rr))
        y.commit(old,None)
        y.pin(0x42,True); y.pin(0x42,True); y.ask(())
        y.ready(); y.commit(y.ask((7,)),7)
        done(cls,'reset_epoch',y,h,x.events)

        for name,op,mn,bdm,mode,blocks in (
            ('wai','27f3','WAI',False,'WAI',()),
            ('bgnd','37a6','BGND',True,'BGND',('BGND',)),
            ('lpstop','27f1','LPSTOP',False,'LPSTOP',('lpstop_unqualified',))):
            c, dev, h, x = make(cls,op,0,bdm)
            x.step(mn,0); check(c.suspended==mode,'suspend mode')
            x.ready()
            if blocks: x.commit(x.ask((),blocks),None)
            else: x.commit(x.ask((1,6,7)),7)
            check(c.suspended==mode,'mock commit woke CPU')
            done(cls,name,x,h)

        c, dev, h, x = make(cls,'274c')
        x.ready(); offer=x.ask((1,6,7))
        for w in ('in_instruction','higher_exception','first_handler_instruction'):
            x.window(w); x.commit(x.ask((),(w,)),None)
        x.window('boundary'); x.commit(offer,None); x.commit(x.ask((1,6,7)),7)
        done(cls,'window_guards',x,h)

    events=[e for row in rows for e in row['events']]
    totals=dict(cases=len(rows),events=len(events))
    for name in ('sample','offer','commit','step','reset','window'):
        totals[name]=sum(e['event']==name for e in events)
    for outcome in ('completed','denied','access_fault','latched_denial'):
        totals[outcome]=sum(e['event']=='step' and e['receipt']['outcome']==outcome for e in events)
    check({k:totals[k] for k in ('cases','step','completed','denied','access_fault','latched_denial','reset')}==
        dict(cases=20,step=26,completed=20,denied=2,access_fault=2,latched_denial=2,reset=2),totals)
    return rows,totals

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--firmware-repo',type=Path,required=True)
    p.add_argument('--report',type=Path,required=True)
    a=p.parse_args()
    a.report.mkdir(parents=True,exist_ok=True)
    check(not (a.report/'native.json').exists(),'refuse overwrite')
    check(sha(Path(arb.__file__).read_bytes())==ARB_SHA,'arbiter pin')
    hashes={k:sha(v.encode()) for k,v in prior.SOURCES.items()}
    for k,h in prior.DEPS.items(): check(hashes[k]==h,('dependency',k))
    with tempfile.TemporaryDirectory(prefix='cpu16_arb_') as t:
        src=Path(t)
        for k,v in prior.SOURCES.items():
            compile(v,k,'exec'); (src/k).write_bytes(v.encode())
        for k,(g,h) in prior.PINS.items():
            b=subprocess.check_output(['git','-C',str(a.firmware_repo),'show',f'{prior.REV}:tools/{k}'])
            check((prior.blob(b),sha(b))==(g,h),('core pin',k)); (src/k).write_bytes(b)
        sys.path.insert(0,str(src))
        rows,totals=qualify(a.report)
        for k in ('cpu16sim','cpu16frames','cpu16','fault_fixture','mmio_fault'):
            check(Path(sys.modules[k].__file__).resolve().parent==src.resolve(),('import',k))
    result=dict(id=ID,status='PASS',firmwareRevision=prior.REV,corePins=prior.PINS,
        dependencies=hashes,arbiterSha256=ARB_SHA,runnerSha256=sha(Path(__file__).read_bytes()),
        python=sys.version,totals=totals,cases=rows,newISAForms=0,nominalClt=None,
        observedClt=None,physicalClt=None,rom=None,irqEntryCount=0,hardwareWakeCount=0)
    (a.report/'native.json').write_text(json.dumps(result,indent=2)+'\n')
    (a.report/'partial.json').unlink()
    print(ID,'PASS',totals)

if __name__=='__main__':
    main()
