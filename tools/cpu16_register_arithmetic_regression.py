#!/usr/bin/env python3
"""Q02: 22 ordinary accumulator/index arithmetic forms; synthetic registers only.
CPU16RM glossary: ABA/ABX-Y-Z, ADE/ADX-Y-Z, AEX-Y-Z, AIS/AIX-Y-Z, CBA/SBA/SDE.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

BLOBS = {
    'cpu16sim.py':'f5c4cfb51094d65720a95ce361888025dac3b65c',
    'cpu16frames.py':'eb61ab99665496de6c06d94efd42b32c1cb49e58',
    'cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085',
    'cpu16_isa.json':'63f0b9ba88564ec65ea8768e58d8545180a14047',
}
ACC={'2778':'ADE','2779':'SDE','370A':'SBA','370B':'ABA','371B':'CBA'}
INDEX={'373C':'AIX','373D':'AIY','373E':'AIZ','373F':'AIS',
       '3C':'AIX','3D':'AIY','3E':'AIZ','3F':'AIS',
       '374D':'AEX','375D':'AEY','376D':'AEZ',
       '374F':'ABX','375F':'ABY','376F':'ABZ',
       '37CD':'ADX','37DD':'ADY','37ED':'ADZ'}
CCR=(0,0xfff0,0x5550,0xaaa0)
WORDS=(0,1,2,0x7f,0x80,0xff,0x100,0x3fff,0x4000,0x7ffe,0x7fff,0x8000,0x8001,0xff00,0xfffe,0xffff)
BYTE_OFF=(0,1,2,0x7f,0x80,0x81,0xfe,0xff)
WORD_OFF=(0,1,2,0x7fff,0x8000,0x8001,0xfffe,0xffff)
BASES=(0x20000,0x20001,0x27fff,0x28000,0x2fffe,0x2ffff,0x30000,0x38000)

def blob(data):
    return hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()

def signed(value,bits):
    return value-(1<<bits) if value&(1<<(bits-1)) else value

def indexes(cpu):
    return dict(X=(cpu.xk<<16)|cpu.ix,Y=(cpu.yk<<16)|cpu.iy,
                Z=(cpu.zk<<16)|cpu.iz,S=(cpu.sk<<16)|cpu.sp)

def set_index(cpu,reg,value):
    if reg=='S':
        cpu.sk,cpu.sp=value>>16,value&0xffff
    else:
        setattr(cpu,reg.lower()+'k',value>>16)
        setattr(cpu,'i'+reg.lower(),value&0xffff)

def step(cpu,raw):
    cpu.reads.clear()
    cpu.writes.clear()
    cpu.step(0)
    assert (cpu.pk<<16|cpu.pc)==len(raw)
    assert not cpu.reads and not cpu.writes
    assert bytes(cpu.mem[:len(raw)])==raw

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
    modes=(CPU,RawFrameCPU)
    counts={}
    for opcode,mn in ACC.items():
        assert isa[opcode]['mn']==mn and isa[opcode]['mode']=='INH'
        raw=bytes.fromhex(opcode)
        bits=16 if mn in ('ADE','SDE') else 8
        values=WORDS if bits==16 else range(256)
        mask=(1<<bits)-1
        add=mn in ('ABA','ADE')
        count=0
        for cls in modes:
            cpu=cls(raw)
            for x in values:
                for y in values:
                    total=x+y if add else x-y
                    result=total&mask
                    st=signed(x,bits)+signed(y,bits) if add else signed(x,bits)-signed(y,bits)
                    flags=((result>>(bits-1))<<11)|((result==0)<<10)|((not -(1<<(bits-1))<=st<(1<<(bits-1)))<<9)|((total>mask if add else total<0)<<8)
                    for status in CCR:
                        cpu.reset_regs()
                        cpu.set_ccr(status)
                        if bits==8:
                            cpu.a,cpu.b,cpu.e=x,y,0xa55a
                            expected_d=((x if mn=='CBA' else result)<<8)|y
                            expected_e=0xa55a
                        else:
                            cpu.e,cpu.d=x,y
                            expected_d,expected_e=y,result
                        before=indexes(cpu)
                        expected_ccr=(status&~0x0f00)|flags
                        if mn=='ABA':
                            expected_ccr=(expected_ccr&~0x2000)|((((x&15)+(y&15))>15)<<13)
                        step(cpu,raw)
                        ctx=(mn,x,y,status,cls.__name__)
                        assert (cpu.d,cpu.e)==(expected_d,expected_e),(ctx,'accumulators')
                        assert cpu.ccr()==expected_ccr,(ctx,'CCR',cpu.ccr(),expected_ccr)
                        assert indexes(cpu)==before,(ctx,'indexes')
                        count+=1
        counts[opcode]=count
        assert count==len(values)**2*len(CCR)*2
        print(opcode,mn,count,'PASS')
    for opcode,mn in INDEX.items():
        spec=isa[opcode]
        assert spec['mn']==mn
        reg=mn[-1]
        immediate=mn.startswith('AI')
        width=1 if spec['mode']=='IMM8' else 2 if spec['mode']=='IMM16' else 0
        source=mn[1].lower()
        values=BYTE_OFF if width==1 or source=='b' else WORD_OFF
        count=0
        for value in values:
            raw=bytes.fromhex(opcode)+(value.to_bytes(width,'big') if immediate else b'')
            assert len(raw)==spec['size']
            delta=value if source=='b' else signed(value,8 if width==1 else 16)
            for cls in modes:
                cpu=cls(raw)
                for base in BASES:
                    # SP arithmetic only; no stack memory or target execution.
                    for status in CCR:
                        cpu.reset_regs()
                        cpu.set_ccr(status)
                        cpu.d,cpu.e=0xa55a,0x5aa5
                        if not immediate:
                            setattr(cpu,source,value)
                        d,e=cpu.d,cpu.e
                        set_index(cpu,reg,base)
                        expected=indexes(cpu)
                        expected[reg]=(base+delta)&0xfffff
                        expected_ccr=status
                        if immediate and reg!='S':
                            expected_ccr=(status&~0x0400)|(((expected[reg]&0xffff)==0)<<10)
                        step(cpu,raw)
                        ctx=(opcode,mn,base,value,status,cls.__name__)
                        assert indexes(cpu)==expected,(ctx,'index result',indexes(cpu),expected)
                        assert (cpu.d,cpu.e)==(d,e),(ctx,'accumulator preservation')
                        assert cpu.ccr()==expected_ccr,(ctx,'CCR',cpu.ccr(),expected_ccr)
                        count+=1
        assert count==512
        counts[opcode]=count
        print(opcode,mn,count,'PASS')
    assert len(counts)==22 and sum(counts.values())==1585664
    print(json.dumps({'status':'PASS','forms':len(counts),'executed_steps':sum(counts.values()),
                      'per_opcode':counts,'scope':'ordinary register arithmetic, selected full CCR, no operand memory access or timing'},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--tools',type=Path,default=Path(__file__).resolve().parent)
    run(p.parse_args().tools)
