#!/usr/bin/env python3
"""Prepared integration; synthetic CPU16 IRQ1..6 eligibility, never entry."""
import argparse, hashlib, json, sys, tempfile, subprocess
from pathlib import Path
from dataclasses import asdict
import run_requal as prior
ID='CPU16-G05-IRQ-RECOGNITION-INTEGRATION-01-20261212'
IRQ_SOURCE=json.loads("\"\\\"\\\"\\\"Opt-in CPU16 maskable interrupt recognition; no CPU or bus side effects.\\\"\\\"\\\"\\nfrom dataclasses import dataclass, replace\\n\\nMASKABLE = 0x7e  # bit n represents asserted IRQn; active-low normalized by caller\\nDELAY_MNEMONICS = frozenset(('ANDP', 'ORP', 'TAP', 'TDP'))\\nMODES = frozenset(('running', 'WAI', 'LPSTOP', 'BGND'))\\nWINDOWS = frozenset(('boundary', 'in_instruction', 'higher_exception', 'first_handler_instruction'))\\n\\n\\ndef uint(value, maximum, name):\\n    if type(value) is not int or not 0 <= value <= maximum:\\n        raise ValueError(name)\\n    return value\\n\\n\\ndef epoch_id(epoch):\\n    if not isinstance(epoch, str) or not epoch.strip():\\n        raise ValueError('epoch')\\n    return epoch\\n\\n\\n@dataclass(frozen=True)\\nclass RecognitionState:\\n    epoch: str\\n    sample_count: int = 0\\n    last_asserted: int = 0\\n    qualified: int = 0\\n    completed: int = 0\\n    post_mask_delay: bool = False\\n\\n    def __post_init__(self):\\n        epoch_id(self.epoch)\\n        for n in (self.sample_count, self.completed):\\n            if type(n) is not int or n < 0:\\n                raise ValueError('counter')\\n        for m in (self.last_asserted, self.qualified):\\n            if type(m) is not int or m < 0 or m & ~MASKABLE:\\n                raise ValueError('IRQ1..6 only')\\n        if self.qualified & ~self.last_asserted or (self.sample_count < 2 and self.qualified) or (self.sample_count == 0 and self.last_asserted):\\n            raise ValueError('sample history')\\n        if type(self.post_mask_delay) is not bool or (not self.completed and self.post_mask_delay):\\n            raise ValueError('retirement history')\\n\\n\\ndef begin_epoch(epoch, previous=None):\\n    \\\"\\\"\\\"Fresh host session; no claim about physical pin state during RESET.\\\"\\\"\\\"\\n    if previous is not None and previous.epoch == epoch:\\n        raise ValueError('epoch must change')\\n    return RecognitionState(epoch_id(epoch))\\n\\n\\ndef sample(state, *, epoch, index, asserted):\\n    \\\"\\\"\\\"Exactly one consecutive normalized sample, not a CLT measurement.\\\"\\\"\\\"\\n    if epoch != state.epoch or type(index) is not int or index != state.sample_count:\\n        raise ValueError('stale or nonconsecutive sample')\\n    if type(asserted) is not int or asserted < 0 or asserted & ~MASKABLE:\\n        raise ValueError('IRQ1..6 only; IRQ7 is outside this contract')\\n    return replace(state, sample_count=index+1, last_asserted=asserted,\\n                   qualified=asserted & state.last_asserted)\\n\\n\\ndef retire(state, *, epoch, ordinal, mnemonic):\\n    \\\"\\\"\\\"Caller supplies only successfully completed instructions, not CPU.steps.\\\"\\\"\\\"\\n    if epoch != state.epoch or type(ordinal) is not int or ordinal != state.completed+1:\\n        raise ValueError('stale or nonconsecutive retirement')\\n    if not isinstance(mnemonic, str) or not mnemonic or not mnemonic.isascii() or not mnemonic.isalnum() or mnemonic != mnemonic.upper():\\n        raise ValueError('canonical mnemonic required')\\n    return replace(state, completed=ordinal, post_mask_delay=mnemonic in DELAY_MNEMONICS)\\n\\n\\n@dataclass(frozen=True)\\nclass Decision:\\n    qualified: int\\n    effective_ip: int | None\\n    unmasked: int | None\\n    eligible: tuple[int, ...]\\n    blockers: tuple[str, ...]\\n    nominal_clt: None = None\\n    observed_clt: None = None\\n    physical_clt: None = None\\n\\n\\ndef recognize(state, *, epoch, ccr, ccr_known, mode, window,\\n              fault_latched, lpstop_ip=None):\\n    \\\"\\\"\\\"Return all eligible maskable levels, never select/acknowledge one.\\\"\\\"\\\"\\n    uint(ccr, 0xffff, 'CCR'); uint(ccr_known, 0xffff, 'CCR known mask')\\n    if mode not in MODES or window not in WINDOWS or type(fault_latched) is not bool:\\n        raise ValueError('boundary context')\\n    if mode != 'LPSTOP' and lpstop_ip is not None:\\n        raise ValueError('saved IP only for LPSTOP')\\n    if lpstop_ip is not None:\\n        uint(lpstop_ip, 7, 'saved LPSTOP IP')\\n    ip = lpstop_ip if mode == 'LPSTOP' else ((ccr >> 5) & 7 if ccr_known & 0xe0 == 0xe0 else None)\\n    unmasked = None if ip is None else state.qualified & (MASKABLE & ~((1 << (ip+1))-1))\\n    blockers = []\\n    if epoch != state.epoch: blockers.append('stale_epoch')\\n    if fault_latched: blockers.append('fault_latched')\\n    if window != 'boundary': blockers.append(window)\\n    if state.post_mask_delay: blockers.append('post_mask_delay')\\n    if mode == 'BGND': blockers.append('BGND')\\n    if ip is None: blockers.append('unknown_ip')\\n    eligible = tuple(n for n in range(1,7) if unmasked & (1 << n)) if not blockers else ()\\n    return Decision(state.qualified, ip, unmasked, eligible, tuple(blockers))\\n\"")
IRQ_SHA='93c22a96b5c65307261acf0ec625f9e9a8c43daa61a800e82812c58a89929af9'
PRIOR_SHA='7d03de20b52a0ede9086b1ec0c15dd04eab181ceeb2c1b8913bfd9a6e7254bbd'
def sha(b): return hashlib.sha256(b).hexdigest()
def check(ok,msg):
    if not ok: raise AssertionError(msg)

def qualify(report):
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    from fault_fixture import setup, snapshot, InternalWrite
    from mmio_fault import FaultSession
    from cpu16_reset_ingress import reset_ingress
    from irq_recognition import begin_epoch,sample,retire,recognize

    class Session:
        """Serialized adapter; successful FaultSession receipt is sole retirement source."""
        def __init__(self,cpu,dev,epoch):
            self.cpu,self.dev=cpu,dev
            self.state=begin_epoch(epoch)
            self.fault=FaultSession(cpu)
            self.log=[]
        def pin(self,mask):
            self.state=sample(self.state,epoch=self.state.epoch,index=self.state.sample_count,asserted=mask)
            self.log.append(dict(event='sample',state=asdict(self.state)))
        def step(self,admitted=True):
            before=self.state
            try:
                result=self.fault.step(admitted=admitted)
            except Exception:
                self.log.append(dict(event='step',receipt=asdict(self.fault.records[-1]),state=asdict(self.state)))
                check(self.state==before,'fault retired')
                raise
            if result.outcome=='completed':
                self.state=retire(self.state,epoch=self.state.epoch,ordinal=before.completed+1,mnemonic=self.cpu.ins.mn)
                check(self.state.completed==self.fault.totals['completed'],'retirement count')
            else: check(self.state==before,'noncompletion retired')
            self.log.append(dict(event='step',receipt=asdict(result),state=asdict(self.state)))
            return result.outcome
        def ask(self,eligible,blockers=(),known=0xffff,window='boundary',epoch=None):
            c=self.cpu; mode=c.suspended or 'running'
            before=snapshot(c,self.dev); state=self.state
            args=dict(epoch=self.state.epoch if epoch is None else epoch,ccr=c.ccr(),ccr_known=known,mode=mode,window=window,fault_latched=self.fault.latched,lpstop_ip=c._lpstop_ip if mode=='LPSTOP' else None)
            d=recognize(state,**args)
            check(d.eligible==eligible and d.blockers==blockers,('decision',args,d,eligible,blockers))
            check(d==recognize(state,**args),'recognition not repeatable')
            check(before==snapshot(c,self.dev) and state==self.state,'recognition mutated CPU or state')
            check((d.nominal_clt,d.observed_clt,d.physical_clt)==(None,None,None),'timing')
            self.log.append(dict(event='recognize',context=args,decision=asdict(d),state=asdict(state),pc=(c.pk<<16)|c.pc,cpuSteps=c.steps))
            return d
    ALL=(1,2,3,4,5,6)
    rows=[]
    def make(cls,program,ip=0,s=False,bdm=False,word=None):
        c,dev,h=setup(cls,bytes.fromhex(program),word)
        c.set_ccr((0x8000 if s else 0)|(ip<<5));c.bdm_enabled=bdm
        return c,dev,h,Session(c,dev,'epoch-1')
    def ready(x,mask=0x7e):
        x.pin(mask);x.ask(())
        x.pin(mask)
    def done(cls,name,x,h,extra=None):
        logs=(extra or [])+x.log
        rows.append(dict(cpu=cls.__name__,case=name,fixtureSha256=h,events=logs,totals=x.fault.totals,finalState=asdict(x.state)))
        (report/'partial.json').write_text(json.dumps(rows,indent=2)+'\n')
        print('PASS',cls.__name__,name,flush=True)
    for cls in (CPU,RawFrameCPU):
        for name,code,ip,d,expected in (
            ('ANDP','373aff1f',7,0,ALL),
            ('ORP','373b0060',0,0,(4,5,6)),
            ('TAP','37fd',3,0x0000,(4,5,6)),
            ('TDP','372d',7,0x0020,(2,3,4,5,6)),
        ):
            c,dev,h,x=make(cls,code+'274c',ip);c.d=d
            ready(x)
            check(x.step()=='completed' and c.ins.mn==name,'mask opcode')
            x.ask((),('post_mask_delay',))
            x.pin(0x7e);x.ask((),('post_mask_delay',))
            check(x.step(False)=='denied','denial')
            x.ask((),('post_mask_delay',))
            check(x.step()=='completed' and c.ins.mn=='NOP','following opcode')
            x.ask(expected);x.ask((),('unknown_ip',),known=0xdf)
            done(cls,'delay_'+name,x,h)
        c,dev,h,x=make(cls,'373aff1f 373b0020 37fd 372d 274c',7)
        c.d=0;ready(x)
        for mn in ('ANDP','ORP','TAP','TDP'):
            check(x.step()=='completed' and c.ins.mn==mn,'chain')
            x.ask((),('post_mask_delay',))
        check(x.step()=='completed','chain release')
        x.ask(ALL);done(cls,'delay_chain',x,h)

        for name,program,word,expected_fault in (
            ('access_fault','373aff1f 37fa01f0',None,'access_fault'),
            ('internal_fault','373aff1f 37fa9000',InternalWrite(b'\0\0'),'internal_fault'),
            ('boundary_fault','373aff1f 274c',None,'boundary_fault'),
        ):
            c,dev,h,x=make(cls,program,7,word=word);ready(x)
            check(x.step()=='completed','delay setup');x.ask((),('post_mask_delay',))
            if name=='boundary_fault':c.jump(0x106)
            if name=='internal_fault':
                try:x.step()
                except RuntimeError as e:check(str(e)=='synthetic callback error','internal error')
                else:raise AssertionError('missing internal fault')
            else:check(x.step()==expected_fault,'fault outcome')
            check(x.fault.records[-1].outcome==expected_fault and x.state.completed==1,'retired fault')
            x.ask((),('fault_latched','post_mask_delay'))
            check(x.step()=='latched_denial','latch')
            x.ask((),('fault_latched','post_mask_delay'))
            done(cls,name,x,h)

        for name,opcode,s,bdm,mode,expected,blocks in (
            ('wai','27f3',False,False,'WAI',(4,5,6),()),
            ('lpstop','27f1',False,False,'LPSTOP',(4,5,6),()),
            ('bgnd','37a6',False,True,'BGND',(),('BGND',)),
            ('lpstop_inhibited','27f1',True,False,None,(4,5,6),()),
        ):
            c,dev,h,x=make(cls,opcode,3,s,bdm);ready(x)
            check(x.step()=='completed' and c.suspended==mode,'mode transition')
            d=x.ask(expected,blocks)
            check(d.effective_ip==3,'mode IP')
            if mode=='LPSTOP':
                check(c._lpstop_ip==3,'captured IP')
                x.ask(expected,known=0)
            x.pin(0);x.ask((),blocks)
            x.pin(0x40);x.ask((),blocks)
            x.pin(0x40);x.ask((),blocks) if blocks else x.ask((6,))
            done(cls,name,x,h)

        c,dev,h,x=make(cls,'373aff1f 274c',7);ready(x)
        check(x.step()=='completed','reset delay setup')
        x.ask((),('post_mask_delay',))
        old=x.state;oldlog=list(x.log)
        receipt=reset_ingress(c,kind='warm',bkpt=(1,1),prior_known_mask=0xffff)
        check(receipt.first_fetch==0x100 and c.steps==0,'warm reset')
        y=Session(c,dev,'epoch-2')
        check(old.post_mask_delay and y.state.completed==0 and not y.state.post_mask_delay,'reset state')
        y.ask((),('stale_epoch',),epoch='epoch-1')
        y.ask(())
        ready(y)
        check(y.ask(()).effective_ip==7,'reset IP')
        check(y.step()=='completed','new epoch opcode')
        y.ask((),('post_mask_delay',))
        check(y.step()=='completed','new epoch delay release')
        y.ask(ALL)
        y.ask((),('in_instruction',),window='in_instruction')
        y.ask((),('higher_exception',),window='higher_exception')
        y.ask((),('first_handler_instruction',),window='first_handler_instruction')
        done(cls,'warm_reset_epoch',y,h,oldlog)
    check(len(rows)==26,'case count')
    events=[e for row in rows for e in row['events']]
    totals=dict(cases=len(rows),samples=sum(e['event']=='sample' for e in events),decisions=sum(e['event']=='recognize' for e in events),stepReceipts=sum(e['event']=='step' for e in events))
    for outcome in ('completed','denied','access_fault','internal_fault','boundary_fault','latched_denial'):
        totals[outcome]=sum(e['event']=='step' and e['receipt']['outcome']==outcome for e in events)
    check(totals['completed']==46 and totals['denied']==8 and totals['access_fault']==2 and totals['internal_fault']==2 and totals['boundary_fault']==2 and totals['latched_denial']==6,('step totals',totals))
    return rows,totals

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--firmware-repo',type=Path,required=True)
    p.add_argument('--report',type=Path,required=True)
    a=p.parse_args();report=a.report;report.mkdir(parents=True,exist_ok=True)
    check(not (report/'native.json').exists(),'refuse overwrite')
    check(sha(Path(prior.__file__).read_bytes())==PRIOR_SHA,'prior runner pin')
    check(sha(IRQ_SOURCE.encode())==IRQ_SHA,'IRQ contract pin')
    sources=dict(prior.SOURCES,irq_recognition=IRQ_SOURCE)
    sources['irq_recognition.py']=sources.pop('irq_recognition')
    hashes={k:sha(v.encode()) for k,v in sources.items()}
    for k,h in prior.DEPS.items():check(hashes[k]==h,('dependency',k))
    with tempfile.TemporaryDirectory(prefix='cpu16_irq_recognition_') as t:
        src=Path(t)
        for k,v in sources.items():compile(v,k,'exec');(src/k).write_bytes(v.encode())
        for k,(g,h) in prior.PINS.items():
            b=subprocess.check_output(['git','-C',str(a.firmware_repo),'show',f'{prior.REV}:tools/{k}'])
            check((prior.blob(b),sha(b))==(g,h),('core pin',k));(src/k).write_bytes(b)
        sys.path.insert(0,str(src))
        rows,totals=qualify(report)
        for k in ('cpu16sim','cpu16frames','cpu16','fault_fixture','mmio_fault','irq_recognition'):
            check(Path(sys.modules[k].__file__).resolve().parent==src.resolve(),('import',k))
    result=dict(id=ID,status='PASS',firmwareRevision=prior.REV,corePins=prior.PINS,dependencies=hashes,priorRunnerSha256=PRIOR_SHA,runnerSha256=sha(Path(__file__).read_bytes()),python=sys.version,totals=totals,cases=rows,newISAForms=0,nominalClt=None,observedClt=None,physicalClt=None,rom=None,irqEntryCount=0,irq7=False,arbitration=False)
    (report/'native.json').write_text(json.dumps(result,indent=2)+'\n')
    (report/'partial.json').unlink()
    print(ID,'PASS',totals)
if __name__=='__main__':main()
