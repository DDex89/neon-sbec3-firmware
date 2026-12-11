"""Offline E2 post-read consumer only. No EEPROM transaction or physical I/O."""
from pathlib import Path
from hashlib import sha1,sha256
from collections import Counter
import sys
from cpu16 import decode
from cpu16sim import CPU
B=0xf8000; END=B+4096
PINS={'cpu16sim.py':'6d3b53e241085d4f686af59a06cb5a3c05315d37','cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085','cpu16_isa.json':'7cc7427ae08bd042e4ec007aab8f3458257d5742'}
ROMS={'37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd':'AI','936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3':'AJ','f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea':'F','0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4':'G'}
class Bench(CPU):
    def rb(self,a):
        a&=0xfffff;assert a<self.rom_size or B<=a<END,('read',hex(a));return super().rb(a)
    def wb(self,a,v):
        a&=0xfffff;assert B<=a<END,('write',hex(a));return super().wb(a,v)
def run(n,r):
    start=0xd85a if n=='G' else 0xd81c; stop=start+32
    assert decode(r,start-4).mn=='JSR' and decode(r,stop).mn=='LDAB'
    c=Bench(r); total=Counter()
    # Four synthetic return classes: ordinary, exact comparator match, and two single-byte mismatches.
    # The original FLASH and its options are never altered. No EEPROM content supplied or inferred.
    for seed in (0,0x55,0xaa,0xff):
        for f in range(256):
            for a,b in ((0,0),(0x4a,0xb5),(0x4a,0xb4),(0x4b,0xb5)):
                c.reset_regs(); c.mem[B:END]=bytes([seed])*4096;c.reads.clear();c.writes.clear();c.d=a*256+b;c.ram_byte(0x50,f)
                expected=bytearray(c.mem[B:END]);match=(a==0x4a and b==0xb5);inc=bool(f&4) and f%4!=2
                if match:expected[0xc23]|=0x40
                if inc:expected[0x50]=(f+1)&255
                expected[0x642]|=0x40
                c.jump(start);trace=[]
                while (pc:=(c.pk<<16)|c.pc)!=stop:
                    assert start<=pc<stop and c.steps<32,(n,seed,f,a,b,hex(pc));trace.append(pc);c.step(pc)
                assert c.mem[B:END]==expected,(n,seed,f,a,b,[(hex(i),x,y) for i,(x,y) in enumerate(zip(c.mem[B:END],expected)) if x!=y][:10])
                assert c.mem[:len(r)]==r and c.sp==0x8ffe and c.ccr()&0xe0==0xe0 and c.zk==15 and c.iz==0x8000
                assert c.writes=={B+0x642}|({B+0xc23} if match else set())|({B+0x50} if inc else set()),c.writes
                total.update(cases=1,steps=c.steps,match=int(match),increment=int(inc),wrap=int(inc and f==255))
                print('PASS',n,seed,f,a,b,int(match),int(inc),c.steps)
    print('ROM TOTAL',n,dict(total));return total
def main():
    print('Python',sys.version.split()[0]);print('MODE E2 POSTREAD CONSUMER; SYNTHETIC RETURN; NO EEPROM TRANSACTION')
    for n,h in PINS.items():
        b=Path(__file__).with_name(n).read_bytes();assert sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==h;print('PIN',n,h)
    images={}
    for p in sorted(Path(sys.argv[1]).iterdir()):
        if not p.is_file() or p.stat().st_size!=262144:continue
        r=p.read_bytes();h=sha256(r).hexdigest()
        if h in ROMS:
            n=ROMS[h];assert n not in images;images[n]=r;print('SHA256',n,h)
    assert set(images)==set(ROMS.values());total=Counter()
    for n,r in sorted(images.items()):total.update(run(n,r))
    print('TOTAL',dict(total));print('EXIT=0')
if __name__=='__main__':main()
