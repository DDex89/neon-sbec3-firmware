"""Offline CPU16 temperature -> auxiliary temperature join; stop before E3."""
from pathlib import Path
from hashlib import sha1, sha256
from collections import Counter
import json, sys
from cpu16 import decode
from cpu16sim import CPU
PINS={'cpu16sim.py':'6d3b53e241085d4f686af59a06cb5a3c05315d37','cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085','cpu16_isa.json':'7cc7427ae08bd042e4ec007aab8f3458257d5742'}
ROMS={'37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd':'AI','936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3':'AJ','f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea':'F','0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4':'G'}
B=0xf8000; END=B+4096; IO=0xf9012
class Bench(CPU):
    def rb(self,a):
        a &= 0xfffff
        assert a<self.rom_size or B<=a<END or a==IO,('read guard',hex(a))
        return super().rb(a)
    def wb(self,a,v):
        a &= 0xfffff
        assert B<=a<END,('write guard',hex(a))
        return super().wb(a,v)
def interp(t,x):
    if x<=t[0][0]:return t[0][1]
    if x>=t[-1][0]:return t[-1][1]
    for (a,b),(c,d) in zip(t,t[1:]):
        if a<=x<=c:return b+(1 if d>=b else -1)*((x-a)*abs(d-b)//(c-a))
    raise AssertionError(x)
def run(n,r):
    g=int(n=='G');d=0x3e*g
    start,join,call,skip=[x+d for x in (0xd83c,0xd8d6,0xd96e,0xd972)]
    ts=[x+d for x in (0xd85e,0xd878,0xd888,0xd8b2)]
    aux=[x+d for x in (0xd8ee,0xd928,0xd93c)]
    assert all(decode(r,p).target()==0xc08e for p in ts+aux)
    hot,cold,init2,init,acp,btp=[decode(r,p+d).vals[0][1] for p in (0xd850,0xd85a,0xd874,0xd884,0xd8ea,0xd91a)]
    assert (hot,cold,init2,init)=={'AI':(0x7057,0x7047,0x1534,0x57d),'AJ':(0x7057,0x7047,0x1534,0x57d),'F':(0x7057,0x7047,0x15c0,0x609),'G':(0x705b,0x704b,0x1a5f,0x583)}[n]
    assert [r[decode(r,p+d).vals[0][1]] for p in (0xd83c,0xd844,0xd84a,0xd890,0xd898,0xd89e,0xd8c2,0xd8cc,0xd8d6,0xd8de,0xd8e4,0xd90e,0xd914)]==[174,253,26,174,253,26,255,255,224,251,3,250,5]
    assert not(r[0x330]&5 or r[0x333]&0x40 or r[0x33d]&8)
    def table(p):
        assert r[p+1]==0x80
        t=list(zip(r[p+2:p+2+2*r[p]:2],r[p+3:p+2+2*r[p]:2]));assert all(a<c for (a,b),(c,d) in zip(t,t[1:])) or (p==init and not g and t==[(255,255)]*8);return t
    T={p:table(p) for p in (hot,cold,init2,init,acp,btp)}
    assert T[hot]==[(66,255),(87,241),(197,181),(255,141)]
    assert T[cold]==[(0,211),(83,171),(215,120),(230,110),(241,100),(246,94),(255,73)]
    assert T[acp]==[(9,0),(240,255)] and T[btp]==[(0,213),(47,173),(75,158),(100,148),(130,138),(160,128),(189,118),(222,103),(241,88),(255,71)]
    assert decode(r,0xc1a0).vals[0][1]==0xc5d and decode(r,call).mn=='JSR'
    print('TABLES',n,json.dumps(T,separators=(',',':')))
    counts=Counter();out=sha256()
    # Selected joint boundary vectors, not exhaustive. Four range selections,
    # two retained markers, four RAM patterns. No EEPROM transaction.
    vectors=[(25,253,2,4),(26,252,3,5),(66,66,9,47),(67,65,10,48),(252,26,240,250),(253,25,251,251),(0,255,0,255),(255,0,255,0)]
    def temp(x,m):return interp(T[cold if m else hot],x) if 26<=x<253 else 174
    def chk(c,ex,mode,stage):
        assert c.mem[B:END-32]==ex[:-32],(n,stage,[(hex(i),a,b) for i,(a,b) in enumerate(zip(c.mem[B:END-32],ex[:-32])) if a!=b][:10])
        assert c.mem[:len(r)]==r and c.sp==0x8ffe and c.ccr()&0xe0==0xe0 and c.reg20('Z')==B and c.mem[IO]==mode
    for seed in (0,0x55,0xaa,0xff):
      for marker in (0x4ab5,0x4ab6):
       for mode in (0,8,16,24):
        for v,(er,ar,ac,bt) in enumerate(vectors):
            c=Bench(r);c.mem[B:END]=bytes([seed])*4096;c.ram_word(6,marker)
            for off,x in ((0xa6c+4*g,er),(0xa61+5*g,ar),(0xa87+4*g,ac),(0xa59+5*g,bt)):c.ram_byte(off,x)
            c.mem[IO]=mode;ex=bytearray(c.mem[B:END]);c.jump(start);calls=[]
            while (pc:=(c.pk<<16)|c.pc)!=join:
                assert c.steps<1000,(n,hex(pc))
                if pc in ts:calls.append((pc,c.ix,c.a))
                c.step(pc)
            et,at=temp(er,mode&8),temp(ar,mode&16);v2,v1=interp(T[init2],et),interp(T[init],et)
            exp=([(ts[0],cold if mode&8 else hot,er)] if 26<=er<253 else [])+[(ts[1],init2,et),(ts[2],init,et)]+([(ts[3],cold if mode&16 else hot,ar)] if 26<=ar<253 else [])
            assert calls==exp,(n,calls,exp)
            for off in (0xa6a,0xa6e,0xa6d,0xa68):ex[off+4*g]=et
            ex[0xa62+5*g]=ex[0x803]=at;ex[0xa6b+4*g]=v2;ex[0xc00]=v1;ex[0xc5d]=at if 26<=ar<253 else v1
            ex[0x6c7]|=8 if et==at==255 else 0
            chk(c,ex,mode,'temperature');s1=c.steps;h1=sha256(c.mem[B:END]).hexdigest();nc=len(calls)
            # Continue the same instance. No jumps, reset, memory or register writes by harness.
            calls=[]
            while (pc:=(c.pk<<16)|c.pc) not in (call,skip):
                assert c.steps-s1<1000,(n,hex(pc))
                if pc in aux:calls.append((pc,c.ix,c.a))
                c.step(pc)
            av=3<=ac<251;bv=5<=bt<=250;a=interp(T[acp],ac) if av else 224;b=interp(T[btp],bt) if bv else 190
            exp=([(aux[0],acp,ac)] if av else [])+([(aux[1],btp,bt)] if bv else [])
            assert calls==exp,(n,calls,exp)
            ex[0xa88+4*g]=a;ex[0xa5a+5*g]=ex[0xa5e+5*g]=b
            if marker==0x4ab6:ex[0x194]=b
            if av:ex[0xc5d]=a
            if bv:ex[0xc5d]=b
            assert pc==(call if marker==0x4ab6 else skip)
            chk(c,ex,mode,'auxiliary');h2=sha256(c.mem[B:END]).hexdigest()
            row=f'PASS {n} {seed:02X} {marker:04X} {mode:02X} {v} {s1} {c.steps-s1} {pc:05X} {h1} {h2}'
            print(row);out.update((row+'\n').encode());counts.update(cases=1,steps=c.steps,joins=1,checkpoints=2,lookups=nc+len(calls),call_gate=int(pc==call),skip=int(pc==skip))
    print('ROM TOTAL',n,json.dumps(counts,sort_keys=True),out.hexdigest());return counts

def main():
    print('Python',sys.version.split()[0]);print('MODE offline temperature/aux join; E3 call excluded')
    for n,h in PINS.items():
        b=Path(__file__).with_name(n).read_bytes();assert sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==h;print('PIN',n,h)
    images={}
    for p in sorted(Path(sys.argv[1]).iterdir()):
        if p.is_file() and p.stat().st_size==262144:
            r=p.read_bytes();h=sha256(r).hexdigest()
            if h in ROMS:assert ROMS[h] not in images;images[ROMS[h]]=r;print('ROM',ROMS[h],h)
    assert set(images)==set(ROMS.values());total=Counter()
    for n,r in sorted(images.items()):total.update(run(n,r))
    print('TOTAL',json.dumps(total,sort_keys=True));print('EXIT=0')
if __name__=='__main__':main()
