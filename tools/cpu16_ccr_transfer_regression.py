#!/usr/bin/env python3
"""Q02: six condition-code register instructions, synthetic single-step state.
CPU16RM section 5.9, table 5-29. Interrupt recognition is not tested.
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
TARGET={'372C':'TPD','372D':'TDP','373A':'ANDP','373B':'ORP','37FC':'TPA','37FD':'TAP'}
STATUSES=(0,0xfff0,0x5550,0xaaa0)
WORDS=(0,1,0xf,0x10,0xff,0x100,0x5555,0xaaaa,0x8000,0xffff)
MASKS=(0,0xffff,0x5555,0xaaaa,0xff00,0xff,0xfff0,0xf)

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
    isa=json.loads((root/'cpu16_isa.json').read_text())
    counts={}
    for opcode,mn in TARGET.items():
        spec=isa[opcode]
        assert spec['mn']==mn
        values=MASKS if mn in ('ANDP','ORP') else range(256) if mn=='TAP' else WORDS if mn=='TDP' else (0xa55a,)
        count=0
        for value in values:
            raw=bytes.fromhex(opcode)+(value.to_bytes(2,'big') if mn in ('ANDP','ORP') else b'')
            assert len(raw)==spec['size']
            for cls in (CPU,RawFrameCPU):
                cpu=cls(b'')
                for bank in (0,1,2,3):
                    entry=(bank<<16)|0x4000
                    cpu.mem[entry:entry+len(raw)]=raw
                    states=range(0,65536,16) if mn in ('TPA','TPD') else STATUSES
                    for initial in states:
                        cpu.reset_regs()
                        old=initial|bank
                        cpu.set_ccr(old)
                        cpu.d=(value<<8)|0x5a if mn=='TAP' else value if mn=='TDP' else 0xa55a
                        cpu.e=0x5aa5
                        expected_d=cpu.d
                        expected_ccr=old
                        if mn=='TPA':
                            expected_d=(old&0xff00)|(cpu.d&0xff)
                        elif mn=='TPD':
                            expected_d=old
                        elif mn=='TAP':
                            expected_ccr=(value<<8)|(old&0xff)
                        elif mn=='TDP':
                            expected_ccr=(value&0xfff0)|bank
                        elif mn=='ANDP':
                            expected_ccr=(old&value&0xfff0)|bank
                        elif mn=='ORP':
                            expected_ccr=((old|value)&0xfff0)|bank
                        before=(cpu.ix,cpu.iy,cpu.iz,cpu.sp,cpu.xk,cpu.yk,cpu.zk,cpu.sk,cpu.ek)
                        cpu.reads.clear()
                        cpu.writes.clear()
                        cpu.step(entry)
                        ctx=(opcode,mn,bank,initial,value,cls.__name__)
                        assert cpu.ccr()==expected_ccr,(ctx,'CCR',cpu.ccr(),expected_ccr)
                        assert (cpu.d,cpu.e)==(expected_d,0x5aa5),(ctx,'accumulator')
                        assert (cpu.pk<<16|cpu.pc)==entry+len(raw),(ctx,'PC')
                        assert (cpu.ix,cpu.iy,cpu.iz,cpu.sp,cpu.xk,cpu.yk,cpu.zk,cpu.sk,cpu.ek)==before,(ctx,'register preservation')
                        assert not cpu.reads and not cpu.writes,(ctx,'access')
                        assert bytes(cpu.mem[entry:entry+len(raw)])==raw,(ctx,'instruction')
                        count+=1
        counts[opcode]=count
        print(opcode,mn,count,'PASS')
    assert len(counts)==6 and sum(counts.values())==74560
    print(json.dumps({'status':'PASS','forms':6,'executed_steps':sum(counts.values()),
                      'per_opcode':counts,'scope':'synthetic CCR read/write and register preservation; no interrupt recognition or timing'},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--tools',type=Path,default=Path(__file__).resolve().parent)
    run(p.parse_args().tools)
