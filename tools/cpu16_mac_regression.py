"""CPU16RM 6-154/155, 6-179/180, 11.3, 11.7.3.
Synthetic DSP buffers, no firmware or peripheral I/O. RMAC is atomic in this model.
"""
from collections import Counter
from cpu16sim import CPU, Halt
from cpu16frames import RawFrameCPU

MOD = 2**36
WORDS = (0, 1, 0x4000, 0x7fff, 0x8000, 0xc000, 0xffff)
MASKS = (0, 1, 3, 7, 15, 31, 63, 127, 255)
FLAGS = (0, 0x200, 0x5000, 0xafe0)
BASE_X, BASE_Y = 0x22000, 0x54000

def signed(v, width):
    return v - 2**width if v >= 2**(width-1) else v

def word_at(addr):
    return (addr * 31337 + 12345) % 65536

def init(cpu):
    for base in (BASE_X, BASE_Y):
        for off in range(512):
            cpu.mem[base+off] = (off * 73 + (base >> 16)) % 256

def read_expected(cpu, addr):
    return int.from_bytes(cpu.mem[addr:addr+2], 'big')

def advance(index, delta, mask):
    if not mask:
        return (index+delta) % 65536
    span = mask+1
    return index//span*span+(index%span+delta)%span

def check(cpu, repeated, operand, masks, h, i, am, flags, e, counts):
    cpu.reset_regs(); cpu.reads.clear(); cpu.writes.clear()
    cpu.set20('X',BASE_X+128); cpu.set20('Y',BASE_Y+128)
    cpu.iz=0x3456; cpu.hr=h; cpu.ir=i; cpu.am=am%MOD; cpu.sl=0
    cpu.xmsk,cpu.ymsk=masks; cpu.e=e; cpu.d=0x789a; cpu.set_ccr(flags)
    xx,yy=0x2080,0x4080
    dx,dy=signed(operand//16,4),signed(operand%16,4)
    repetitions=(e+1 if e<32768 else 32769 if e==32768 else 1) if repeated else 1
    # For long repetitions use stationary buffers so all reads stay in fixture.
    mv=bool(flags&0x4000); sl=0; expected_reads=set()
    for _ in range(repetitions):
        product=signed(h,16)*signed(i,16)*2
        value=am+product
        wrap=(value+MOD//2)%MOD-MOD//2
        overflow=value!=wrap
        if overflow and not mv:sl=int(wrap<0)
        mv=mv or overflow
        ev=overflow or not -2**31<=wrap<2**31
        am=wrap
        xx=advance(xx,dx,masks[0]); yy=advance(yy,dy,masks[1])
        xa,ya=0x20000+xx,0x50000+yy
        expected_reads.update((xa,xa+1,ya,ya+1))
        old_hr=h; h=read_expected(cpu,xa); i=read_expected(cpu,ya)
    cpu.mem[1]=operand
    cpu.step(0)
    assert (cpu.am,cpu.hr,cpu.ir,cpu.ix,cpu.iy,cpu.xk,cpu.yk,cpu.sl)==(am%MOD,h,i,xx,yy,2,5,sl)
    expected_flags=(flags&~0x5000)|(int(mv)<<14)|(int(ev)<<12)
    if not repeated:
        expected_flags=(expected_flags&~0x200)|(int(product==0x80000000)<<9)
        assert (cpu.e<<16|cpu.d,cpu.iz)==(product%2**32,old_hr)
    else:
        # E is indeterminate, D temporary; no architectural claims for them.
        assert cpu.iz==0x3456
    assert cpu.ccr()==expected_flags and cpu.pc==2 and cpu.reads==expected_reads and not cpu.writes
    counts['RMAC' if repeated else 'MAC']+=1
    counts['iterations']+=repetitions

def main():
    counts=Counter()
    for cls in (CPU,RawFrameCPU):
        cpu=cls(b'\x7b\x00'); init(cpu)
        for h in WORDS:
            for i in WORDS:
                for am in (-2**35,-2**31,0,2**31-1,2**35-1):
                    for flags in FLAGS:
                        check(cpu,False,0x2e,(31,31),h,i,am,flags,0,counts)
        for operand in range(256):
            for mask in MASKS:
                check(cpu,False,operand,(mask,mask),0x7fff,0x8000,0,0,0,counts)
        cpu=cls(b'\xfb\x00');init(cpu)
        for e in (0,1,2,7,15,0xffff,0x8001):
            for mask in MASKS:
                for operand in (0,0x22,0xee,0x17,0x8f):
                    for flags in FLAGS:
                        check(cpu,True,operand,(mask,mask),0x8000,0x8000,0,flags,e,counts)
        # Conflicting manual count: use decrement/test policy. Stationary buffer.
        for e in (0x7fff,0x8000):
            check(cpu,True,0,(31,31),0,0,0,0,e,counts)
        for opcode in (0x7b,0xfb):
            invalid=cls(bytes((opcode,0)))
            for mask in (2,5,0x80):
                invalid.reset_regs();invalid.xmsk=mask
                try:invalid.step(0)
                except Halt:counts['undefined mask stops']+=1
                else:raise AssertionError('undefined mask must stop')
    print(dict(counts));print('PASS')
if __name__=='__main__': main()
