"""Offline stock post-QSPI I/O setup and marker composition; no hardware/EEPROM."""
from pathlib import Path
from hashlib import sha1,sha256
from collections import Counter
import sys
from cpu16sim import CPU
from cpu16 import decode
PINS={'cpu16sim.py':'6d3b53e241085d4f686af59a06cb5a3c05315d37','cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085','cpu16_isa.json':'7cc7427ae08bd042e4ec007aab8f3458257d5742'}
ROMS={'05269833AI':'37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd','05269834AJ':'936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3','05293190AC':'f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea','05032017AA':'0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4'}
B=0xf8000; END=B+4096; PORT=0xffa19; ADC=0xff70d
SCI=[(0xffc08,0),(0xffc09,0x40),(0xffc0a,0x10),(0xffc0b,0x0c),(0xff700,0),(0xff701,0),(0xff70b,7)]
BUS=[0xf901a,0xf901b,0xf9016,0xf9017]
def io_expected(r):
    # Stock branch selection reviewed against bank0, no option overrides.
    o=lambda a,m:bool(r[a]&m)
    words=[(0x1014,0xfa91 if o(0x32e,4) else 0xf891),(0x1012,0x1800),(0x1018,0 if o(0x32e,4) else 0x202c),(0x101c,5),(0x1020,0x2f if o(0x335,0x20) else 0x3f),(0x101e,2 if o(0x32b,0x20) else 0xe if o(0x32b,0x80) else 6)]
    words.extend((a,0xc01b if a<0x105e or o(0x32b,0x80) else 0) for a in range(0x1056,0x1062,2))
    words.extend((a,0) for a in range(0x1024,0x103c if o(0x32b,0x80) else 0x1034,4))
    words.extend([(0x1062,0),(0x1064,0x61b if o(0x333,0x40) else 0),(0x1066,0),(0x1068,0xe01b if o(0x333,2) else 0xc61b if o(0x334,0x10) else 0),(0x106a,0xc209 if o(0x32f,6) else 0)])
    if o(0x32f,6):words.append((0x104c,0xfa))
    words.extend([(0x106c,0x61b),(0x106e,0x2000)])
    return [(B+a+i,(v>>8 if not i else v&255)) for a,v in words for i in (0,1)]
class Bench(CPU):
    def __init__(self,r,allowed):
        super().__init__(r);self.allowed=allowed;self.events=[];self.bus=[]
    def rb(self,a):
        a&=0xfffff;assert a<self.rom_size or B<=a<END or a in self.allowed or a in BUS,('read',hex(a))
        if a in BUS:self.bus.append(a)
        return super().rb(a)
    def wb(self,a,v):
        a&=0xfffff;assert B<=a<END or a in self.allowed,('write',hex(a));self.events.append((a,v&255));super().wb(a,v)
def case(r,g,m,seed,pattern):
    io=io_expected(r);c=Bench(r,{a for a,v in SCI+io}|{PORT,ADC});c.mem[B:END]=bytes((seed+i*17)&255 for i in range(4096));c.ram_word(6,m)
    for a,v in SCI+io:c.mem[a]=seed^0xa5
    for i,a in enumerate(BUS):c.mem[a]=(pattern+i*37)&255
    c.mem[PORT]=seed^0x73;c.mem[ADC]=0x99;before=bytes(c.mem[B:END]);e=bytearray(before);port=c.mem[PORT]
    bus_before=bytes(c.mem[a] for a in BUS);warm=m==0x4ab5;start=0xd2fa+10*g;mid=0xd432+10*g;stop=(0xd538+20*g) if warm else (0xd458+10*g)
    c.jump(start);points={}
    while (pc:=(c.pk<<16)|c.pc)!=stop:
        assert c.steps<12000,hex(pc);assert decode(r,pc).mn!='JSR',hex(pc)
        if pc==0xd318+10*g:
            assert c.events==SCI and c.mem[B:END]==before;points['sci']=c.steps
        if pc==mid:
            assert c.events==SCI+io,(len(c.events),len(SCI+io),[(a,b) for a,b in zip(c.events,SCI+io) if a!=b][:6])
            assert c.bus==BUS and c.mem[B:END]==before;points['io']=c.steps
        c.step(pc)
    assert len(points)==2 and c.sp==0x8ffe and c.ccr()&0xe0==0xe0 and c.mem[:len(r)]==r
    e[10]&=0xef;events=SCI+io+[(B+10,e[10])]
    if warm:
        e[0x2ee:]=bytes(4096-0x2ee);events += [(PORT,port&31),(ADC,0x30)]+[(a,0) for a in range(B+0x2ee,END)]
        assert c.mem[PORT]==port&31 and c.mem[ADC]==0x30 and c.ix==0x9000
    else:
        e[0:2]=before[0xf0:0xf2];e[4:6]=before[0xf2:0xf4];e[2:4]=before[0xf4:0xf6];e[8:10]=b'\0\0';events += [(B+i,e[i]) for i in (0,1,4,5,2,3,8,9)]
        assert c.mem[PORT]==port and c.mem[ADC]==0x99
    assert c.mem[B:END]==e and c.events==events and bytes(c.mem[a] for a in BUS)==bus_before
    return Counter(cases=1,warm=int(warm),cold=int(not warm),steps=c.steps,io_steps=points['io']-points['sci'],io_writes=len(io),writes=len(events),bus_reads=len(c.bus))
def main():
    print('Python',sys.version.split()[0],flush=True)
    for n,p in PINS.items():
        b=Path(__file__).with_name(n).read_bytes().replace(b'\r\n',b'\n');h=sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();assert h==p;print('pin',n,h,flush=True)
    assert len(sys.argv)==5;total=Counter()
    for (name,h),path in zip(ROMS.items(),sys.argv[1:]):
        r=Path(path).read_bytes();assert len(r)==262144 and sha256(r).hexdigest()==h;g=int(name=='05032017AA');t=Counter()
        for m in (0x4ab4,0x4ab5,0x4ab6,0x4ab7):
            for seed in (0,0x55,0xaa,0xff):
                for pattern in (0,0xff):
                    x=case(r,g,m,seed,pattern);t.update(x);print(f'PASS {name} marker={m:04X} seed={seed:02X} bus={pattern:02X} {dict(x)}',flush=True)
        print('ROM TOTAL',name,h,dict(t),flush=True);total.update(t)
    print('TOTAL',dict(total),flush=True)
if __name__=='__main__':main()
