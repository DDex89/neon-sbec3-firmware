"""Offline startup RAM publication slice, before EquipmentInit."""
from b04_e2_adc_equipment import Bench, init, execute, verify, B, END, ROMS, PINS
from hashlib import sha1, sha256
from pathlib import Path
from collections import Counter
import sys

def run(n,r):
    g=n=='G';start=0xd796 if g else 0xd758;stop=start+128;offset=0x3f if g else 0x3e
    count=Counter();c=Bench(r)
    for k,seed in enumerate((0,85,170,255)):
        for x in range(256):
            init(c,seed);flags=(x*(2*k+1)+seed)&255;c.ram_byte(0xa,flags);c.ram_byte(offset,x);exp=bytearray(c.mem[B:END]);exp[0xa]=(flags+64)&255
            for a,m in [(0xa7c if g else 0xa78,3),(0xc32,16),(0xc30,16),(0xc21,0xb0),(0x407 if g else 0x400,0xa0),(0xa4b if g else 0xa47,4),(0xa4f if g else 0xa4a,4)]:exp[a]|=m
            for a,v in [(0x79d,127),(0x409 if g else 0x402,128),(0xa64 if g else 0xa5f,128),(0x813,19),(0x7c5,255),(0x7dd,255),(0x935 if g else 0x934,255),(0x936 if g else 0x935,255)]:exp[a]=v
            for a in ([0xac2,0xac0,0xadc,0xab0,0xab2,0xab6,0xab8] if g else [0xabe,0xabc,0xad8,0xaac,0xaae,0xab2,0xab4]):exp[a:a+2]=b'\xff\xff'
            a=0xaa2 if g else 0xa9e;exp[a:a+2]=b'\x0f\xff'
            if x>=50:exp[0xc36]|=1
            a=0x280c if g else 0x2067 if n=='F' else 0x1fdb;exp[0x863]=r[a]
            t=execute(c,start,stop);verify(c,r,exp);assert not c.io_reads and not c.io_writes
            count.update(cases=1,steps=c.steps,threshold_true=int(x>=50),wrap=int(flags>=192));print('PASS RAM',n,seed,x,flags,c.steps)
    return count

def main():
    print('Python',sys.version.split()[0]);print('MODE RAM')
    for n,h in PINS.items():
        b=Path(__file__).with_name(n).read_bytes();assert sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==h;print('PIN',n,h)
    images={}
    for p in sys.argv[1:]:
        r=Path(p).read_bytes();h=sha256(r).hexdigest()
        if h in ROMS:
            n=ROMS[h];assert len(r)==262144 and n not in images;images[n]=r;print('SHA256',n,h)
    assert set(images)==set(ROMS.values());total=Counter()
    for n,r in sorted(images.items()):
        c=run(n,r);total.update(c);print('ROM TOTAL',n,dict(c))
    print('TOTAL',dict(total))
if __name__=='__main__':main()
