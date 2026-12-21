#!/usr/bin/env python3
"""Opt-in synthetic IRQ7 integration; no IRQ entry or hardware wake."""
import argparse, hashlib, json, sys, tempfile, subprocess
from dataclasses import asdict
from pathlib import Path
import run_requal as prior
import run_irq7_contract as irq

ID='CPU16-G05-IRQ7-INTEGRATION-01-20261212'
PRIOR_SHA='7d03de20b52a0ede9086b1ec0c15dd04eab181ceeb2c1b8913bfd9a6e7254bbd'
IRQ_SHA='26fc6eb770aa1ff30b317b43706c5cbb4e3f9b799155d39ee55d2a18e6721f11'
def sha(b): return hashlib.sha256(b).hexdigest()
def check(ok,msg):
    if not ok: raise AssertionError(msg)

def qualify(report):
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    from fault_fixture import setup,snapshot
    from mmio_fault import FaultSession
    from cpu16_reset_ingress import reset_ingress

    class Session:
        def __init__(self,c,dev,epoch):
            self.c,self.dev=c,dev
            self.fault=FaultSession(c)
            self.state=irq.begin(epoch,self.ip())
            self.events=[]
        def ip(self): return (self.c.ccr()>>5)&7
        def log(self,event,**kw):
            self.events.append(dict(event=event,state=asdict(self.state),cpuIP=self.ip(),
                pc=(self.c.pk<<16)|self.c.pc,cpuSteps=self.c.steps,mode=self.c.suspended or 'running',**kw))
        def pin(self,asserted):
            before=snapshot(self.c,self.dev)
            self.state=irq.sample(self.state,epoch=self.state.epoch,index=self.state.samples,asserted=asserted)
            check(before==snapshot(self.c,self.dev),'sample changed CPU')
            self.log('sample',asserted=asserted)
        def context(self,window='boundary',epoch=None):
            return dict(epoch=self.state.epoch if epoch is None else epoch,
                        mode=self.c.suspended or 'running',window=window,fault=self.fault.latched)
        def ask(self,expected,blocks=(),window='boundary',epoch=None):
            ctx=self.context(window,epoch); before=snapshot(self.c,self.dev); state=self.state
            d=irq.decide(state,**ctx)
            check(d['eligible'] is expected and tuple(d['blockers'])==blocks,('decision',d,expected,blocks))
            check(d==irq.decide(state,**ctx) and state==self.state and before==snapshot(self.c,self.dev),'recognition effects')
            self.log('recognize',context=ctx,decision=d)
        def ready(self):
            self.pin(False);self.ask(False);self.pin(True);self.ask(False);self.pin(True);self.ask(True)
        def accept(self,allowed=True):
            before=snapshot(self.c,self.dev); state=self.state
            try: new=irq.accept_mock(state,**self.context())
            except ValueError:
                check(not allowed,'expected mock accept')
                check(state==self.state,'rejected token mutated')
            else:
                check(allowed,'unexpected mock accept')
                self.state=new
            check(before==snapshot(self.c,self.dev),'mock acceptance changed CPU')
            self.log('mock_accept',accepted=allowed)
        def step(self,mn=None,ip=None,outcome='completed',admitted=True):
            old=self.state; old_ip=self.ip()
            check(old.ip==old_ip,'external IP change')
            r=self.fault.step(admitted=admitted)
            check(r.outcome==outcome,('outcome',r,outcome))
            actual=None
            if outcome=='completed':
                actual=self.c.ins.mn
                check(actual==mn and self.ip()==ip,('retirement',actual,self.ip(),mn,ip))
                self.state=irq.retire(old,epoch=old.epoch,ordinal=old.retired+1,mnemonic=actual,ip_after=self.ip())
                check(self.state.retired==self.fault.totals['completed'],'retirement count')
            else: check(self.state==old,'noncompletion retired')
            self.log('step',receipt=asdict(r),mnemonic=actual,ipBefore=old_ip,admitted=admitted)
    rows=[]
    def make(cls,program,ip=7,d=0,bdm=False):
        c,dev,h=setup(cls,bytes.fromhex(program))
        c.set_ccr(ip<<5);c.d=d;c.bdm_enabled=bdm
        return c,dev,h,Session(c,dev,'e1')
    def done(cls,name,x,h,old=()):
        rows.append(dict(cpu=cls.__name__,case=name,fixtureSha256=h,events=list(old)+x.events,finalState=asdict(x.state)))
        (report/'partial.json').write_text(json.dumps(rows,indent=2)+'\n')
        print('PASS',cls.__name__,name,flush=True)
    for cls in (CPU,RawFrameCPU):
        c,dev,h,x=make(cls,'274c')
        x.ready();x.accept();x.ask(False)
        x.step('NOP',7);x.pin(True);x.ask(False);x.accept(False)
        x.pin(False);x.pin(True);x.ask(False);x.pin(True);x.ask(True);x.accept()
        done(cls,'edge_hold',x,h)

        for name,code,ip,d,target in (('ANDP','373aff1f',7,0,0),('TDP','372d',7,0x0040,2)):
            c,dev,h,x=make(cls,code+'274c',ip,d)
            x.ready();x.accept();x.step(name,target);x.ask(False,('post_mask_delay',))
            check(x.state.pending,'IP drop not pending')
            x.step(outcome='denied',admitted=False);x.ask(False,('post_mask_delay',))
            x.step('NOP',target);x.ask(True);x.accept();x.ask(False)
            done(cls,'ip_drop_'+name,x,h)

        c,dev,h,x=make(cls,'373b00e0 373aff1f 274c',0)
        x.ready();x.accept();x.step('ORP',7);x.ask(False,('post_mask_delay',))
        check(not x.state.pending,'IP rise generated token')
        x.step('ANDP',0);x.ask(False,('post_mask_delay',))
        x.step('NOP',0);x.ask(True);x.accept()
        done(cls,'ip_rise_then_drop',x,h)

        c,dev,h,x=make(cls,'37fd274c',3)
        x.step('TAP',3);x.pin(False);x.pin(True);x.pin(True)
        x.ask(False,('post_mask_delay',));x.accept(False)
        x.step('NOP',3);x.ask(True);x.accept()
        done(cls,'edge_during_TAP_delay',x,h)

        for target in (0,7):
            c,dev,h,x=make(cls,'2777')
            # A supplied synthetic return frame, not an IRQ7 entry.
            c.sk,c.sp=0,0x7ffe
            c.mem[0x8000:0x8004]=bytes((0,target<<5,1,0x86))
            x.ready();x.accept();x.step('RTI',target)
            check(((c.pk<<16)|c.pc)==0x180 and c.sp==0x8002,'RTI frame result')
            check(len(c.data_bus.trace)==2,'RTI read count')
            x.ask(target==0)
            if target==0:x.accept()
            done(cls,'rti_drop' if target==0 else 'rti_hold',x,h)

        for name,opcode,bdm,mode,blocks in (
            ('wai','27f3',False,'WAI',()),
            ('bgnd','37a6',True,'BGND',('BGND',)),
            ('lpstop_guard','27f1',False,'LPSTOP',('lpstop_unqualified',))):
            c,dev,h,x=make(cls,opcode,7,bdm=bdm)
            x.step({'wai':'WAI','bgnd':'BGND','lpstop_guard':'LPSTOP'}[name],7)
            check(c.suspended==mode,'mode')
            x.pin(False);x.pin(True);x.pin(True);x.ask(not blocks,blocks)
            x.accept(not blocks);check(c.suspended==mode,'mock acceptance woke CPU')
            done(cls,name,x,h)

        c,dev,h,x=make(cls,'373aff1f 37fa01f0')
        x.ready();x.accept();x.step('ANDP',0);x.ask(False,('post_mask_delay',))
        x.step(outcome='access_fault');x.ask(False,('fault_latched','post_mask_delay'))
        x.step(outcome='latched_denial');x.accept(False)
        done(cls,'fault_retains_pending',x,h)

        c,dev,h,x=make(cls,'373aff1f 274c')
        x.ready();x.accept();x.step('ANDP',0);x.ask(False,('post_mask_delay',))
        old=x.state
        receipt=reset_ingress(c,kind='warm',bkpt=(1,1),prior_known_mask=0xffff)
        check(receipt.first_fetch==0x100 and c.steps==0 and ((c.ccr()>>5)&7)==7,'warm reset')
        y=Session(c,dev,'e2');y.log('reset',oldEpoch=old.epoch)
        y.ask(False,('stale_epoch',),epoch='e1')
        y.pin(True);y.pin(True);y.ask(False)
        y.ready();y.accept();y.step('ANDP',0);y.ask(False,('post_mask_delay',))
        y.step('NOP',0);y.ask(True)
        for w in ('in_instruction','higher_exception','first_handler_instruction'):
            y.ask(False,(w,),window=w)
        y.accept();done(cls,'warm_reset_epoch',y,h,x.events)

    events=[e for row in rows for e in row['events']]
    totals=dict(cases=len(rows),samples=sum(e['event']=='sample' for e in events),
                decisions=sum(e['event']=='recognize' for e in events),
                stepReceipts=sum(e['event']=='step' for e in events),
                mockAccepted=sum(e['event']=='mock_accept' and e['accepted'] for e in events),
                mockRejected=sum(e['event']=='mock_accept' and not e['accepted'] for e in events),
                resets=sum(e['event']=='reset' for e in events))
    for outcome in ('completed','denied','access_fault','latched_denial'):
        totals[outcome]=sum(e['event']=='step' and e['receipt']['outcome']==outcome for e in events)
    check({k:totals[k] for k in ('cases','completed','denied','access_fault','latched_denial','stepReceipts','resets')}==
          dict(cases=24,completed=38,denied=4,access_fault=2,latched_denial=2,stepReceipts=46,resets=2),totals)
    return rows,totals

def main():
    p=argparse.ArgumentParser();p.add_argument('--firmware-repo',type=Path,required=True);p.add_argument('--report',type=Path,required=True)
    a=p.parse_args();report=a.report;report.mkdir(parents=True,exist_ok=True)
    check(not (report/'native.json').exists(),'refuse overwrite')
    check(sha(Path(prior.__file__).read_bytes())==PRIOR_SHA,'prior runner pin')
    check(sha(Path(irq.__file__).read_bytes())==IRQ_SHA,'IRQ7 contract pin')
    hashes={k:sha(v.encode()) for k,v in prior.SOURCES.items()}
    for k,h in prior.DEPS.items():check(hashes[k]==h,('dependency',k))
    with tempfile.TemporaryDirectory(prefix='cpu16_irq7_') as t:
        src=Path(t)
        for k,v in prior.SOURCES.items():compile(v,k,'exec');(src/k).write_bytes(v.encode())
        for k,(g,h) in prior.PINS.items():
            b=subprocess.check_output(['git','-C',str(a.firmware_repo),'show',f'{prior.REV}:tools/{k}'])
            check((prior.blob(b),sha(b))==(g,h),('core pin',k));(src/k).write_bytes(b)
        sys.path.insert(0,str(src));rows,totals=qualify(report)
        for k in ('cpu16sim','cpu16frames','cpu16','fault_fixture','mmio_fault'):
            check(Path(sys.modules[k].__file__).resolve().parent==src.resolve(),('import',k))
    result=dict(id=ID,status='PASS',firmwareRevision=prior.REV,corePins=prior.PINS,dependencies=hashes,
                priorRunnerSha256=PRIOR_SHA,irq7ContractSha256=IRQ_SHA,runnerSha256=sha(Path(__file__).read_bytes()),
                python=sys.version,totals=totals,cases=rows,newISAForms=0,nominalClt=None,observedClt=None,physicalClt=None,
                rom=None,irqEntryCount=0,hardwareWakeCount=0,arbitration=False)
    (report/'native.json').write_text(json.dumps(result,indent=2)+'\n');(report/'partial.json').unlink()
    print(ID,'PASS',totals)
if __name__=='__main__':main()
