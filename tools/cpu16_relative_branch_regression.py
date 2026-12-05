#!/usr/bin/env python3
"""Q02: ordinary synthetic CPU16 relative and bit-branch functional checks.
Single instruction per case; no target execution, ROM, hardware or timing.
CPU16RM 7.3: relative displacement is based on instruction address + 6.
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
    'cpu16_memory_regression.py':'dcb7be8b64589e401dcf19a9725eb3d89d525b84',
}
SUFFIXES = ('RA','RN','HI','LS','CC','CS','NE','EQ','VC','VS','PL','MI','GE','LT','GT','LE')
OFFSETS = {1:(-128,-64,-2,0,2,64,126),2:(-32768,-256,-2,0,2,254,32766)}
BIT_OFFSETS = {1:(-128,-2,0,2,126),2:(-32768,-2,0,2,32766)}
MASKS=(0,255,0x55,0xaa,1,128)
VALUES=(0,255,0x55,0xaa,1,128,127,254)
MASK20=0xfffff

def blob(data):
    return hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()

def predicates(flags):
    n,z,v,c=(bool(flags & b) for b in (8,4,2,1))
    return (True,False,not c and not z,c or z,not c,c,not z,z,
            not v,v,not n,n,n==v,n!=v,not z and n==v,z or n!=v)

def registers(cpu):
    return (cpu.d,cpu.e,cpu.ix,cpu.iy,cpu.iz,cpu.sp,cpu.xk,cpu.yk,cpu.zk,cpu.sk,cpu.ek)

def check(cpu,entry,raw,expected,status,reads):
    before=registers(cpu)
    cpu.reads.clear()
    cpu.writes.clear()
    cpu.step(entry)
    ctx=(raw.hex(),entry,status,expected,cpu.__class__.__name__)
    assert (cpu.pk<<16|cpu.pc)==expected,(ctx,'PC')
    assert cpu.ccr()==((status&0xfff0)|(expected>>16)),(ctx,'CCR')
    assert cpu.reads==reads and not cpu.writes,(ctx,'access')
    assert registers(cpu)==before,(ctx,'register preservation')
    assert bytes(cpu.mem[entry:entry+len(raw)])==raw,(ctx,'instruction')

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
    from cpu16_memory_regression import operands
    isa=json.loads((root/'cpu16_isa.json').read_text())
    modes=(CPU,RawFrameCPU)
    counts={}
    for index,suffix in enumerate(SUFFIXES):
        for width in (1,2):
            key=f'{0xb0+index:02X}' if width==1 else f'{0x3780+index:04X}'
            mn=('B' if width==1 else 'LB')+suffix
            assert isa[key]['mn']==mn and isa[key]['mode']==('REL8' if width==1 else 'REL16')
            count=0
            for cls in modes:
                cpu=cls(b'')
                for entry in (0x24000,0x48000,0x68000):
                    for offset in OFFSETS[width]:
                        raw=bytes.fromhex(key)+offset.to_bytes(width,'big',signed=True)
                        assert len(raw)==isa[key]['size']
                        cpu.mem[entry:entry+len(raw)]=raw
                        for flags in range(16):
                            for aux in (0,0xf0f0):
                                cpu.reset_regs()
                                status=aux|(flags<<8)|(entry>>16)
                                cpu.set_ccr(status)
                                expected=(entry+6+offset if predicates(flags)[index] else entry+len(raw))&MASK20
                                check(cpu,entry,raw,expected,status,set())
                                count+=1
            assert count==1344
            counts[key]=count
            print(key,mn,count,'PASS')
    bit_targets={k:v for k,v in isa.items() if v['mn'] in ('BRCLR','BRSET')}
    assert len(bit_targets)==14
    entry=0xb4000
    for key,spec in sorted(bit_targets.items()):
        mn,mode=spec['mn'],spec['mode']
        width=1 if mode.startswith('IND8') else 2
        fixtures=list(operands(mode))
        assert len(fixtures)==(15 if width==1 else 12 if mode=='EXT' else 21)
        count=0
        for cls in modes:
            cpu=cls(b'')
            for arg,setup,address,literal in fixtures:
                assert literal is None and 0x10000<address<0xa0000
                for offset in BIT_OFFSETS[width]:
                    for mask in MASKS:
                        raw=bytes.fromhex(key)+bytes([mask])+arg+offset.to_bytes(width,'big',signed=True)
                        assert len(raw)==spec['size']
                        cpu.mem[entry:entry+len(raw)]=raw
                        for value in VALUES:
                            for initial in (0,0xfff0):
                                cpu.reset_regs()
                                status=initial|(entry>>16)
                                cpu.set_ccr(status)
                                for reg,val in setup.items():
                                    setattr(cpu,reg,val)
                                cpu.mem[address-1:address+2]=bytes([0xa5,value,0x5a])
                                taken=all(bool(value & (1<<i))==(mn=='BRSET') for i in range(8) if mask&(1<<i))
                                expected=(entry+6+offset if taken else entry+len(raw))&MASK20
                                check(cpu,entry,raw,expected,status,{address})
                                assert cpu.mem[address-1:address+2]==bytes([0xa5,value,0x5a])
                                count+=1
        assert count==len(fixtures)*960
        counts[key]=count
        print(key,mn,mode,count,'PASS')
    assert len(counts)==46 and sum(counts.values())==273408
    print(json.dumps({'status':'PASS','forms':len(counts),'executed_steps':sum(counts.values()),
                      'per_opcode':counts,'scope':'single-step relative and bit-branch conditions, PC, selected full CCR, register preservation and ordinary memory access; no timing'},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--tools',type=Path,default=Path(__file__).resolve().parent)
    run(p.parse_args().tools)
