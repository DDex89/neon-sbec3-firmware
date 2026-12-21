#!/usr/bin/env python3
"""Synthetic CPU16 frame -> logical IACK -> vector word -> handler -> RTI."""
import argparse, hashlib, json, subprocess, sys, tempfile
from pathlib import Path
from dataclasses import asdict
import run_iack as contract
import run_entry as entry

ID='CPU16-G05-IACK-VECTOR-INTEGRATION-01-20261212'
PINS={'run_iack.py':'560d14f54270c844806728afdc9e169a91a0183c0c5577cfbd8c9f8f390479f4',
      'run_entry.py':'7efb805b96f741ff216e908b1f7a9b6043f2487b3ec4d848c91ccd479f44de50'}
def ck(ok,msg):
    if not ok: raise AssertionError(msg)
def sha(b): return hashlib.sha256(b).hexdigest()
for name,h in PINS.items():
    ck(sha((Path(__file__).resolve().parent/name).read_bytes())==h,('pin',name))

class SyntheticVectorFault(Exception):
    pass

class Transaction:
    """Single synthetic entry, caller supplies selected level and normalized response.
    No recognition, physical IACK, IARB, wake, rollback or fault recovery."""
    def __init__(self,c):
        self.c=c;self.s=None;self.poisoned=False;self.events=[]
    def snapshot(self):
        c=self.c
        return dict(pc=entry.pc(c),sp=entry.sp(c),ccr=c.ccr(),steps=c.steps,
                    suspended=c.suspended,registers=[c.d,c.e,c.ix,c.iy,c.iz,c.k()],
                    reads=sorted(c.reads),writes=sorted(c.writes),trace=list(c.trace),
                    transaction=None if self.s is None else asdict(self.s),poisoned=self.poisoned)
    def log(self,name,**kw):
        self.events.append(dict(event=name,state=self.snapshot(),**kw))
    def start(self,level):
        c=self.c
        s=contract.begin(level)
        if self.poisoned or self.s is not None or c.suspended is not None or entry.pc(c)&1 or (level<7 and level<=((c.ccr()>>5)&7)):
            raise ValueError('entry precondition')
        self.s=s
        try:
            # Logical frame and IP transition precede acknowledge.
            c._push_return(entry.pc(c)+6)
            c.set_ccr((c.ccr()&0xff10)|(level<<5))
        except Exception:
            self.poisoned=True
            self.log('entry_error')
            raise
        self.log('frame')
    def ack(self,kind,number=None):
        if self.poisoned or self.s is None: raise ValueError('no active transaction')
        self.s=contract.acknowledge(self.s,kind,number)
        self.log('iack',kind=kind,number=number)
    def fetch(self):
        if self.poisoned or self.s is None or self.s.phase!='await_fetch': raise ValueError('fetch not admitted')
        c=self.c;a=self.s.address
        try:
            word=c.rw(a)
        except SyntheticVectorFault:
            self.s=contract.fetch(self.s,space='data',address=a,width=2,outcome='fault')
            self.log('fetch_fault',address=a,space='data',width=2)
            return
        except Exception:
            self.poisoned=True
            self.log('unexpected_fetch_error',address=a)
            raise
        try:
            self.s=contract.fetch(self.s,space='data',address=a,width=2,outcome='word',word=word)
            self.log('fetch',address=a,space='data',width=2,word=word)
            if self.s.phase=='ready':
                c.jump(self.s.handler)
                self.log('transfer')
        except Exception:
            self.poisoned=True
            self.log('transfer_error')
            raise
    def step(self,mnemonic):
        if self.poisoned or self.s is None or self.s.phase!='ready': raise ValueError('execution not admitted')
        try:
            self.c.step(entry.pc(self.c))
            ck(self.c.ins.mn==mnemonic,('instruction',mnemonic))
        except Exception:
            self.poisoned=True
            self.log('step_error')
            raise
        self.log('step',mnemonic=mnemonic)

def qualify(report):
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    rows=[];guards=[]
    def save():
        (report/'partial.json').write_text(json.dumps(dict(cases=rows,guards=guards))+'\n')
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
        def make(ip,pc=0x1fffc,mode=None):
            c=Traced();c.jump(pc);c.set_ccr(0x1100|(ip<<5)|(pc>>16))
            c.set20('S',0x90000);c.d=0x1234;c.e=0xabcd;c.suspended=mode
            return Transaction(c)
        def reject(t,fn):
            before=t.snapshot();digest=sha(t.c.mem)
            try:fn()
            except ValueError:pass
            else:raise AssertionError('unexpected admission')
            ck(before==t.snapshot() and digest==sha(t.c.mem),'rejection mutated CPU or contract')
            return digest
        scenarios=(('device_uninitialized','device',15,0x3000,'ready'),
                   ('device_first','device',56,0x3000,'ready'),
                   ('device_last','device',255,0x3000,'ready'),
                   ('autovector','avec',None,0x4000,'ready'),
                   ('spurious','berr',None,0x4000,'ready'),
                   ('reset_word','device',0,0,'blocked'),
                   ('device_reserved','device',55,0,'blocked'),
                   ('device_autovector','device',23,0,'blocked'),
                   ('odd_handler','device',56,0x3001,'blocked'),
                   ('vector_fault','avec',None,None,'blocked'))
        for level in range(1,8):
            for ip in range(8 if level==7 else level):
                for name,kind,number,handler,expected in scenarios:
                    t=make(ip);c=t.c
                    v=number if kind=='device' else (0x10+level if kind=='avec' else 0x18)
                    address=2*v
                    if handler is not None: c.mem[address:address+2]=handler.to_bytes(2,'big')
                    if name=='vector_fault':c.fail_address=address
                    if expected=='ready':c.mem[handler:handler+4]=bytes.fromhex('274c2777')
                    before=t.snapshot();t.log('initial')
                    t.start(level)
                    raw=(before['pc']+6)&0xfffff;word=(before['ccr']&0xfff0)|(raw>>16)
                    trace=[['write',0x90000,raw&0xffff],['write',0x8fffe,word]]
                    frame=t.snapshot()
                    ck(frame['pc']==(before['pc']&0xffff) and frame['sp']==0x8fffc and
                       frame['ccr']==((before['ccr']&0xff10)|(level<<5)) and frame['steps']==0 and
                       frame['trace']==trace and frame['reads']==[],'frame before ack')
                    reject(t,t.fetch);reject(t,lambda:t.step('NOP'))
                    old=t.s;t.ack('pending');ck(t.s is old and t.c.trace==trace,'pending changed state')
                    t.ack(kind,number)
                    ck(t.s.vector==v and t.s.address==address and t.s.logical_iack==1 and
                       t.c.trace==trace and c.steps==0,'ack ordering')
                    reject(t,lambda:t.ack(kind,number));reject(t,lambda:t.step('NOP'))
                    if t.s.phase=='await_fetch':
                        t.fetch()
                        trace.append(['read_fault' if handler is None else 'read',address,handler])
                        ck(c.trace==trace and t.s.logical_fetch==1,'vector read order')
                    else:
                        reject(t,t.fetch)
                        ck(t.s.logical_fetch==0,'blocked vector read')
                    ck(t.s.phase==expected and c.steps==0,'phase before execution')
                    reject(t,t.fetch)
                    if expected=='ready':
                        ck(entry.pc(c)==handler and (c.ccr()>>5)&7==level,'handler transfer')
                        t.step('NOP');ck(entry.pc(c)==handler+2,'first handler instruction')
                        t.step('RTI')
                        trace.extend([['read',0x8fffe,word],['read',0x90000,raw&0xffff]])
                        ck([entry.pc(c),entry.sp(c),c.ccr(),c.steps]==[before['pc'],before['sp'],before['ccr'],2],'return')
                    else:
                        reject(t,lambda:t.step('NOP'))
                        reason={'odd_handler':'odd_handler_out_of_scope','vector_fault':'vector_fetch_fault_unqualified'}.get(name,'device_vector_out_of_scope')
                        ck(t.s.reason==reason and entry.pc(c)==frame['pc'] and entry.sp(c)==frame['sp'] and
                           c.ccr()==frame['ccr'] and c.steps==0,'blocked entry not preserved')
                    final=t.snapshot()
                    ck(final['trace']==trace and final['registers']==before['registers'],'final state')
                    rows.append(dict(cpu=cls.__name__,case=name,level=level,ip=ip,events=t.events,final=final))
                    if len(rows)%50==0: save();print('PASS cases',len(rows),flush=True)
        for name,ip,pc,mode,level in (
            ('masked_equal',3,0x100,None,3),('masked_lower',7,0x100,None,6),
            ('invalid_zero',0,0x100,None,0),('invalid_eight',0,0x100,None,8),
            ('invalid_bool',0,0x100,None,True),('odd_pc',0,0x101,None,7),
            ('wai',0,0x100,'WAI',7),('bgnd',0,0x100,'BGND',7),('lpstop',0,0x100,'LPSTOP',7)):
            t=make(ip,pc,mode);before=t.snapshot();digest=reject(t,lambda:t.start(level))
            guards.append(dict(cpu=cls.__name__,case=name,before=before,after=t.snapshot(),memorySha256=digest))
        save()
    events=[e for row in rows for e in row['events']]
    totals=dict(cases=len(rows),guards=len(guards),events=len(events))
    for name in ('frame','iack','fetch','fetch_fault','transfer','step'):
        totals[name]=sum(e['event']==name for e in events)
    totals['logicalIack']=sum(r['final']['transaction']['logical_iack'] for r in rows)
    totals['logicalFetch']=sum(r['final']['transaction']['logical_fetch'] for r in rows)
    totals['blocked']=sum(r['final']['transaction']['phase']=='blocked' for r in rows)
    ck({k:totals[k] for k in ('cases','guards','frame','logicalIack','logicalFetch','transfer','step','blocked','fetch_fault')}==
       dict(cases=580,guards=18,frame=580,logicalIack=580,logicalFetch=406,transfer=290,step=580,blocked=290,fetch_fault=58),totals)
    return rows,guards,totals

def main():
    p=argparse.ArgumentParser();p.add_argument('--firmware-repo',type=Path,required=True)
    p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    a.report.mkdir(parents=True,exist_ok=True)
    ck(not (a.report/'native.json').exists(),'refuse overwrite')
    with tempfile.TemporaryDirectory(prefix='cpu16_iack_') as t:
        for name,pin in entry.PINS.items():
            b=subprocess.check_output(['git','-C',str(a.firmware_repo),'show',f'{entry.REV}:tools/{name}'])
            ck((entry.blob(b),sha(b))==pin,('core pin',name));(Path(t)/name).write_bytes(b)
        sys.path.insert(0,t);rows,guards,totals=qualify(a.report)
        for name in ('cpu16','cpu16sim','cpu16frames'):
            ck(Path(sys.modules[name].__file__).resolve().parent==Path(t).resolve(),'import pin')
    result=dict(id=ID,status='PASS',firmwareRevision=entry.REV,corePins=entry.PINS,
        runnerSha256=sha(Path(__file__).read_bytes()),pins=PINS,python=sys.version,
        totals=totals,cases=rows,guards=guards,newISAForms=0,physicalIackCount=0,
        hardwareWakeCount=0,nominalClt=None,observedClt=None,physicalClt=None,rom=None)
    (a.report/'native.json').write_text(json.dumps(result,indent=2)+'\n')
    (a.report/'partial.json').unlink()
    print(ID,'PASS',totals)
if __name__=='__main__': main()
