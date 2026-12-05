#!/usr/bin/env python3
"""Q02: missing ordinary register unary arithmetic, no firmware or hardware."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

BLOBS = {
    'cpu16sim.py': 'f5c4cfb51094d65720a95ce361888025dac3b65c',
    'cpu16frames.py': 'eb61ab99665496de6c06d94efd42b32c1cb49e58',
    'cpu16.py': '9da4a5068bda97cd35f7b0f7556c166edeee2085',
    'cpu16_isa.json': '63f0b9ba88564ec65ea8768e58d8545180a14047',
    'cpu16_rmw_halfcarry_regression.py': '358388032087cf4cf1b9f9e4230a852634038a7c',
}
TARGET = {
    '2770':'COME','2772':'NEGE','2775':'CLRE','2776':'TSTE',
    '27F0':'COMD','27F2':'NEGD','27F5':'CLRD','27F6':'TSTD',
    '3700':'COMA','3701':'DECA','3702':'NEGA','3703':'INCA','3705':'CLRA','3706':'TSTA',
    '3710':'COMB','3711':'DECB','3712':'NEGB','3713':'INCB','3715':'CLRB','3716':'TSTB',
}
def blob(data):
    return hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()

def run(root):
    if not __debug__:
        raise RuntimeError('assertions disabled')
    for name, expected in BLOBS.items():
        data = (root/name).read_bytes()
        if expected not in (blob(data),blob(data.replace(b'\r\n',b'\n'))):
            raise RuntimeError(f'{name}: baseline mismatch')
        print('INPUT',name,expected)
    sys.path.insert(0,str(root.resolve()))
    from cpu16_rmw_halfcarry_regression import oracle, WORDS, MODES
    isa = json.loads((root/'cpu16_isa.json').read_text())
    assert len(TARGET)==20
    assert len(WORDS)==16 and len(MODES)==2
    counts = {}
    for opcode,mn in sorted(TARGET.items()):
        assert isa[opcode]['mn']==mn and isa[opcode]['mode']=='INH' and isa[opcode]['size']==2
        reg=mn[-1].lower()
        op=mn[:-1]
        bits=8 if reg in ('a','b') else 16
        raw=bytes.fromhex(opcode)
        count=0
        for cls in MODES:
            cpu=cls(raw)
            for value in range(256) if bits==8 else WORDS:
                for carry in (0,1):
                    for old in (0,1):
                        cpu.reset_regs()
                        cpu.d=0xa55a
                        cpu.e=0x5aa5
                        setattr(cpu,reg,value)
                        before_d,before_e=cpu.d,cpu.e
                        before_idx=(cpu.ix,cpu.iy,cpu.iz,cpu.sp,cpu.xk,cpu.yk,cpu.zk,cpu.sk)
                        cpu.n=cpu.z=cpu.v=old
                        cpu.c=carry
                        cpu.reads.clear()
                        cpu.writes.clear()
                        result,n,z,v,c=oracle(op,value,bits,carry)
                        cpu.step(0)
                        ctx=(opcode,mn,cls.__name__,value,carry,old)
                        assert (getattr(cpu,reg),cpu.n,cpu.z,cpu.v,cpu.c)==(result,n,z,v,c),ctx
                        expected_d=(before_d&0xff)|(result<<8) if reg=='a' else (before_d&0xff00)|result if reg=='b' else result if reg=='d' else before_d
                        assert cpu.d==expected_d and cpu.e==(result if reg=='e' else before_e),(ctx,'accumulator preservation')
                        assert (cpu.ix,cpu.iy,cpu.iz,cpu.sp,cpu.xk,cpu.yk,cpu.zk,cpu.sk)==before_idx,(ctx,'register preservation')
                        assert (cpu.pk<<16|cpu.pc)==2 and not cpu.reads and not cpu.writes,(ctx,'PC/access')
                        assert bytes(cpu.mem[:2])==raw,(ctx,'instruction')
                        count+=1
        assert count==(256 if bits==8 else 16)*8
        counts[opcode]=count
        print(opcode,mn,count,'PASS')
    assert sum(counts.values())==25600
    print(json.dumps({'status':'PASS','forms':20,'executed_steps':sum(counts.values()),'per_opcode':counts,'scope':'register result, NZVC, accumulator aliases, index preservation and PC; not whole CCR or timing'},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--tools',type=Path,default=Path(__file__).resolve().parent)
    run(p.parse_args().tools)
