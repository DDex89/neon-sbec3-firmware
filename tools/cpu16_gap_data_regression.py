"""Ordinary synthetic CPU16 data operations, Motorola CPU16RM sections 6-95/96,
6-141, 6-156/157, 6-203. No ROM or peripheral inputs.
"""
from collections import Counter
from cpu16sim import CPU, Halt
from cpu16frames import RawFrameCPU


def main():
    counts = Counter()
    for cls in (CPU, RawFrameCPU):
        cpu = cls(bytes.fromhex('3721'))
        bcd = lambda n: (n // 10 << 4) | (n % 10)
        for a in range(100):
            for b in range(100):
                for c in (0, 1):
                    x, y = bcd(a), bcd(b)
                    cpu.reset_regs()
                    cpu.a = (x + y + c) & 255
                    cpu.b = 0x5a
                    cpu.h = int((x & 15) + (y & 15) + c >= 16)
                    cpu.c = int(x + y + c >= 256)
                    cpu.v = c
                    preserved = cpu.ccr() & 0xf0ff
                    cpu.step(0)
                    r = bcd((a+b+c) % 100)
                    assert (cpu.a,cpu.c,cpu.n,cpu.z)==(r,int(a+b+c>=100),r>>7,int(r==0))
                    assert cpu.ccr() & 0xf0ff == preserved and cpu.b==0x5a
                    assert cpu.pc==2 and not cpu.reads and not cpu.writes
                    counts['DAA']+=1
        # Representative unspecified BCD states stop, not a hardware exception claim.
        for a,h,c in ((0x4f,0,1),(0x49,1,0),(0x89,1,1)):
            cpu.reset_regs();cpu.a=a;cpu.h=h;cpu.c=c
            try: cpu.step(0)
            except Halt: counts['DAA policy stop']+=1
            else: raise AssertionError('undocumented DAA state executed')
        for op in ('2771','2773'):
            for bank in (2,5,9):
                for off in (0x2000,0x2001,0x7ffe,0x8003):
                    code=bytes.fromhex(op)+off.to_bytes(2,'big')
                    cpu=cls(code);addr=bank*65536+off
                    for value in (0,1,0x7fffffff,0x80000000,0xffffffff,0x12345678):
                        data=value.to_bytes(4,'big')
                        for flags in (0,0x100,0x2400,0xdef0,0xfff0):
                            cpu.reset_regs();cpu.reads.clear();cpu.writes.clear();cpu.ek=bank;cpu.set_ccr(flags)
                            cpu.mem[addr-1:addr+5]=b'\xa5'+(data if op=='2771' else bytes(4))+b'\x5a'
                            if op=='2773':cpu.e,cpu.d=value>>16,value&65535
                            before=cpu.ccr();cpu.step(0)
                            assert (cpu.e<<16|cpu.d)==value and cpu.ccr()==before and cpu.pc==4
                            assert bytes(cpu.mem[addr-1:addr+5])==b'\xa5'+data+b'\x5a'
                            addresses=set(range(addr,addr+4))
                            assert (cpu.reads,cpu.writes)==((addresses,set()) if op=='2771' else (set(),addresses))
                            counts['LDED' if op=='2771' else 'STED']+=1
        for op in ('30','31','32','33','37fe','37ff'):
            width=2 if op in ('31','33','37ff') else 1
            for bank in (2,5,9):
                for offset in (-128,-1,0,1,127):
                    for xo in (0x2001,0x8000):
                        code=bytes.fromhex(op)+(bytes([offset&255])+b'\x40\x00' if len(op)==2 else b'\x40\x00\x50\x01')
                        cpu=cls(code);x=bank*65536+xo;ext=bank*65536+0x4000
                        src,dst=(x,ext) if op in ('30','31') else (ext,x) if op in ('32','33') else (ext,bank*65536+0x5001)
                        for value in (0,1,(1<<(8*width-1))-1,1<<(8*width-1),(1<<(8*width))-1):
                            data=value.to_bytes(width,'big')
                            for carry in (0,1):
                                cpu.reset_regs();cpu.reads.clear();cpu.writes.clear();cpu.ek=bank;cpu.set20('X',x);cpu.c=carry;cpu.h=1;cpu.v=1
                                cpu.mem[src:src+width]=data;cpu.mem[dst-1:dst+width+1]=b'\xa5'+bytes(width)+b'\x5a'
                                before=cpu.ccr() & 0xf1ff;cpu.step(0)
                                assert bytes(cpu.mem[src:src+width])==data
                                assert bytes(cpu.mem[dst-1:dst+width+1])==b'\xa5'+data+b'\x5a'
                                assert cpu.reg20('X')==(x+offset if len(op)==2 else x)
                                assert (cpu.n,cpu.z,cpu.v)==(value>>(8*width-1),int(value==0),0)
                                assert cpu.ccr() & 0xf1ff==before and cpu.pc==len(code)
                                assert cpu.reads==set(range(src,src+width)) and cpu.writes==set(range(dst,dst+width))
                                counts[op]+=1
    print(dict(sorted(counts.items())))
    print('PASS',sum(v for k,v in counts.items() if k!='DAA policy stop'),'defined-state executions;',counts['DAA policy stop'],'model stop controls')

if __name__=='__main__':main()
