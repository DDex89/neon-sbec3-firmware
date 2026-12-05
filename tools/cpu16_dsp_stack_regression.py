"""Synthetic DSP state save/restore, section 11.7.5 model policy.
Stack layout is provisional because the manual diagrams disagree.
No exception frame, interruption or hardware timing claim.
"""
from collections import Counter
from cpu16sim import CPU
from cpu16frames import RawFrameCPU

WORDS = (0, 1, 0x7fff, 0x8000, 0xffff, 0x55aa, 0xaa55, 0x1234)
FLAGS = (0, 0xfff0, 0x5000, 0xaaa0)


def main():
    counts = Counter()
    for cls in (CPU, RawFrameCPU):
        cpu = cls(bytes.fromhex('27b827b9'))
        for top in range(16):
            for h in WORDS:
                for i in WORDS:
                    for sl in (0, 1):
                        for flags in FLAGS:
                            cpu.reset_regs();cpu.reads.clear();cpu.writes.clear()
                            start=0x58000
                            cpu.set20('S',start);cpu.set_ccr(flags)
                            cpu.hr=h;cpu.ir=i;cpu.am=top*2**32+h*65536+i
                            cpu.sl=sl;cpu.xmsk=h&255;cpu.ymsk=i&255
                            expected=(cpu.hr,cpu.ir,cpu.am,cpu.sl,cpu.xmsk,cpu.ymsk)
                            cpu.e=0x1234;cpu.d=0x5678
                            cpu.step(0)
                            assert cpu.sk*65536+cpu.sp==start-12 and cpu.ccr()==flags
                            assert (cpu.hr,cpu.ir,cpu.am,cpu.sl,cpu.xmsk,cpu.ymsk)==expected
                            assert (cpu.e,cpu.d)==(0x1234,0x5678)
                            assert len(cpu.writes)==12 and not cpu.reads and cpu.pc==2
                            counts['PSHMAC']+=1
                            cpu.hr=cpu.ir=cpu.am=cpu.sl=cpu.xmsk=cpu.ymsk=0
                            cpu.reads.clear();cpu.writes.clear()
                            cpu.step(2)
                            assert (cpu.hr,cpu.ir,cpu.am,cpu.sl,cpu.xmsk,cpu.ymsk)==expected
                            assert (cpu.sk*65536+cpu.sp,cpu.ccr(),cpu.pc)==(start,flags,4)
                            assert (cpu.e,cpu.d)==(0x1234,0x5678)
                            assert len(cpu.reads)==12 and not cpu.writes
                            counts['PULMAC']+=1
    print(dict(counts),'PASS (section-11 model policy)')
if __name__=='__main__': main()
