"""Synthetic AM arithmetic and flag branches, CPU16RM 6-7/8, 6-38/45,
6-121/129 and 11.5. Explicit model policy for conflicting glossary rules.
"""
from collections import Counter
from cpu16sim import CPU
from cpu16frames import RawFrameCPU

WORDS = (0,1,0x7fff,0x8000,0xffff,0x5555,0xaaaa)
AM_VALUES = sorted({v for edge in (-2**35,-2**34,-2**32,-2**31,-2**30,0,2**30,2**31,2**32,2**34,2**35) for v in (edge-1,edge,edge+1) if -2**35<=v<2**35})
FLAGS = (0,0x1000,0x4000,0x5000,0x2f00,0xfff0,0x00e0,0x8400)
MOD = 2**36


def main():
    counts = Counter(); conflicts = Counter()
    for cls in (CPU,RawFrameCPU):
        for mn,opcode in [('ACE','3722'),('ACED','3723'),('ASLM','27b6'),('ASRM','27ba')]:
            code = bytes.fromhex(opcode); cpu = cls(code)
            operands = [(e,d) for e in WORDS for d in WORDS] if mn in ('ACE','ACED') else [(0x5555,0xaaaa)]
            for am in AM_VALUES:
                for e,d in operands:
                    for flags in FLAGS:
                        cpu.reset_regs();cpu.reads.clear();cpu.writes.clear()
                        cpu.am=am%MOD;cpu.e=e;cpu.d=d;cpu.sl=1
                        cpu.set_ccr(flags)
                        if mn=='ACE': result=am+(e if e<32768 else e-65536)*65536
                        elif mn=='ACED': result=am+((e if e<32768 else e-65536)*65536+d)
                        elif mn=='ASLM': result=am+am
                        else: result=am//2
                        wrapped=result%MOD
                        signed=wrapped if wrapped<MOD//2 else wrapped-MOD
                        overflow=result!=signed
                        mv=bool(flags&0x4000) or overflow
                        ev=overflow or not -2**31<=signed<2**31
                        sl=int(signed<0) if overflow and not flags&0x4000 else 1
                        expected_flags=(flags&~0x5000)|(int(mv)<<14)|(int(ev)<<12)
                        if mn in ('ASLM','ASRM'):
                            carry=int(am<0) if mn=='ASLM' else am%2
                            expected_flags=(expected_flags&~0x0900)|(int(signed<0)<<11)|(carry<<8)
                            glossary_ev=(wrapped//2**31)%16 not in (0,15)
                            if glossary_ev!=ev: conflicts[mn]+=1
                        elif mn=='ACED' and bool(overflow)!=mv:
                            conflicts[mn]+=1
                        cpu.step(0)
                        assert (cpu.am,cpu.e,cpu.d,cpu.sl,cpu.ccr(),cpu.pc)==(wrapped,e,d,sl,expected_flags,2),(mn,am,e,d,flags)
                        assert not cpu.reads and not cpu.writes and bytes(cpu.mem[:2])==code
                        counts[mn]+=1
        for mn,opcode,mask in [('LBMV','3790',0x4000),('LBEV','3791',0x1000)]:
            for offset in (-128,-6,0,2,126):
                code=bytes.fromhex(opcode)+(offset%65536).to_bytes(2,'big'); cpu=cls(code)
                for flags in FLAGS:
                    cpu.reset_regs(); cpu.reads.clear(); cpu.writes.clear();cpu.set_ccr(flags)
                    # Only inspect the next PC; do not execute the branch target.
                    cpu.step(0)
                    expected=(6+offset)%2**20 if flags&mask else 4
                    assert (cpu.pk*65536+cpu.pc)==expected
                    assert cpu.ccr()&0xfff0==flags and not cpu.reads and not cpu.writes
                    counts[mn]+=1
    print('executions',dict(counts),'total',sum(counts.values()))
    print('manual conflict policy cases',dict(conflicts),'total',sum(conflicts.values()))
    print('PASS')

if __name__=='__main__':main()
