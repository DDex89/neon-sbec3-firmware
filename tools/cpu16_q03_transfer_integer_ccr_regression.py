#!/usr/bin/env python3
"""Q03 selected full CCR: remaining register transfers, shifts and integer arithmetic.
Ordinary synthetic registers and normal nonexceptional division only.
Uses previous regression oracles; not independent hardware qualification.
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
    'cpu16_register_transfer_regression.py':'9b5957106f3b681b9b63dffc91295f8b49551480',
    'cpu16_shift_mul_regression.py':'ab35125206d46dcf79b1fc484d8c3cd5f7ec3132',
}
TARGET=["274D","274E","274F","275C","275E","275F","276C","276D","276F","2774","277C","277D","277E","277F","27BB","27F4","27FA","27FC","27FD","27FE","27FF","3704","370C","370D","370E","370F","3714","371C","371D","371E","371F","3724","3725","3726","3727","3728","3729","372A","372B","374E","375E","376E","379C","379D","379E","379F","37AC","37AD","37AE","37AF"]
STATES=tuple(base|c for base in (0,0xfef0,0x5450,0xaaa0) for c in (0,0x100))
ENTRY=0x14000
VALUES=(0,1,0x7f,0x80,0xff,0x100,0x7fff,0x8000,0xffff)
BYTE=(0,1,2,15,16,63,64,126,127,128,129,191,192,253,254,255)
DIV={
 'IDIV':((0,1),(1,2),(7,3),(255,16),(32768,3),(65535,1),(65535,65535),(65534,65535)),
 'FDIV':((0,1),(1,2),(1,3),(7,11),(15,16),(255,256),(32768,65535),(65534,65535)),
 'EDIV':((0,1),(1,2),(7,3),(65536,2),(65537,3),(65535,1),(0x123456,256),(0xffffff,65535)),
 'EDIVS':((0,1),(1,-2),(-7,3),(7,-3),(-7,-3),(-32768,1),(32767,1),(65535,3)),
}

def blob(data):
    return hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()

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
    from cpu16_register_transfer_regression import INDEX, TO_BANK, FROM_BANK, REGS, expected as transfer_expected
    from cpu16_shift_mul_regression import WORD, OPS, signed, shift
    isa=json.loads((root/'cpu16_isa.json').read_text())
    counts={}
    for key in TARGET:
        spec=isa[key]
        mn=spec['mn']
        raw=bytes.fromhex(key)
        assert spec['mode']=='INH' and len(raw)==2
        transfer=mn in INDEX or mn in TO_BANK or mn in FROM_BANK
        shifting=mn[:-1] in OPS and mn[-1] in 'ABDE'
        multiplication=mn in ('MUL','EMUL','EMULS','FMULS')
        assert sum((transfer,shifting,multiplication,mn in DIV))==1
        if transfer:
            cases=list(range(8))
        elif shifting:
            cases=BYTE if mn[-1] in 'AB' else WORD
        elif multiplication:
            vals=BYTE if mn=='MUL' else WORD
            cases=[(v,vals[-1-i]) for i,v in enumerate(vals)]
            cases[-1]=(vals[-1],vals[-1]) if mn=='MUL' else (0x8000,0x8000)
            cases[0]=(0,0)
        else:
            cases=DIV[mn]
        count=0
        for cls in (CPU,RawFrameCPU):
            cpu=cls(b'')
            cpu.mem[ENTRY:ENTRY+2]=raw
            for case in cases:
                for status in STATES:
                    cpu.reset_regs()
                    cpu.d,cpu.e=0x1357,0x2468
                    cpu.ix,cpu.iy,cpu.iz=0x1234,0x4567,0x89ab
                    cpu.ek,cpu.xk,cpu.yk,cpu.zk=2,3,4,5
                    cpu.sk,cpu.sp=6,0x4040
                    cpu.set_ccr(status|(ENTRY>>16))
                    before=cpu.ccr()
                    expected=before
                    if transfer:
                        # Keep stack/index fixtures in ordinary in-bank range.
                        data={r:(0x3400+case*0x20+n*2 if r in 'XYZS' else (case*37+n*17)&(255 if r in 'AB' else 65535)) for n,r in enumerate(REGS)}
                        banks={r:(2+case+n)%8+1 for n,r in enumerate('EXYZS')}
                        for r,a in REGS.items(): setattr(cpu,a,data[r])
                        for r,v in banks.items(): setattr(cpu,r.lower()+'k',v)
                        want=transfer_expected(mn,data,banks)
                    elif shifting:
                        reg=mn[-1].lower()
                        bits=8 if reg in 'ab' else 16
                        setattr(cpu,reg,case)
                        result,n,z,v,c=shift(mn[:-1],case,bits,(before>>8)&1)
                        expected=(before&0xf0ff)|(n<<11)|(z<<10)|(v<<9)|(c<<8)
                    elif multiplication:
                        a,b=case
                        if mn=='MUL':
                            cpu.a,cpu.b=a,b
                            result=a*b
                            expected=(before&~0x100)|(((result>>7)&1)<<8)
                        else:
                            cpu.e,cpu.d=a,b
                            result=(a*b if mn=='EMUL' else signed(a,16)*signed(b,16)*(2 if mn=='FMULS' else 1))&0xffffffff
                            expected=(before&~0x0d00)|((result>>31)<<11)|((result==0)<<10)|(((result>>15)&1)<<8)
                            if mn=='FMULS':
                                expected=(expected&~0x200)|((a==b==0x8000)<<9)
                    else:
                        num,den=case
                        cpu.d=num&65535
                        cpu.e=(num>>16)&65535 if mn in ('EDIV','EDIVS') else 0xa55a
                        cpu.ix=den&65535
                        actual_num=num*65536 if mn=='FDIV' else num
                        q=abs(actual_num)//abs(den)
                        if (actual_num<0)!=(den<0): q=-q
                        rem=actual_num-q*den
                        assert (-32768<=q<=32767) if mn=='EDIVS' else (0<=q<=65535)
                        if mn in ('EDIV','EDIVS'):
                            expected=(before&0xf0ff)|(((q&65535)>>15)<<11)|((q==0)<<10)|((2*abs(rem)>=abs(den))<<8)
                        else:
                            expected=(before&~0x0700)|((q==0)<<10)
                    cpu.reads.clear()
                    cpu.writes.clear()
                    cpu.step(ENTRY)
                    ctx=(key,mn,case,status,cls.__name__)
                    assert cpu.ccr()==expected,(ctx,'whole CCR',cpu.ccr(),expected)
                    assert (cpu.pk<<16|cpu.pc)==ENTRY+2,(ctx,'PC')
                    assert not cpu.reads and not cpu.writes,(ctx,'access')
                    if transfer:
                        got=({r:getattr(cpu,a) for r,a in REGS.items()}, {r:getattr(cpu,r.lower()+'k') for r in banks})
                        assert got==want,(ctx,'transfer result',got,want)
                    elif shifting:
                        assert getattr(cpu,reg)==result,(ctx,'shift result')
                    elif multiplication:
                        assert (cpu.d if mn=='MUL' else cpu.e*65536+cpu.d)==result,(ctx,'multiply result')
                    else:
                        assert (cpu.ix,cpu.d)==(q&65535,rem&65535),(ctx,'division result')
                    count+=1
        assert count==(128 if transfer or mn in DIV else 256)
        counts[key]=count
        print(key,mn,count,'PASS')
    assert len(counts)==50 and sum(counts.values())==9472
    print(json.dumps({'status':'PASS','forms':len(counts),'executed_steps':sum(counts.values()),
                      'per_opcode':counts,'scope':'selected full modeled CCR on transfers, shifts, multiply and normal division; no exceptions or timing'},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--tools',type=Path,default=Path(__file__).resolve().parent)
    run(p.parse_args().tools)
