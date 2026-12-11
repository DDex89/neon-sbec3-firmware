"""Read-only original ROM instruction-model qualification; no live I/O."""
from pathlib import Path
from hashlib import sha1, sha256
from collections import Counter
import sys
from cpu16 import decode
from cpu16sim import CPU
PINS={'cpu16sim.py':'6d3b53e241085d4f686af59a06cb5a3c05315d37','cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085','cpu16_isa.json':'7cc7427ae08bd042e4ec007aab8f3458257d5742'}
ROMS={'05269833AI':'37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd','05269834AJ':'936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3','05293190AC':'f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea','05032017AA':'0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4'}
B=0xf8000;END=0xf9000
PTS=[(110,239),(128,233),(143,228),(158,223),(171,218)]
class Bench(CPU):
 def rb(self,a):
  a&=0xfffff;assert a<self.rom_size or B<=a<END,('read',hex(a));return super().rb(a)
 def wb(self,a,v):
  a&=0xfffff;assert B<=a<END,('write',hex(a));return super().wb(a,v)
def curve(t):
 if t<=PTS[0][0]:return PTS[0][1]
 if t>=PTS[-1][0]:return PTS[-1][1]
 for (x,y),(x2,y2) in zip(PTS,PTS[1:]):
  if x<=t<=x2:return y-(t-x)*(y-y2)//(x2-x)
 raise AssertionError(t)
def word(buf,p,v):buf[p:p+2]=v.to_bytes(2,'big')
def run(name,r):
 g=int(name=='05032017AA');d=0x3e*g;k=0x88*g
 start=0xd972+d;stop=0xda2a if g else 0xd9f6
 assert decode(r,0xd988+d).target()==0x2c6de+k
 assert decode(r,stop).mn=='BRSET'
 assert r[0x333]&0x80
 def val(p):return r[decode(r,p+d).vals[0][1]]
 assert [val(p) for p in (0xd978,0xd990,0xd9a4,0xd9c0,0xd9c4)]==[5,0,128 if g else 5,3,92]
 assert r[0x7089+42*g:0x7095+42*g]==bytes([5,128,110,239,128,233,143,228,158,223,171,218])
 assert [r[decode(r,p+k).vals[0][1]] for p in (0x2c6e8,0x2c6ec,0x2c6fa)]==[0 if g else 4,7,211]
 print('ROM',name,'start',hex(start),'stop',hex(stop),'offset',0 if g else 4,'BARO tail',r[0xd9ec+d:0xd9f6+d].hex(),flush=True)
 counts=Counter();digest=sha256();c=Bench(r)
 def audit(t,raw,old,baro,seed):
  c.reset_regs();c.mem[B:END]=bytes([seed])*4096;c.reads.clear();c.writes.clear()
  for p,v in ((0xa5a+5*g,t),(0xa74+4*g,raw),(0xb,old),(0xc,baro)):c.ram_byte(p,v)
  exp=bytearray(c.mem[B:END]);c.jump(start);calls=[]
  while (pc:=(c.pk<<16)|c.pc)!=stop:
   assert c.steps<1000,hex(pc)
   if pc==0xd988+d:calls.append((pc,c.a))
   if pc==0x2c6e4+k:calls.append((pc,c.a,c.ix))
   c.step(pc)
  assert calls==[(0xd988+d,t),(0x2c6e4+k,t,0x7089+42*g)],calls
  prev=(old+3)%256;closed=prev if prev<92 else min(92,(raw+6)%256);above=max(0,raw-closed);charge=max(211,curve(t)-(0 if g else 4));newbaro=baro if g or baro>=128 else 240
  word(exp,0x452+6*g,1250);exp[0xdb9-8*g]=charge;exp[0xc03]=0;word(exp,0xc04,65535);exp[0xc02]|=16
  exp[0x42f+6*g]=128 if g else 5;exp[0x434+6*g]=100;exp[0xa70+4*g]=exp[0xa72+4*g]=raw;exp[0xb]=closed;exp[0xa75+4*g]=above;exp[0xc30]|=128 if above else 0;exp[0xc]=newbaro;exp[0xc5d]=curve(t)
  assert c.mem[B:END-32]==exp[:-32],(name,t,raw,old,baro,[(hex(i),x,y) for i,(x,y) in enumerate(zip(c.mem[B:END-32],exp[:-32])) if x!=y][:20])
  assert c.sp==0x8ffe and c.ccr()&0xe0==0xe0 and c.mem[:len(r)]==r
  counts.update(cases=1,steps=c.steps,charge_calls=1,lookup_calls=1,baro_low=int(baro<128),baro_changed=int(baro!=newbaro),old_wrap=int(old>=253),raw_wrap_admitted=int(prev>=92 and raw>=250),above_positive=int(above>0));digest.update(bytes((t,raw,old,baro,seed,charge,closed,above,newbaro)))
  print(f'PASS {name} BAT={t:02X} TPS={raw:02X} old={old:02X} BARO={baro:02X}->{newbaro:02X} charge={charge:02X} closed={closed:02X} above={above:02X} steps={c.steps}')
 for t in range(256):audit(t,(17*t)%256,(29*t)%256,255-t,0x55 if t%2 else 0xa5)
 edges=(0,3,88,89,92,127,250,255)
 for i,raw in enumerate(edges):
  for j,old in enumerate(edges):audit((i*31+j*17)%256,raw,old,127 if (i+j)%2 else 128,0xa5 if (i+j)%2 else 0x55)
 print('ROM TOTAL',name,dict(counts),'digest',digest.hexdigest(),flush=True);return counts
if __name__=='__main__':
 print('Python',sys.version.split()[0],flush=True)
 for n,p in PINS.items():
  raw=Path(__file__).with_name(n).read_bytes().replace(b'\r\n',b'\n');h=sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest();assert h==p;print('pin',n,h,flush=True)
 assert len(sys.argv)==5;total=Counter()
 for (name,h),path in zip(ROMS.items(),sys.argv[1:]):
  r=Path(path).read_bytes();assert len(r)==262144 and sha256(r).hexdigest()==h;print('SHA256',name,h,flush=True);total.update(run(name,r))
 print('TOTAL',dict(total),flush=True)
