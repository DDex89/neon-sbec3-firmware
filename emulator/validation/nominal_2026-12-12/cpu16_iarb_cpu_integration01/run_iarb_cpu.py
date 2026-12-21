#!/usr/bin/env python3
"""Offline synthetic CPU16 ownership composition; not a production scheduler."""
import argparse, hashlib, json, subprocess, sys, tempfile
from dataclasses import asdict
from pathlib import Path
from collections import Counter

ID='CPU16-G05-IARB-CPU-INTEGRATION-01-20261212'
PINS={
 'run_fault.py':'7779ef1b5c91c278421d0a7a4d18da80cd439e39a03a134e207850ec6d2778c2',
 'run_unified.py':'2dd772af8c71b4444b6ba70312b7cf3520dbf2fa4e58ee0624cf4efce11da66e',
 'run_arbitration.py':'9e54115fca085fbd0663528c9df742258bc8344f7d4c1b35d09eae6ab9a68338',
 'run_irq.py':'9c2162d0be9cae038bfa5ffcb527de9504090887d1032c98961bb3b3b6941da4',
 'run_irq7_contract.py':'26fc6eb770aa1ff30b317b43706c5cbb4e3f9b799155d39ee55d2a18e6721f11',
 'run_requal.py':'7d03de20b52a0ede9086b1ec0c15dd04eab181ceeb2c1b8913bfd9a6e7254bbd',
 'run_integration.py':'f5842342513020c71726bf47e0c61934f59b1be2e809b138d8308250fef96d71',
 'run_iack.py':'560d14f54270c844806728afdc9e169a91a0183c0c5577cfbd8c9f8f390479f4',
 'run_entry.py':'7efb805b96f741ff216e908b1f7a9b6043f2487b3ec4d848c91ccd479f44de50',
 'run_ownership.py':'a2ab44fcfec701c8cc9dcc1a7b8124f58fe6c54acc8a5c448f2f469a70ae9978',
 'run_iarb.py':'d3dbf081d2ab610efcbc4339840bf4909c83520f5a7f5c49c5cd59842ab72379',
}
def sha(b):return hashlib.sha256(b).hexdigest()
def ck(ok,msg):
    if not ok:raise AssertionError(msg)
for name,h in PINS.items():
    ck(sha((Path(__file__).resolve().parent/name).read_bytes())==h,('dependency pin',name))
import run_fault as guard
import run_ownership as ownership
import run_iarb as iarb
import run_entry as entry
from run_integration import SyntheticVectorFault

SCENARIOS=('device','avec','berr','zero_spurious','reserved','odd','fetch_fault',
           'mixed','duplicate','empty')

def qualify(report):
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    rows=[];counts=Counter()
    for cls in (CPU,RawFrameCPU):
        class Traced(cls):
            def __init__(self):
                super().__init__(b'');self.trace=[];self.fail_address=None
            def ww(self,a,v):
                super().ww(a,v);self.trace.append(['write',a&0xfffff,v&0xffff])
            def rw(self,a):
                if a==self.fail_address:
                    self.trace.append(['read_fault',a&0xfffff,None])
                    raise SyntheticVectorFault()
                v=super().rw(a);self.trace.append(['read',a&0xfffff,v]);return v
        for level in range(1,8):
            for name in SCENARIOS:
                c=Traced();c.jump(0x1fffc);c.set_ccr(0x1101)
                c.set20('S',0x90000);c.d=0x1234;c.e=0xabcd
                ip=0;handler=0x3000
                kind='avec' if name=='avec' else 'berr' if name in ('berr','zero_spurious') else 'device'
                number=(55 if name=='reserved' else 56) if kind=='device' else None
                vector=number if kind=='device' else 16+level if kind=='avec' else 24
                addr=2*vector
                word=0x3001 if name=='odd' else None if name=='fetch_fault' else handler
                c.mem[handler:handler+4]=bytes.fromhex('274c2777')
                if word is not None:c.mem[addr:addr+2]=word.to_bytes(2,'big')
                else:c.fail_address=addr
                values={'zero_spurious':(0,0),'mixed':(0,12),'duplicate':(12,12),'empty':()}.get(name,(2,12))
                modules=tuple(iarb.Module(n,level,v,True) for n,v in zip('AB',values))
                if values:
                    modules+=(iarb.Module('C',1 if level>1 else 2,15,level>1),)
                own=ownership.Ownership(level,modules)
                x=guard.Guarded(c,'e1')
                def snapshot():return dict(cpu=x.state(),ownership=own.snapshot())
                initial=snapshot();receipts=[]
                def aligned():
                    ck(asdict(x.active[-1].s)==own.snapshot()['state'],'IACK states diverged')
                def respond(token,origin,k,n=None):
                    x.open();x.current();aligned()
                    # Ownership gate is first. Rejected replies never reach CPU IACK.
                    own.respond(token,origin,k,n)
                    x.ack(k,n);aligned()
                def reject(label,fn):
                    before=snapshot()
                    try:fn()
                    except ValueError:pass
                    else:raise AssertionError(('unexpected admission',label))
                    after=snapshot()
                    ck(before==after,('mutation on rejection',label))
                    receipts.append(dict(label=label,before=before,after=after))
                    counts['reject']+=1
                bits=(1<<level if level<7 else 0x42)|(2 if level>1 else 0)
                x.ready(bits,level==7);x.start(x.offer(level));aligned()
                frame=snapshot();counts['entry']+=1
                ck(c.steps==0 and x.a.closed and x.ip()==level,'entry is not retirement')
                token=own.offer()
                respond(token,None,'pending')
                ck(snapshot()==frame,'pending changed state')
                counts['pending']+=1
                own.refresh(modules[::-1]);fresh=own.offer()
                origin=None if kind=='berr' else 'B'
                reject('stale_reply',lambda:respond(token,origin,kind,number))
                reject('foreign_reply',lambda:respond(ownership.Ownership(level,modules).offer(),origin,kind,number))
                reject('wrong_origin',lambda:respond(fresh,'A',kind,number))
                reject('early_fetch',x.fetch)
                reject('early_step',lambda:x.step('NOP',handler+2,level))
                if name in ('mixed','duplicate','empty'):
                    reject('unsupported_reply',lambda:respond(fresh,None,'berr'))
                    ck(own.snapshot()['state']['phase']=='await_iack' and c.steps==0 and x.a.closed,
                       'unsupported contention must not dispatch')
                    ck(c.trace==frame['cpu']['trace'],'unsupported trace')
                    counts['pending_unsupported']+=1
                else:
                    respond(fresh,origin,kind,number);counts['terminal_iack']+=1
                    ack=snapshot()
                    ck(ack['ownership']['state']['vector']==vector,'vector selection')
                    ck(c.trace==frame['cpu']['trace'] and c.steps==0,'IACK touched CPU')
                    reject('duplicate_reply',lambda:respond(fresh,origin,kind,number))
                    if name!='reserved':
                        x.fetch()
                        own.fetch(space='data',address=addr,width=2,
                                  outcome='fault' if word is None else 'word',word=word)
                        aligned();counts['fetch']+=1
                        ck(c.trace[-1]==(['read_fault',addr,None] if word is None else ['read',addr,word]),
                           'vector trace')
                    if name in ('reserved','odd','fetch_fault'):
                        ck(x.failed and x.a.snapshot.fault and x.a.closed and c.steps==0,
                           'blocked vector must deny dispatch')
                        ck(entry.sp(c)==0x8fffc,'partial frame preserved')
                        reject('blocked_fetch',x.fetch)
                        reject('blocked_step',lambda:x.step('NOP',handler+2,level))
                        counts['blocked']+=1
                    else:
                        ck(entry.pc(c)==handler and x.a.snapshot.window=='first_handler_instruction',
                           'transfer before retirement')
                        reject('duplicate_fetch',x.fetch)
                        x.offer(None);x.sample(0,False)
                        x.step('NOP',handler+2,level);x.step('RTI',0x1fffc,ip)
                        ck(entry.sp(c)==0x90000 and not x.active and c.ccr()==0x1101,
                           'RTI restoration')
                        counts['ready']+=1;counts['retirement']+=2
                final=snapshot()
                ck(final['cpu']['registers']==initial['cpu']['registers'],'register preservation')
                ck(final['ownership']['modules']==[asdict(m) for m in modules[::-1]],'requests preserved')
                rows.append(dict(cpu=cls.__name__,level=level,case=name,initial=initial,
                                 frame=frame,events=x.events,rejections=receipts,final=final))
                (report/'partial.json').write_text(json.dumps(rows)+'\n')
                print('PASS',cls.__name__,level,name,flush=True)
    counts['cases']=len(rows)
    expected=dict(cases=140,entry=140,pending=140,terminal_iack=98,fetch=84,
                  pending_unsupported=42,blocked=42,ready=56,retirement=112,reject=980)
    ck(dict(counts)==expected,('totals',dict(counts),expected))
    return rows,dict(counts)

def main():
    p=argparse.ArgumentParser();p.add_argument('--firmware-repo',type=Path,required=True)
    p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    a.report.mkdir(parents=True,exist_ok=True)
    ck(not (a.report/'native.json').exists(),'refuse overwrite')
    with tempfile.TemporaryDirectory(prefix='cpu16_iarb_cpu_') as t:
        for name,pin in entry.PINS.items():
            b=subprocess.check_output(['git','-C',str(a.firmware_repo),'show',f'{entry.REV}:tools/{name}'])
            ck((entry.blob(b),sha(b))==pin,('core pin',name));(Path(t)/name).write_bytes(b)
        sys.path.insert(0,t);rows,totals=qualify(a.report)
        for name in ('cpu16','cpu16sim','cpu16frames'):
            ck(Path(sys.modules[name].__file__).resolve().parent==Path(t).resolve(),'import pin')
    result=dict(id=ID,status='PASS',firmwareRevision=entry.REV,corePins=entry.PINS,
                runnerSha256=sha(Path(__file__).read_bytes()),pins=PINS,python=sys.version,
                totals=totals,cases=rows,newISAForms=0,physicalIackCount=0,
                hardwareWakeCount=0,nominalClt=None,observedClt=None,physicalClt=None,rom=None)
    (a.report/'native.json').write_text(json.dumps(result,indent=2)+'\n')
    (a.report/'partial.json').unlink()
    print(ID,'PASS',totals)
if __name__=='__main__':main()
