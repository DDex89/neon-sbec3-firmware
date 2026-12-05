#!/usr/bin/env python3
"""CPU16 Q02: six ordinary stack data-transfer forms, bounded synthetic RAM.
CPU16RM table 5-28 and glossary 6-171..177.
No reserved masks, address-limit conditions, instruction execution from stack,
prefetch, interrupt or timing claims.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

BLOBS={
    'cpu16sim.py':'f5c4cfb51094d65720a95ce361888025dac3b65c',
    'cpu16frames.py':'eb61ab99665496de6c06d94efd42b32c1cb49e58',
    'cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085',
    'cpu16_isa.json':'63f0b9ba88564ec65ea8768e58d8545180a14047',
}
TARGET={'3708':'PSHA','3709':'PULA','3718':'PSHB','3719':'PULB','34':'PSHM','35':'PULM'}
STACKS=(0x34040,0x35040,0x44040,0x45040)
CCR=(0,0xfff0,0x5550,0xaaa0)
PUSH_ORDER=('D','E','X','Y','Z','K','CCR')
PULL_ORDER=tuple(reversed(PUSH_ORDER))
ENTRY=0x2000

def blob(data):
    return hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()

def state(cpu):
    return dict(D=cpu.d,E=cpu.e,X=cpu.ix,Y=cpu.iy,Z=cpu.iz,
                K=(cpu.ek<<12)|(cpu.xk<<8)|(cpu.yk<<4)|cpu.zk,CCR=cpu.ccr())

def sp(cpu):
    return (cpu.sk<<16)|cpu.sp

def init(cpu,stack,status):
    cpu.reset_regs()
    cpu.d,cpu.e=0xa55a,0x5aa5
    cpu.ix,cpu.iy,cpu.iz=0x1234,0x4567,0x89ab
    cpu.ek,cpu.xk,cpu.yk,cpu.zk=1,2,3,4
    cpu.sk,cpu.sp=stack>>16,stack&0xffff
    cpu.set_ccr(status)
    cpu.reads.clear()
    cpu.writes.clear()

def run(root):
    if not __debug__:
        raise RuntimeError('assertions disabled')
    for name,expected in BLOBS.items():
        data=(root/name).read_bytes()
        if expected not in (blob(data),blob(data.replace(b'\r\n',b'\n'))):
            raise RuntimeError(f'{name}: baseline mismatch')
        print('INPUT',name,expected)
    sys.path.insert(0,str(root.resolve()))
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    isa=json.loads((root/'cpu16_isa.json').read_text())
    counts={}
    for opcode,mn in TARGET.items():
        assert isa[opcode]['mn']==mn and isa[opcode]['size']==2
        multi=mn in ('PSHM','PULM')
        push=mn.startswith('PSH')
        count=0
        for cls in (CPU,RawFrameCPU):
            cpu=cls(b'')
            for stack in STACKS:
                lo,hi=stack-32,stack+34
                for status in CCR:
                    for value in range(128 if multi else 256):
                        init(cpu,stack,status)
                        raw=bytes.fromhex(opcode)+(bytes([value]) if multi else b'')
                        cpu.mem[ENTRY:ENTRY+2]=raw
                        cpu.mem[lo:hi]=bytes([0xa5])*(hi-lo)
                        expected=state(cpu)
                        delta=0
                        access=set()
                        if not multi:
                            reg=mn[-1].lower()
                            if push:
                                setattr(cpu,reg,value)
                                expected=state(cpu)
                                delta=-1
                                address=stack+1
                            else:
                                delta=1
                                address=stack+2
                                cpu.mem[address]=value
                                expected['D']=(expected['D']&255)|(value<<8) if reg=='a' else (expected['D']&0xff00)|value
                            access={address}
                        else:
                            order=PUSH_ORDER if push else PULL_ORDER
                            selected=[r for bit,r in enumerate(order) if value&(1<<bit)]
                            delta=(-2 if push else 2)*len(selected)
                            for i,r in enumerate(selected):
                                address=stack-2*i if push else stack+2*(i+1)
                                access.update((address,address+1))
                                if not push:
                                    # Preloaded ordinary saved register values, not a control-flow frame.
                                    word={'D':0x1357,'E':0x2468,'X':0x3456,'Y':0x5678,
                                          'Z':0x789a,'K':0x4321,'CCR':0x5aa0}[r]
                                    cpu.mem[address:address+2]=word.to_bytes(2,'big')
                                    expected[r]=word
                        assert all(lo<a<hi-1 for a in access)
                        memory=bytearray(cpu.mem[lo:hi])
                        if push:
                            if multi:
                                for i,r in enumerate(selected):
                                    offset=stack-2*i-lo
                                    memory[offset:offset+2]=expected[r].to_bytes(2,'big')
                            else:
                                memory[stack+1-lo]=value
                        cpu.step(ENTRY)
                        ctx=(opcode,mn,stack,status,value,cls.__name__)
                        assert state(cpu)==expected,(ctx,'register data',state(cpu),expected)
                        assert sp(cpu)==stack+delta,(ctx,'SP')
                        assert bytes(cpu.mem[lo:hi])==memory,(ctx,'bounded data memory')
                        assert cpu.writes==(access if push else set()),(ctx,'writes')
                        assert cpu.reads==(set() if push else access),(ctx,'architectural data reads')
                        assert (cpu.pk<<16|cpu.pc)==ENTRY+2,(ctx,'PC')
                        assert bytes(cpu.mem[ENTRY:ENTRY+2])==raw,(ctx,'instruction')
                        count+=1
        assert count==(128 if multi else 256)*len(STACKS)*len(CCR)*2
        counts[opcode]=count
        print(opcode,mn,count,'PASS')
    assert len(counts)==6 and sum(counts.values())==40960
    print(json.dumps({'status':'PASS','forms':6,'executed_steps':sum(counts.values()),
                      'per_opcode':counts,'scope':'bounded ordinary stack data transfers, selected full CCR, SP, register preservation; no prefetch or timing'},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--tools',type=Path,default=Path(__file__).resolve().parent)
    run(p.parse_args().tools)
