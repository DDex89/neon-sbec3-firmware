#!/usr/bin/env python3
"""Family D/E/F/G reset-to-first-Main, hash-pinned candidate CPU16 and explicit MMIO.
Usage: python stock_b04_sibling_g05_reset.py <stock-repo> <G05-extracted> [ROM]
Use unmodified ROM build output and verified G05 archive/core. No IRQ scheduling,
physical device model, ROM patches, register forcing or RAM mutation after reset.
One native prefix run per ROM/mode; each case forks that exact state in memory.
"""
import collections,copy,hashlib,json,pathlib,sys
if not __debug__:raise RuntimeError('Assertions required')
repo=pathlib.Path(sys.argv[1]).resolve();core=pathlib.Path(sys.argv[2]).resolve()/'core'
CORE={
'cpu16sim.py':'e25e892c6c3335bcdff2a11519dc8727e1ea3d53041223c1eaa7be21f888f479',
'cpu16.py':'b4f2055a5c6beb8e3e8428bfd698806967778ee0251c32931803bf4dd173554b',
'cpu16_isa.json':'21282fd2a52d9b0154bedbe3c6099a89894c5b79b00e6c7f53bca81b8a39d96f',
'cpu16frames.py':'ffd8ab86932565e82c53d6a0ee9687afcf5d64515006efd54a158621c511701a'}
def sha(b):return hashlib.sha256(b).hexdigest()
for f,h in CORE.items():assert sha((core/f).read_bytes())==h
sys.path.insert(0,str(core))
import cpu16sim,cpu16
from cpu16sim import CPU,RAM_BASE
from cpu16 import decode
for mod in (cpu16sim,cpu16):assert pathlib.Path(mod.__file__).resolve().parent==core
# Family, ROM SHA256, vector, marker PC, restore, table start/end, flags,
# cursor, busy byte, SLOCK branch, first Main.
ROMS={
'05269833AH':('D','91cb7e264c3cc657153ccab9c8137ef2ae12d96ce5dae670ed29a4a3ed6af9da',0xd132,0xd192,0x3865a,0x3843e,0x385d2,0x94a,0x94b,0x945,0xdc34,0xdca6),
'05269833AI':('E','37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd',0xd08c,0xd0ec,0x38668,0x38448,0x385e0,0x94a,0x94b,0x945,0xdba6,0xdc18),
'05293190AC':('F','f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea',0xd08c,0xd0ec,0x38674,0x38448,0x385ec,0x94a,0x94b,0x945,0xdbbe,0xdc36),
'05032017AA':('G','0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4',0xd08c,0xd0ec,0x38674,0x38450,0x385ec,0x94c,0x94d,0x947,0xdbde,0xdc50)}
def data(a):return (a*37+0x29)&255
def pc(c):return c.pk*65536+c.pc
def emit(**r):print(json.dumps(r,sort_keys=True),flush=True)
class Boot(CPU):
    def __init__(self,image):
        super().__init__(image,ram_size=0x1000)
        self.frames=[];self.active=False;self.fail=None;self.requests=[]
        self.mapped=[];self.dest=set();self.selected=None
        self.overrides=collections.Counter()
    def wb(self,a,v):
        super().wb(a,v)
        if a==0xffc1a and v&128: # CPU writes SPE; sample actual selector and TR1.
            sel=int.from_bytes(self.mem[0xffc1c:0xffc1e],'big')
            cmd,lo=self.mem[0xffd22:0xffd24]
            self.selected=(sel,cmd,lo)
            self.frames.append((self.steps,sel,cmd,lo))
            if self.active and sel==0x0201 and cmd&7==3:
                self.requests.append(((cmd>>3)&1)*256+lo)
        if self.active and a in self.dest:self.mapped.append((a-RAM_BASE,v&255))
    def rb(self,a):
        q=self.selected;val=None
        if a==0xffa05:val=super().rb(a)|8 # SYNCR SLOCK
        elif a==0xff90b:val=1 # TCNT low byte nonzero
        elif a==0xff70e:val=255 # ADCSTAT immediate completion
        elif 0xff711<=a<=0xff71f and a&1:val=128 # synthetic ADC values
        elif a==0xffc1f: # SPSR SPIF; bounded firmware timeout if withheld
            failed=(self.active and q and q[0]==0x0201 and q[1]&7==3
                    and (self.fail=='all' or bool(self.requests) and len(self.requests)-1==self.fail))
            val=0 if failed else 128
        elif q and q[1]&7==3 and q[0]==0x0201 and a in (0xffd04,0xffd05):
            val=data(((q[1]>>3)&1)*256+q[2]) if a==0xffd04 else 0x5a
        elif q and q[1]&7==3 and q[0]==0x0301 and a in range(0xffd04,0xffd08):
            val=data(((q[1]>>3)&1)*256+q[2]+a-0xffd04)
        if val is not None:self.reads.add(a);self.overrides[a]+=1;return val
        return super().rb(a)

def prefix(image,reset,m,entry,cold):
    c=Boot(image);c.ram_word(6,int(cold));c.jump(reset)
    marker=0x4ab6 if cold else 0x4ab5;events={};lded=[]
    for _ in range(150000):
        x=pc(c)
        if x==m:
            assert c.iy==marker and c.ram_word(0xc5d)==0
            events['marker']=[x,c.steps,c.ram_word(6),c.iy,c.ram_byte(0xa)]
        if x==entry:
            assert c.ram_word(6)==marker and (c.sk,c.sp)==(15,0x8ffa)
            assert c.mem[:len(image)]==image and 'marker' in events
            return c,events,lded
        ins=decode(c.mem,x)
        if ins and ins.mn=='LDED' and ins.mode=='EXT':
            ccr=c.ccr()
            # Independent EXT address from encoded operand, no model helper.
            adr=(c.ek<<16)|int.from_bytes(ins.raw[-2:],'big')
            expected=int.from_bytes(c.mem[adr:adr+4],'big')
            c.step(x)
            assert (c.e<<16)|c.d==expected and c.ccr()==ccr and pc(c)==x+ins.size
            lded.append(dict(pc=x,op=ins.raw.hex(),address=adr,ed=expected,ccr=ccr))
        else:c.step(x)
    raise AssertionError(f'prefix limit at {pc(c):05x}')

def reach(c,endpoint,max_steps):
    for _ in range(max_steps):
        x=pc(c)
        if x==endpoint:return
        c.step(x)
    raise AssertionError(f'limit at {pc(c):05x}, expected {endpoint:05x}')

def audit(name):
    family,h,r,m,entry,a,b,flag,cursor,busy,lock,main=ROMS[name]
    image=(repo/'build'/f'{name}.bin').read_bytes()
    assert len(image)==262144 and sha(image)==h and int.from_bytes(image[2:4],'big')==r
    assert decode(image,entry+0x22).mn=='RTS'
    assert decode(image,lock).target()==main and decode(image,main).mn=='JSR'
    table=[(int.from_bytes(image[i:i+2],'big'),int.from_bytes(image[i+2:i+4],'big')) for i in range(a,b,4)]
    n=len(table);assert len({x for x,y in table})==len({y for x,y in table})==n
    for cold in (False,True):
        mode='cold' if cold else 'warm';mark=0x4ab6 if cold else 0x4ab5
        snap,events,lded=prefix(image,r,m,entry,cold)
        assert not snap.ram_byte(busy)&0x80 and not snap.ram_byte(0x6b6)&2
        assert bool(lded)==cold
        emit(kind='prefix',family=family,rom=name,mode=mode,steps=snap.steps,events=events,
             lded=lded,table=table,frames=snap.frames,overrides=dict(snap.overrides),
             ram_sha256=sha(snap.mem[RAM_BASE:RAM_BASE+0x1000]))
        total=0
        for fail in (-1,*range(n),'all'):
            c=copy.deepcopy(snap);start=c.steps;frame_start=len(c.frames)
            c.active=True;c.fail=fail;c.dest={RAM_BASE+y for x,y in table}
            reach(c,entry+0x22,150000)
            expected=[(y,0 if fail=='all' or fail==i else data(x)) for i,(x,y) in enumerate(table)]
            assert c.mapped==expected,(name,mode,fail,c.mapped[:5],expected[:5])
            assert c.requests==[x for x,y in table]
            assert c.ram_byte(cursor)==255 and c.ram_byte(flag)==0
            assert bool(c.ram_byte(0x6b6)&2)==(fail!=-1)
            assert bool(c.ram_byte(busy)&0x20)==(fail in ('all',n-1))
            assert all(c.ram_byte(y)==v for y,v in expected)
            assert c.ram_word(6)==mark
            steps_restore=c.steps-start;restore_error=c.ram_byte(0x6b6);restore_busy=c.ram_byte(busy)
            c.active=False;c.fail=None
            reach(c,lock,25000);lock_steps=c.steps
            c.step(lock)
            assert pc(c)==main and c.ram_word(6)==mark and (c.sk,c.sp)==(15,0x8ffe)
            assert c.mem[:len(image)]==image
            assert len(c.frames)-frame_start==n
            assert all(s==0x0201 and cmd&7==3 and ((cmd>>3)&1)*256+lo==addr
                       for (_,s,cmd,lo),(addr,_) in zip(c.frames[frame_start:],table))
            delta=c.steps-start;total+=delta
            emit(kind='case',family=family,rom=name,mode=mode,fail=fail,
                 prefix_steps=start,restore_steps=steps_restore,suffix_steps=delta,lock_step=lock_steps,
                 first_main=main,total_path_steps=c.steps,marker=mark,restore_hwerror=restore_error,
                 restore_busy=restore_busy,main_hwerror=c.ram_byte(0x6b6),main_busy=c.ram_byte(busy),
                 requests=c.requests,mapped=c.mapped,restore_digest=sha(bytes(v for y,v in expected)),
                 main_ram_sha256=sha(c.mem[RAM_BASE:RAM_BASE+0x1000]),stack=[c.sk,c.sp],
                 frames=c.frames[frame_start:],overrides=dict(c.overrides))
        emit(kind='summary',family=family,rom=name,mode=mode,status='CANDIDATE_SCOPED_PASS',cases=n+2,
             success=1,single_timeout=n,all_timeout=1,first_main=n+2,prefix_steps=snap.steps,suffix_steps=total)
if __name__=='__main__':
    for n in ([sys.argv[3]] if len(sys.argv)>3 else ROMS):audit(n)
