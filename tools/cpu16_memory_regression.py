#!/usr/bin/env python3
"""Synthetic CPU16 load/store regression on ordinary model memory."""
import json
from pathlib import Path
from collections import Counter
from cpu16sim import CPU
from cpu16frames import RawFrameCPU

ISA = json.loads(Path(__file__).with_name('cpu16_isa.json').read_text())
REGS = {'A': ('a', 1), 'B': ('b', 1), 'D': ('d', 2),
        'E': ('e', 2), 'X': ('ix', 2), 'Y': ('iy', 2), 'Z': ('iz', 2), 'S': ('sp', 2)}


def operands(mode):
    if mode == 'IMM8':
        for v in (0, 1, 127, 128, 255):
            yield bytes([v]), {}, None, v
    elif mode == 'IMM16':
        for v in (0, 1, 255, 256, 32767, 32768, 65535):
            yield v.to_bytes(2, 'big'), {}, None, v
    elif mode == 'EXT':
        for bank in (2, 5, 9):
            for addr in (0x2000, 0x2001, 0x7fff, 0x8000):
                yield addr.to_bytes(2, 'big'), {'ek': bank}, bank*65536+addr, None
    elif mode.startswith(('IND8, ', 'IND16, ', 'E, ')):
        r = mode[-1].lower()
        offsets = (0, 1, 127, 128, 255) if mode.startswith('IND8') else (-32768, -257, -1, 0, 1, 257, 32767)
        for base in (0x28000, 0x58001, 0x98000):
            for off in offsets:
                regs = {r+'k': base>>16, 'i'+r: base&65535}
                if mode.startswith('E, '):
                    regs['e'] = off&65535
                    data = b''
                else:
                    data = (off&255).to_bytes(1, 'big') if mode.startswith('IND8') else (off&65535).to_bytes(2, 'big')
                yield data, regs, base+off, None


def main():
    counts = Counter()
    for opcode, spec in ISA.items():
        mn, mode = spec['mn'], spec['mode']
        if not (mn in ('LDAA','LDAB','STAA','STAB') or mn[:2] in ('LD','ST') and len(mn)==3 and mn[-1] in 'DEXYZS'):
            continue
        reg, width = REGS[mn[-1]]
        load = mn.startswith('LD')
        code = bytes.fromhex(opcode)
        for arg, setup, address, literal in operands(mode):
            image = code+arg
            assert len(image) == spec['size']
            for cls in (CPU, RawFrameCPU):
                cpu = cls(image)
                vals = (0, 1, 127, 128, 255) if width==1 else (0, 1, 255, 256, 32767, 32768, 65535)
                if literal is not None:
                    vals = (literal,)
                elif not load and reg in setup:
                    vals = (setup[reg],)
                for value in vals:
                    for carry in (0, 1):
                        cpu.reset_regs()
                        # A store from its own index register uses the same value for address and data.
                        # Use its supplied index instead of overwriting the address fixture.
                        setattr(cpu, reg, value if not load else 0x55)
                        for k,v in setup.items():
                            setattr(cpu,k,v)
                        if not load:
                            value = getattr(cpu,reg)
                        cpu.set_ccr(0xFEF0 | (carry << 8))
                        cpu.sk = 9
                        before = cpu.ccr()
                        cpu.reads.clear(); cpu.writes.clear()
                        if address is not None:
                            cpu.mem[address-1:address+width+1] = b'\xa5'+(value.to_bytes(width,'big') if load else b'\x33'*width)+b'\x5a'
                        cpu.step(0)
                        flags = ((value >> (8 * width - 1)) << 11) | ((value == 0) << 10)
                        assert cpu.ccr() == (before & ~0x0E00) | flags, (mn,mode,value,'CCR')
                        assert cpu.sk == 9, (mn,mode,value,'stack bank')
                        assert (cpu.pk<<16|cpu.pc)==len(image), (mn,mode,'PC')
                        if load:
                            assert getattr(cpu,reg)==value and not cpu.writes,(mn,mode,value,'load')
                            assert cpu.reads == (set(range(address,address+width)) if address is not None else set()),(mn,mode,'read set')
                        else:
                            assert not cpu.reads, (mn,mode,'store read set')
                            assert getattr(cpu,reg)==value and cpu.writes==set(range(address,address+width)),(mn,mode,value,'store')
                            assert bytes(cpu.mem[address:address+width])==value.to_bytes(width,'big')
                            assert cpu.mem[address-1]==0xa5 and cpu.mem[address+width]==0x5a
                        assert bytes(cpu.mem[:len(image)])==image
                        counts[(mn,mode)] += 1
    for (mn,mode),count in sorted(counts.items()):
        print(mn,mode,count,'PASS')
    print('TOTAL',sum(counts.values()),'executions',len(counts),'forms',len(set(m for m,_ in counts)),'mnemonics')
    print('MODES',dict(Counter({mode:sum(n for (m,k),n in counts.items() if k==mode) for _,mode in counts})))

if __name__=='__main__':
    main()
