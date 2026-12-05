#!/usr/bin/env python3
"""Synthetic CPU16 division checks against CPU16RM, pp. 6-101/102/109/111.
No firmware or peripheral state. Halt on division by zero is a conservative
model stop, not proof of a hardware exception frame. Unspecified results are
not asserted. Signed quotient overflow is checked for V, not hardware trap.
"""
from collections import Counter
from cpu16sim import CPU, Halt
from cpu16frames import RawFrameCPU

CODES = {'IDIV':'372a', 'FDIV':'372b', 'EDIV':'3728', 'EDIVS':'3729'}
WORDS = (0,1,2,3,7,0x7fff,0x8000,0x8001,0xfffe,0xffff)
SIGNED_NUMS = (-2147483648,-65537,-65536,-32769,-32768,-32767,-3,-1,0,1,3,32767,32768,65535,65536,2147483647)
UNSIGNED_NUMS = (0,1,2,3,7,0x7fff,0x8000,0xffff,0x10000,0x10001,0x1ffff,0x7fffffff,0x80000000,0xfffffffe,0xffffffff)


def check(mn, cpu, num, divisor, flags):
    cpu.reset_regs()
    cpu.e = 0xa55a if mn in ('IDIV','FDIV') else (num >> 16) & 65535
    cpu.d = num & 65535
    cpu.ix = divisor & 65535
    cpu.n, cpu.z, cpu.v, cpu.c = flags
    cpu.h = 1
    cpu.reads.clear(); cpu.writes.clear()
    before = (cpu.e,cpu.d)
    stopped = False
    try:
        cpu.step(0)
    except Halt:
        stopped = True
    actual = {'N':cpu.n,'Z':cpu.z,'V':cpu.v,'C':cpu.c,'IX':cpu.ix,'D':cpu.d,'E':cpu.e,'H':cpu.h,'stop':stopped}
    want = {'E':before[0],'H':1}
    if mn in ('IDIV','FDIV'):
        want.update(N=flags[0],stop=False)
        exceptional = divisor==0 or (mn=='FDIV' and num>=divisor)
        if exceptional:
            kind = 'zero' if divisor==0 else 'overflow'
            want.update(IX=65535,Z=0,V=int(mn=='FDIV'),C=int(divisor==0))
        else:
            kind = 'normal'
            q,r=divmod(num if mn=='IDIV' else num*65536,divisor)
            want.update(IX=q,D=r,Z=int(q==0),V=0,C=0)
    elif divisor==0:
        kind='zero'
        want.update(D=before[1],stop=True)
    else:
        q=abs(num)//abs(divisor)
        if (num<0)!=(divisor<0):q=-q
        r=num-q*divisor
        valid=(-32768<=q<=32767) if mn=='EDIVS' else (0<=q<=65535)
        if not valid:
            kind='overflow'
            want['V']=1
        else:
            kind='normal'
            want.update(IX=q&65535,D=r&65535,N=(q&65535)>>15,Z=int(q==0),V=0,C=int(2*abs(r)>=abs(divisor)),stop=False)
    assert not cpu.reads and not cpu.writes
    assert bytes(cpu.mem[:2])==bytes.fromhex(CODES[mn])
    return kind, {key:(actual[key],expected) for key,expected in want.items() if actual[key]!=expected}


def main():
    count=Counter(); fail=Counter(); fields=Counter(); examples={}
    for mn,code in CODES.items():
        nums=WORDS if mn in ('IDIV','FDIV') else SIGNED_NUMS if mn=='EDIVS' else UNSIGNED_NUMS
        divisors=tuple(x if x<32768 else x-65536 for x in WORDS) if mn=='EDIVS' else WORDS
        for cls in (CPU,RawFrameCPU):
            cpu=cls(bytes.fromhex(code))
            for num in nums:
                for divisor in divisors:
                    for i in range(16):
                        flags=tuple((i>>j)&1 for j in (3,2,1,0))
                        kind,wrong=check(mn,cpu,num,divisor,flags)
                        count[mn,kind]+=1
                        if wrong:
                            fail[mn,kind]+=1
                            for k,v in wrong.items():fields[mn,kind,k]+=1
                            examples.setdefault((mn,kind),(cls.__name__,num,divisor,flags,wrong))
    for key,n in sorted(count.items()):
        print(*key,'runs',n,'pass',n-fail[key],'fail',fail[key],flush=True)
    for key,n in sorted(fields.items()):print('field',*key,n)
    for key,e in sorted(examples.items()): print('example',*key,e)
    print('TOTAL',sum(count.values()),'PASS',sum(count.values())-sum(fail.values()),'FAIL',sum(fail.values()))
    return int(bool(fail))

if __name__=='__main__': raise SystemExit(main())
