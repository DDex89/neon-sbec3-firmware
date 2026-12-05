#!/usr/bin/env python3
"""CPU16 Q02: 14 byte bit-manipulation forms, ordinary synthetic memory only.
Reference CPU16RM printed pp. 6-48 and 6-68. No ROM or timing qualification.
"""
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
    'cpu16_memory_regression.py': 'dcb7be8b64589e401dcf19a9725eb3d89d525b84',
}
MASKS = (0, 255, 0x55, 0xaa, 1, 2, 4, 8, 16, 32, 64, 128)
VALUES = (0, 1, 2, 0x3f, 0x40, 0x7f, 0x80, 0x81, 0xfe, 0xff)
CCR = (0, 0xfff0, 0x5550, 0xaaa0)

def targets():
    result = {}
    for i, reg in enumerate('XYZ'):
        for low, mn in ((8, 'BCLR'), (9, 'BSET')):
            result[f'{0x1700 + 16*i + low:04X}'] = (mn, 'IND8, '+reg)
            result[f'{16*i + low:02X}'] = (mn, 'IND16, '+reg)
    result.update({'38': ('BCLR', 'EXT'), '39': ('BSET', 'EXT')})
    return result

def blob(data):
    return hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()

def run(root):
    if not __debug__:
        raise RuntimeError('assertions disabled')
    for name, expected in BLOBS.items():
        data = (root/name).read_bytes()
        if expected not in (blob(data), blob(data.replace(b'\r\n', b'\n'))):
            raise RuntimeError(f'{name}: baseline mismatch')
        print('INPUT', name, expected)
    sys.path.insert(0, str(root.resolve()))
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    from cpu16_memory_regression import operands
    isa = json.loads((root/'cpu16_isa.json').read_text())
    actual = {k.upper(): (v['mn'], v['mode']) for k,v in isa.items()
              if v['mn'] in ('BCLR', 'BSET')}
    assert actual == targets()
    counts = {}
    for opcode, (mn, mode) in sorted(actual.items()):
        fixtures = list(operands(mode))
        assert len(fixtures) == (15 if mode.startswith('IND8') else 21 if mode.startswith('IND16') else 12)
        count = 0
        for i, (arg, setup, address, literal) in enumerate(fixtures):
            assert 0x10000 < address < 0xa0000 and literal is None
            for mask in MASKS:
                image = bytes.fromhex(opcode)+bytes([mask])+arg
                assert len(image) == 4
                for cls in (CPU, RawFrameCPU):
                    cpu = cls(image)
                    for value in range(256) if i==0 else VALUES:
                        expected = value & (255 ^ mask) if mn=='BCLR' else value | mask
                        for status in CCR:
                            cpu.reset_regs()
                            cpu.set_ccr(status)
                            for reg, val in setup.items():
                                setattr(cpu, reg, val)
                            before = cpu.ccr()
                            cpu.mem[address-1:address+2] = bytes([0xa5,value,0x5a])
                            cpu.reads.clear()
                            cpu.writes.clear()
                            cpu.step(0)
                            context = (opcode, mode, address, value, mask, status, cls.__name__)
                            assert cpu.mem[address-1:address+2] == bytes([0xa5,expected,0x5a]), context
                            flags = ((expected>>7)<<11) | ((expected==0)<<10)
                            assert cpu.ccr() == ((before & ~0x0e00) | flags), (context,'CCR')
                            assert (cpu.pk<<16 | cpu.pc) == 4, (context,'PC')
                            assert cpu.reads == cpu.writes == {address}, (context,'access')
                            assert all(getattr(cpu,k)==v for k,v in setup.items()), (context,'index')
                            assert bytes(cpu.mem[:4])==image, (context,'instruction')
                            count += 1
        assert count == (256+(len(fixtures)-1)*len(VALUES))*len(MASKS)*len(CCR)*2
        counts[opcode] = count
        print(opcode, mn, mode, count, 'PASS')
    assert len(counts)==14 and sum(counts.values())==561024
    print(json.dumps({'status':'PASS','forms':len(counts),'executed_steps':sum(counts.values()),
                      'per_opcode':counts,'scope':'byte result, whole CCR on selected states, ordinary memory access and index preservation; no timing'}, indent=2))

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--tools', type=Path, default=Path(__file__).resolve().parent)
    run(p.parse_args().tools)
