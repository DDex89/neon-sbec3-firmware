"""Synthetic DSP data-state checks, CPU16RM 6-79/142/223/226/228/231.
No MAC arithmetic, modulo addressing execution, ROM, or hardware reset claim.
"""
from collections import Counter
from cpu16sim import CPU
from cpu16frames import RawFrameCPU

WORDS = (0, 1, 0x7fff, 0x8000, 0xffff, 0x55aa, 0xaa55, 0x1234)
FLAGS = (0, 0xfff0, 0x5000, 0xaaf0, 0x05a0, 0x1000, 0x4000, 0x0010)
MASK36 = (1 << 36) - 1
CODES = {'CLRM':'27b7','TEDM':'27b1','TEM':'27b2','TMXED':'27b3',
         'TDMSK':'372f','LDHI':'27b0'}

def snapshot(cpu):
    return dict(am=cpu.am, hr=cpu.hr, ir=cpu.ir, xmsk=cpu.xmsk, ymsk=cpu.ymsk,
                e=cpu.e, d=cpu.d, ix=cpu.ix, iy=cpu.iy, iz=cpu.iz,
                xk=cpu.xk, yk=cpu.yk, zk=cpu.zk, ek=cpu.ek, sk=cpu.sk,
                sp=cpu.sp, ccr=cpu.ccr())

def run(cpu, mn, flags, e=0x8123, d=0x4567, am=0xf12345678,
        x=0x22001, y=0x54000, h=0xaaaa, i=0x5555):
    cpu.reset_regs(); cpu.reads.clear(); cpu.writes.clear()
    cpu.set20('X', x); cpu.set20('Y', y)
    cpu.e, cpu.d, cpu.am = e, d, am
    cpu.hr, cpu.ir, cpu.xmsk, cpu.ymsk = 0x1111, 0x2222, 0x33, 0x44
    cpu.set_ccr(flags)
    before = snapshot(cpu); expected = before.copy(); reads = set()
    if mn in ('CLRM','TEDM','TEM'):
        val = 0 if mn=='CLRM' else e*65536+(d if mn=='TEDM' else 0)
        if val >= 2**31: val += 2**36-2**32
        expected.update(am=val, ccr=flags & ~0x5000)
    elif mn=='TMXED':
        signed = am if am<2**35 else am-2**36
        expected.update(ix=(signed//2**32)%65536, e=(am//65536)%65536, d=am%65536)
    elif mn=='TDMSK':
        expected.update(xmsk=d//256, ymsk=d%256)
    elif mn=='LDHI':
        cpu.mem[x:x+2]=h.to_bytes(2,'big'); cpu.mem[y:y+2]=i.to_bytes(2,'big')
        expected.update(hr=h,ir=i); reads={x,x+1,y,y+1}
    cpu.step(0)
    assert snapshot(cpu)==expected, (mn,before,snapshot(cpu),expected)
    assert cpu.reads==reads and not cpu.writes and cpu.pc==2
    assert bytes(cpu.mem[:2])==bytes.fromhex(CODES[mn])
    if mn=='LDHI':
        assert cpu.mem[x:x+2]==h.to_bytes(2,'big') and cpu.mem[y:y+2]==i.to_bytes(2,'big')

def main():
    counts=Counter()
    for cls in (CPU,RawFrameCPU):
        for mn,code in CODES.items():
            cpu=cls(bytes.fromhex(code))
            if mn in ('TEM','TDMSK'):
                # Exhaustive raw 16-bit input, rotating through CCR patterns.
                for value in range(65536):
                    run(cpu,mn,FLAGS[value%len(FLAGS)],e=value,d=value)
                    counts[mn]+=1
            elif mn in ('CLRM','TMXED'):
                for top in range(16):
                    for e in WORDS:
                        for d in WORDS:
                            for flags in FLAGS:
                                run(cpu,mn,flags,am=top*2**32+e*65536+d)
                                counts[mn]+=1
            elif mn=='TEDM':
                for e in WORDS:
                    for d in WORDS:
                        for flags in FLAGS:
                            run(cpu,mn,flags,e=e,d=d)
                            counts[mn]+=1
            else:
                for x,y in ((0x22000,0x54000),(0x22001,0x54001),(0x2fffe,0x54001)):
                    for h in WORDS:
                        for i in WORDS:
                            for flags in FLAGS:
                                run(cpu,mn,flags,x=x,y=y,h=h,i=i)
                                counts[mn]+=1
    for mn,n in counts.items():print(mn,n,'PASS')
    print('TOTAL',sum(counts.values()),'PASS')

if __name__=='__main__': main()
