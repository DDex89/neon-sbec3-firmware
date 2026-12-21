#!/usr/bin/env python3
"""Opt-in CPU16 accepted IRQ7 frame/RTI test, synthetic flat memory only."""
import argparse, hashlib, itertools, json, subprocess, sys, tempfile
from pathlib import Path

ID='CPU16-G05-IRQ7-ENTRY-01-20261212'
REV='afa7bdb4043e2b3341a329a5c1bcca48dba3304e'
PINS={
 'cpu16sim.py':('f5c4cfb51094d65720a95ce361888025dac3b65c','e25e892c6c3335bcdff2a11519dc8727e1ea3d53041223c1eaa7be21f888f479'),
 'cpu16frames.py':('eb61ab99665496de6c06d94efd42b32c1cb49e58','ffd8ab86932565e82c53d6a0ee9687afcf5d64515006efd54a158621c511701a'),
 'cpu16.py':('9da4a5068bda97cd35f7b0f7556c166edeee2085','b4f2055a5c6beb8e3e8428bfd698806967778ee0251c32931803bf4dd173554b'),
 'cpu16_isa.json':('63f0b9ba88564ec65ea8768e58d8545180a14047','21282fd2a52d9b0154bedbe3c6099a89894c5b79b00e6c7f53bca81b8a39d96f')}
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(('blob %d\0'%len(b)).encode()+b).hexdigest()
def check(ok,msg):
    if not ok:raise AssertionError(msg)
def pc(c):return (c.pk<<16)|c.pc
def sp(c):return (c.sk<<16)|c.sp

def enter_accepted_irq7(c,handler):
    """Already accepted level 7 at running boundary; caller supplies handler.
    No sampling, IACK/vector lookup, wake or fault-rollback policy."""
    if type(handler) is not int or not 0<=handler<=0xfffe or handler&1:
        raise ValueError('even bank-zero handler required')
    if c.suspended is not None or pc(c)&1:
        raise ValueError('running even instruction boundary required')
    # Stack the pipeline-adjusted return, then clear PK and set IP=7.
    c._push_return(pc(c)+6)
    c.set_ccr((c.ccr()&0xff1f)|0xe0,pk=False)
    c.jump(handler)

def qualify(report):
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    rows=[]; guards=[]
    def save():
        (report/'partial.json').write_text(json.dumps(dict(cases=rows,guards=guards))+'\n')
    for cls in (CPU,RawFrameCPU):
        class Traced(cls):
            def __init__(self):
                super().__init__(b'')
                self.trace=[]
            def ww(self,a,v):
                super().ww(a,v)
                self.trace.append(['write',a&0xfffff,v&0xffff])
            def rw(self,a):
                v=super().rw(a)
                self.trace.append(['read',a&0xfffff,v])
                return v
        for bank,off,ip,flags in itertools.product(range(16),(0x100,0xfffa,0xfffc,0xfffe),range(8),(0,0xff10)):
            c=Traced()
            p=(bank<<16)|off
            old=flags|(ip<<5)|bank
            stack=0x88000 if flags==0 else 0x90000
            handler=0x3000 if flags==0 else 0x4000
            c.jump(p); c.set_ccr(old); c.set20('S',stack)
            c.d=0x1234;c.e=0xabcd;c.ix=0x2345;c.iy=0x3456;c.iz=0x4567
            other=(c.d,c.e,c.ix,c.iy,c.iz,c.ek,c.xk,c.yk,c.zk)
            c.mem[handler:handler+4]=bytes.fromhex('274c2777')
            raw=(p+6)%0x100000
            word=(old&0xfff0)|(raw>>16)
            expected=[['write',stack,raw&0xffff],['write',stack-2,word]]
            enter_accepted_irq7(c,handler)
            entry=[pc(c),sp(c),c.ccr(),c.steps]
            check(entry==[handler,stack-4,(old&0xff10)|0xe0,0],('entry',p,ip,flags,entry))
            check(c.trace==expected,('entry trace',c.trace,expected))
            check(bytes(c.mem[stack-2:stack+2])==word.to_bytes(2,'big')+(raw&0xffff).to_bytes(2,'big'),'frame bytes')
            check(c.writes==set(range(stack-2,stack+2)) and not c.reads,'entry data footprint')
            c.step(handler)
            check(c.ins.mn=='NOP' and pc(c)==handler+2 and c.steps==1,'first instruction')
            c.step(handler+2)
            expected += [['read',stack-2,word],['read',stack,raw&0xffff]]
            final=[pc(c),sp(c),c.ccr(),c.steps]
            check(c.ins.mn=='RTI' and final==[p,stack,old,2],('RTI',p,ip,flags,final))
            check(c.trace==expected and c.reads==set(range(stack-2,stack+2)),'RTI data footprint')
            check(other==(c.d,c.e,c.ix,c.iy,c.iz,c.ek,c.xk,c.yk,c.zk),'register preservation')
            rows.append(dict(cpu=cls.__name__,pc=p,ip=ip,flags=flags,stack=stack,handler=handler,
                entry=entry,final=final,trace=c.trace))
            if len(rows)%128==0:
                save();print('PASS matrix rows',len(rows),flush=True)
        for name,mode,p,handler in (
            ('WAI','WAI',0x100,0x3000),('BGND','BGND',0x100,0x3000),
            ('LPSTOP','LPSTOP',0x100,0x3000),('odd_pc',None,0x101,0x3000),
            ('odd_handler',None,0x100,0x3001),('high_handler',None,0x100,0x10000),
            ('negative_handler',None,0x100,-2),('bool_handler',None,0x100,True)):
            c=Traced();c.jump(p);c.suspended=mode
            def snapshot():
                return (pc(c),sp(c),c.ccr(),c.steps,c.suspended,c._lpstop_ip,
                        sha(c.mem),tuple(c.trace),tuple(sorted(c.reads)),tuple(sorted(c.writes)))
            before=snapshot()
            try:enter_accepted_irq7(c,handler)
            except ValueError:pass
            else:raise AssertionError(('invalid admission',name))
            check(before==snapshot(),'rejected entry mutated state')
            guards.append(dict(cpu=cls.__name__,case=name,status='PASS'))
            print('PASS',cls.__name__,name,flush=True)
        save()
    check(len(rows)==2048 and len(guards)==16,'case totals')
    return rows,guards

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--firmware-repo',required=True,type=Path)
    p.add_argument('--report',required=True,type=Path)
    a=p.parse_args();a.report.mkdir(parents=True,exist_ok=True)
    check(not (a.report/'native.json').exists(),'refuse overwrite')
    with tempfile.TemporaryDirectory(prefix='cpu16_entry_') as t:
        for name,pin in PINS.items():
            b=subprocess.check_output(['git','-C',str(a.firmware_repo),'show',f'{REV}:tools/{name}'])
            check((blob(b),sha(b))==pin,('source pin',name))
            (Path(t)/name).write_bytes(b)
        sys.path.insert(0,t)
        rows,guards=qualify(a.report)
        for name in ('cpu16','cpu16sim','cpu16frames'):
            check(Path(sys.modules[name].__file__).resolve().parent==Path(t).resolve(),'import pin')
    result=dict(id=ID,status='PASS',firmwareRevision=REV,corePins=PINS,
        runnerSha256=sha(Path(__file__).read_bytes()),python=sys.version,
        totals=dict(entries=len(rows),rti=len(rows),nop=len(rows),guards=len(guards)),
        cases=rows,guards=guards,newISAForms=0,nominalClt=None,observedClt=None,physicalClt=None,
        rom=None,hardwareWakeCount=0,iackCount=0,vectorFetchCount=0)
    (a.report/'native.json').write_text(json.dumps(result,indent=2)+'\n')
    (a.report/'partial.json').unlink()
    print(ID,'PASS',result['totals'])
if __name__=='__main__':main()
