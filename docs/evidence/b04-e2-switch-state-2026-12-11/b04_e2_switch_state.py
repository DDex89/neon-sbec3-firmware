"""Offline B04 E2 state-publication/collection slice; no peripheral I/O."""
from pathlib import Path
from hashlib import sha1,sha256
from collections import Counter
import sys,json
from cpu16 import decode
from cpu16sim import CPU
B=0xf8000;END=B+4096
PINS={'cpu16sim.py':'6d3b53e241085d4f686af59a06cb5a3c05315d37','cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085','cpu16_isa.json':'7cc7427ae08bd042e4ec007aab8f3458257d5742'}
ROMS={'05269833AI':'37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd','05269834AJ':'936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3','05293190AC':'f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea','05032017AA':'0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4'}
class Bench(CPU):
    def rb(self,a):
        a&=0xfffff;assert a<self.rom_size or B<=a<END,('read outside offline fixture',hex(a));return super().rb(a)
    def wb(self,a,v):
        a&=0xfffff;assert B<=a<END,('write outside RAM',hex(a));return super().wb(a,v)

def run(n,r):
    g=n=='05032017AA';start=0xd710 if g else 0xd6d2;stop=start+58;collector=start+46
    sub=0x38224 if g else 0x3821c;inner=0xc4ce if g else 0xc4e8
    off=2*int(g);table=0x7305 if g else 0x735b
    # Stock selector and exact call sites; no altered ROM or peripheral state.
    assert r[0x32d]&0x28==(0 if g else 0x20)
    assert decode(r,collector).target()==sub
    assert decode(r,stop).mn=='CLRW'
    # Independent selected-table output masks, verified against all 16 records.
    expected_rows=([(0x945,m,m) if m!=2 else (0,0,2) for m in (128,64,32,16,8,4,2,1)]+[(0x946,m,m) if m not in (64,32) else (0,0,m) for m in (128,64,32,16,8,4,2,1)]) if g else [(0,0,128),(0x943,64,64),(0,0,32),(0x943,16,16),(0x943,8,8),(0x943,4,4),(0x942,2,2),(0x943,1,1),(0x944,128,128),(0,0,64),(0x944,32,32),(0x944,16,16),(0x944,8,8),(0x944,4,4),(0x944,2,2),(0,0,1)]
    rows=[(int.from_bytes(r[i:i+2],'big'),r[i+2],r[i+3]) for i in range(table,table+64,4)];assert rows==expected_rows
    print('SLICE',n,hex(start),hex(stop),'table',hex(table),sha256(r[table:table+64]).hexdigest(),flush=True)
    c=Bench(r);total=Counter()
    for k,marker in enumerate((0,0xffff,0x4ab4,0x4ab6)):
        batch=Counter();d=sha256()
        for flags in range(256):
            seed=(0,85,170,255)[(flags+k)%4];initial=(flags*(2*k+1)+67*k)&255
            c.reset_regs();c.mem[B:END]=bytes([seed])*4096;c.reads.clear();c.writes.clear()
            c.ram_word(6,marker);c.ram_byte(0xa,flags);c.ram_byte(0xc39,initial)
            exp=bytearray(c.mem[B:END]);fallback=marker not in (0x4ab4,0x4ab6) and flags&0xc0==0x80
            if fallback:exp[0xc39]|=0x84
            value=255 if marker==0x4ab4 or fallback else 231
            exp[0x943+off]=value;exp[0x944+off]=255;exp[0x942+off]=255
            first=(value&0xfd) if g else (value&0x5d)|2
            second=0x9f if g else 0xbe
            exp[0x93a+off:0x93c+off]=bytes([first,second]);exp[0x93e+off:0x940+off]=bytes([first,second])
            c.jump(start);calls=Counter()
            while (p:=(c.pk<<16)|c.pc)!=stop:
                assert c.steps<256,('step limit',hex(p));calls[p]+=1;c.step(p)
            assert calls[sub]==1 and calls[inner]==2,('calls',n,k,flags)
            assert c.mem[B:END-32]==exp[:-32],(n,k,flags,[(hex(i),a,b) for i,(a,b) in enumerate(zip(c.mem[B:END-32],exp[:-32])) if a!=b][:16])
            assert c.sp==0x8ffe and c.ccr()&0xe0==0xe0 and c.mem[:len(r)]==r
            batch.update(cases=1,steps=c.steps,collector_calls=1,inner_calls=2,flag_updates=int(fallback),ff=int(value==255),e7=int(value==231))
            d.update(bytes([flags,seed,initial,exp[0xc39],value,first,second])+c.steps.to_bytes(2,'big'))
            print('PASS',n,f'{marker:04x}',f'{flags:02x}',f'{seed:02x}',f'{value:02x}',f'{first:02x}{second:02x}',c.steps)
        total.update(batch);print('BATCH',n,f'{marker:04x}',json.dumps(dict(batch),sort_keys=True),d.hexdigest(),flush=True)
    return total

def main():
    print('Python',sys.version.split()[0],flush=True)
    for n,h in PINS.items():
        b=Path(__file__).with_name(n).read_bytes();assert sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==h;print('PIN',n,h,flush=True)
    romdir=Path(sys.argv[1]);total=Counter()
    for n,h in ROMS.items():
        r=(romdir/(n+'.bin')).read_bytes();assert len(r)==262144 and sha256(r).hexdigest()==h;print('SHA256',n,h,flush=True)
        x=run(n,r);total.update(x);print('ROM TOTAL',n,json.dumps(dict(x),sort_keys=True),flush=True)
    print('TOTAL',json.dumps(dict(total),sort_keys=True),flush=True)
if __name__=='__main__':main()
