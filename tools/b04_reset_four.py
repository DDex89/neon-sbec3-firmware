"""Offline stock retained-RAM admission on four exact ROMs; no hardware."""
from pathlib import Path
from hashlib import sha1, sha256
import sys
from cpu16sim import CPU
from cpu16 import decode
PINS={'cpu16sim.py':'6d3b53e241085d4f686af59a06cb5a3c05315d37','cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085','cpu16_isa.json':'7cc7427ae08bd042e4ec007aab8f3458257d5742'}
ROMS={'05269833AI':'37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd','05269834AJ':'936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3','05293190AC':'f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea','05032017AA':'0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4'}
B=0xf8000; END=B+0x2ee; SCR=set(range(B+0xf0,B+0x100))
MM=[(0xffa04,0x7f),(0xffa05,0x80),(0xffa00,0x61),(0xffa01,0x48),(0xffb05,0xff),(0xffb06,0x80),(0xffb07,0),(0xffb00,8),(0xffa41,0),(0xffa41,0x20),(0xffa27,0x55),(0xffa27,0xaa)]
ALLOWED={a for a,v in MM}
class Bench(CPU):
 def __init__(self,r):
  super().__init__(r);self.mm=[];self.sums=[]
 def rb(self,a):
  a&=0xfffff;assert a<0x40000 or B<=a<B+4096 or a in ALLOWED,hex(a)
  if self.ins.addr==0xc40c:self.sums.append(a)
  return super().rb(a)
 def wb(self,a,v):
  a&=0xfffff;assert B<=a<B+4096 or a in ALLOWED,hex(a)
  if a in ALLOWED:self.mm.append((a,v&255))
  return super().wb(a,v)
def case(r,seed,mode):
 c=Bench(r);c.set_ccr(0xe0,pk=False)
 for a in range(B+10,END):c.mem[a]=(seed+17*(a-B))&255
 for a in SCR:c.mem[a]=0
 base=sum(c.mem[B+10:END])&65535;c.ram_word(6,(base+(mode==2))&65535)
 if mode==1:c.mem[B+0x100]^=1
 if mode==3:c.mem[B+0xf0]=0xaa
 if mode==4:c.mem[END]=0x55
 if mode==5:c.mem[B+0x100]=1;c.mem[B+0x101]=2;c.ram_word(6,sum(c.mem[B+10:END])&65535);c.mem[B+0x100]=2;c.mem[B+0x101]=1
 before=bytes(c.mem[B:END+1]);expected=sum(c.mem[a] for a in range(B+10,END) if a not in SCR)&65535;stored=c.ram_word(6);match=expected==stored
 assert match==(mode not in (1,2))
 c.jump(0xd08c);observed=False
 while (pc:=(c.pk<<16)|c.pc)!=0xd0ee:
  assert c.steps<5000,hex(pc)
  if pc==0xd0e2:
   assert c.d==expected and c.ram_word(6)==stored and c.ram_byte(10)==(before[10]|2);observed=True
  c.step(pc)
 assert observed and c.sums==list(range(B+10,END)) and c.mm==MM
 assert c.ram_word(6)==(0x4ab5 if match else 0x4ab6) and c.ram_byte(10)==((before[10]|2) if match else 0x80)
 assert c.ram_word(0xc5d)==expected and c.sp==0x8ffe and c.ccr()&0xe0==0xe0 and c.mem[:len(r)]==r
 assert not any(c.mem[a] for a in SCR)
 assert {B+i for i,(a,b) in enumerate(zip(before,c.mem[B:END+1])) if a!=b}<={B+6,B+7,B+10}|SCR
 return c.steps
print('Python',sys.version.split()[0])
for n,p in PINS.items():
 b=Path(__file__).with_name(n).read_bytes().replace(b'\r\n',b'\n');h=sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();assert h==p;print('pin',n,h)
assert len(sys.argv)==5
total=0
for (name,h),path in zip(ROMS.items(),sys.argv[1:]):
 r=Path(path).read_bytes();assert len(r)==262144 and sha256(r).hexdigest()==h
 assert decode(r,0xd0d6).target()==0xc3f0 and decode(r,0xd0e4).target()==0xd0ec
 steps=sum(case(r,seed,mode) for seed in (0,0x55,0xaa,0xff) for mode in range(6));total+=steps
 print('PASS',name,h,'24/24',steps,'steps; 17760 checksum reads; stop D0EE',flush=True)
print('TOTAL 96/96',total,'steps; 71040 checksum reads; flat MMIO; no First Main',flush=True)
