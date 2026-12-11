"""Offline ordinary SCI/ADC setup and RAM retention slices. No EEPROM or hardware."""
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
class Bench(CPU):
 def __init__(self,r,allowed):
  super().__init__(r);self.allowed=allowed;self.events=[]
 def rb(self,a):
  a&=0xfffff;assert a<self.rom_size or B<=a<END or a in self.allowed,('read',hex(a));return super().rb(a)
 def wb(self,a,v):
  a&=0xfffff;assert B<=a<END or a in self.allowed,('write',hex(a));self.events.append((a,v&255));super().wb(a,v)
def run(c,r,start,stop):
 c.jump(start)
 while (pc:=(c.pk<<16)|c.pc)!=stop:
  assert c.steps<12000,hex(pc);assert decode(r,pc).mn!='JSR',hex(pc);c.step(pc)
 assert c.sp==0x8ffe and c.ccr()&0xe0==0xe0 and c.mem[:len(r)]==r
 return c.steps

def sci(r,g,seed):
 c=Bench(r,{a for a,v in SCI});c.mem[B:END]=bytes((seed+i*17)&255 for i in range(4096));before=bytes(c.mem[B:END]);
 for a,v in SCI:c.mem[a]=seed
 start=0xd2fa+10*g;stop=0xd318+10*g
 n=run(c,r,start,stop);assert c.events==SCI and c.mem[B:END]==before
 return n,len(c.events)

def marker(r,g,m,seed,port):
 c=Bench(r,{PORT,ADC});c.mem[B:END]=bytes((seed+i*17)&255 for i in range(4096));c.ram_word(6,m);c.mem[PORT]=port;c.mem[ADC]=0x99;before=bytes(c.mem[B:END]);e=bytearray(before);e[10]&=0xef
 warm=m==0x4ab5;start=0xd432+10*g;stop=(0xd538+20*g) if warm else (0xd458+10*g)
 n=run(c,r,start,stop)
 events=[(B+10,e[10])]
 if warm:
  e[0x2ee:]=bytes(4096-0x2ee);events += [(PORT,port&31),(ADC,0x30)]+[(a,0) for a in range(B+0x2ee,END)]
  assert c.ix==0x9000 and c.mem[PORT]==port&31 and c.mem[ADC]==0x30
 else:
  e[0:2]=before[0xf0:0xf2];e[4:6]=before[0xf2:0xf4];e[2:4]=before[0xf4:0xf6];e[8:10]=b'\0\0';events += [(B+i,e[i]) for i in (0,1,4,5,2,3,8,9)]
  assert c.mem[PORT]==port and c.mem[ADC]==0x99
 assert c.mem[B:END]==e and c.events==events,(hex(m),hex(stop),len(c.events),len(events))
 return n,len(events)

def main():
 print('Python',sys.version.split()[0],flush=True)
 for n,p in PINS.items():
  b=Path(__file__).with_name(n).read_bytes().replace(b'\r\n',b'\n');h=sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();assert h==p;print('pin',n,h,flush=True)
 assert len(sys.argv)==5;total=Counter()
 for (name,h),path in zip(ROMS.items(),sys.argv[1:]):
  r=Path(path).read_bytes();assert len(r)==262144 and sha256(r).hexdigest()==h;g=int(name=='05032017AA');c=Counter()
  assert decode(r,0xd444+10*g).target()==0xd4be+20*g
  for seed in range(0,256,17):
   n,w=sci(r,g,seed);c.update(sci_cases=1,sci_steps=n,sci_writes=w)
   print(f'PASS {name} SCI seed={seed:02X} steps={n} writes={w}',flush=True)
  for m in (0x4ab4,0x4ab5,0x4ab6,0x4ab7):
   for seed in (0,0x55,0xaa,0xff):
    for port in (0,0x1f,0x73,0xff):
     n,w=marker(r,g,m,seed,port);k='warm' if m==0x4ab5 else 'cold';c.update({k+'_cases':1,k+'_steps':n,k+'_writes':w});print(f'PASS {name} {k} marker={m:04X} seed={seed:02X} port={port:02X} steps={n} writes={w}',flush=True)
  print('ROM TOTAL',name,h,dict(c),flush=True);total.update(c)
 print('TOTAL',dict(total),flush=True)
if __name__=='__main__':main()
