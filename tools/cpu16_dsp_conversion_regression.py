"""Synthetic DSP conversion checks: CPU16RM 6-229/230, 11.5-11.7.2.
No ROM or physical effects. Undefined E with saturation disabled is not asserted.
"""
from collections import Counter
from fractions import Fraction
from cpu16sim import CPU
from cpu16frames import RawFrameCPU

LIMIT = 2**35
HIGH = (-524288, -524287, -32769, -32768, -32767, -2, -1, 0, 1, 2,
        32766, 32767, 32768, 524286, 524287)
LOW = (0, 1, 32767, 32768, 32769, 65535)
FLAGS = (0, 0x10, 0x1000, 0x1010, 0x5000, 0x5010, 0x4000, 0x4010,
         0x2f00, 0xfff0, 0x00e0)


def check(cpu, mn, raw, flags, sl, counts):
    cpu.reset_regs(); cpu.reads.clear(); cpu.writes.clear()
    cpu.am = raw % (2*LIMIT); cpu.sl = sl
    cpu.d, cpu.e, cpu.hr, cpu.ir = 0x1234, 0x5678, 0x9abc, 0xdef0
    cpu.set_ccr(flags)
    expected_flags = flags
    rounded = round(Fraction(raw, 65536)) if mn == 'TMER' else raw // 65536
    want_sl = sl
    if mn == 'TMER':
        if rounded >= 524288:
            if not flags & 0x4000: want_sl = 1
            expected_flags |= 0x5000
        if rounded < -32768 or rounded > 32767: expected_flags |= 0x1000
    saturated = bool(expected_flags & 0x10 and expected_flags & 0x5000)
    defined = saturated or not expected_flags & 0x5000
    if saturated:
        if expected_flags & 0x4000: want = 32767 if want_sl else 32768
        else: want = 32768 if rounded < 0 else 32767
    else: want = rounded % 65536
    cpu.step(0)
    assert cpu.am == raw % (2*LIMIT) and cpu.sl == want_sl
    assert (cpu.d,cpu.hr,cpu.ir,cpu.pc)==(0x1234,0x9abc,0xdef0,2)
    assert not cpu.reads and not cpu.writes
    assert cpu.ccr() & ~0x0c00 == expected_flags & ~0x0c00
    if defined:
        assert (cpu.e,cpu.n,cpu.z)==(want,want>>15,int(want==0)),(mn,raw,flags,sl)
        counts[mn,'defined']+=1
        if mn=='TMET' and saturated and cpu.n != ((raw>>31)&1):
            counts[mn,'NZ glossary policy subset']+=1
    else:
        # Result is unspecified; only preserved state and non-NZ flags checked.
        counts[mn,'undefined E excluded']+=1


def main():
    counts=Counter()
    for cls in (CPU,RawFrameCPU):
        for mn,opcode in [('TMER','27b4'),('TMET','27b5')]:
            cpu=cls(bytes.fromhex(opcode))
            for high in HIGH:
                for low in LOW:
                    for flags in FLAGS:
                        for sl in (0,1): check(cpu,mn,high*65536+low,flags,sl,counts)
            for high in (-2,-1,0,1,32767):
                for low in range(65536): check(cpu,mn,high*65536+low,0x10,0,counts)
    for k,v in sorted(counts.items()): print(*k,v)
    print('TOTAL',sum(v for k,v in counts.items() if k[1]!='NZ glossary policy subset'))
    print('PASS')

if __name__=='__main__':main()
