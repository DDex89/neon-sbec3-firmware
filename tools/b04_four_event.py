"""Offline original ROM event-init and temperature publication, stop before CalcDeadTime."""
from pathlib import Path
from hashlib import sha1,sha256
from collections import Counter
import sys
from cpu16 import decode
from cpu16sim import CPU
PINS={'cpu16sim.py':'6d3b53e241085d4f686af59a06cb5a3c05315d37','cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085','cpu16_isa.json':'7cc7427ae08bd042e4ec007aab8f3458257d5742'}
ROMS={'05269833AI':'37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd','05269834AJ':'936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3','05293190AC':'f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea','05032017AA':'0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4'}
B=0xf8000;END=B+4096
class Bench(CPU):
 def rb(self,a):
  a &= 0xfffff;assert a<self.rom_size or B<=a<END,('read',hex(a));return super().rb(a)
 def wb(self,a,v):
  a &= 0xfffff;assert B<=a<END,('write',hex(a));return super().wb(a,v)
def word(buf,a,v):buf[a:a+2]=v.to_bytes(2,'big')
def lookup(points,x):
 if x<=points[0][0]:return points[0][1]
 if x>=points[-1][0]:return points[-1][1]
 for (a,b),(c,d) in zip(points,points[1:]):
  if a<=x<=c:return b-(x-a)*(b-d)//(c-a)
 raise AssertionError(x)
def run(name,r):
 g=name=='05032017AA';f=name=='05293190AC';aj=name=='05269834AJ';start=0xda2a if g else 0xd9f6;stop=0xdac0 if g else 0xda92 if f else 0xda8c
 hook=0xda66 if g else 0xda32;lp=0xdab8 if g else 0xda8a if f else 0xda84;table=0x199f if g else 0x1500 if f else 0x1474
 pts=[(255,0)] if g else [(121,224),(144,1)] if aj else [(121,224),(138,59),(155,1)]
 assert r[table:table+2+len(pts)*2]==bytes([len(pts),128]+[v for pt in pts for v in pt]);assert not r[0x32b]&0x80 and not r[0x32c]&0x40
 assert r[decode(r,start+8).vals[0][1]]==26 and decode(r,hook).target()==0x3d000 and decode(r,0x3d000).mn=='RTS'
 assert decode(r,lp).target()==0xc08e and decode(r,stop).target()==0x1001c
 c=Bench(r);counts=Counter();digest=sha256();off=8 if g else 0
 for mode,seed in enumerate((0,0x55,0xaa,0xff)):
  for ect in range(256):
   cr=(ect*(2*mode+1)+mode*67)%256
   c.reset_regs();c.mem[B:END]=bytes([seed])*4096;c.reads.clear();c.writes.clear();c.ram_byte(0xa6a+4*g,ect);c.ram_byte(0xea,cr);exp=bytearray(c.mem[B:END]);c.jump(start);calls=[]
   while (pc:=(c.pk<<16)|c.pc)!=stop:
    assert c.steps<500,hex(pc)
    if pc==hook:calls.append(('hook',pc))
    if pc==lp:calls.append(('lookup',c.a,c.ix))
    c.step(pc)
   assert calls==[('hook',hook),('lookup',ect,table)],calls
   word(exp,0xd90-off,0xd00);word(exp,0xd92-off,0x7300)
   for a in (0xd82,0xd84,0xd8a,0xd8c):word(exp,a-off,0xffff)
   for a in (0xd80,0xd88):word(exp,a-off,0x8000)
   if f:exp[0xea]=cr&3
   if ect>=88:exp[0x774]|=16
   value=lookup(pts,ect);exp[0x7c4]=value;exp[0xc5d]=value
   assert c.mem[B:END-32]==exp[:-32],(name,mode,ect,[(hex(i),x,y) for i,(x,y) in enumerate(zip(c.mem[B:END-32],exp[:-32])) if x!=y][:20])
   assert c.sp==0x8ffe and c.ccr()&0xe0==0xe0 and c.mem[:len(r)]==r
   counts.update(cases=1,steps=c.steps,lookup_calls=1,hook_calls=1,hot_gate=int(ect>=88),crank_flags_changed=int(f and cr!=cr&3));digest.update(bytes((mode,ect,cr,value,exp[0xea],exp[0x774])))
   print(f'PASS {name} seed={seed:02x} ECT={ect:02x} crank={cr:02x}->{exp[0xea]:02x} value={value:02x} steps={c.steps}')
 print('ROM TOTAL',name,hex(start),hex(stop),pts,dict(counts),'digest',digest.hexdigest(),flush=True);return counts
if __name__=='__main__':
 print('Python',sys.version.split()[0],flush=True)
 for n,p in PINS.items():
  raw=Path(__file__).with_name(n).read_bytes().replace(b'\r\n',b'\n');h=sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest();assert h==p;print('pin',n,h,flush=True)
 assert len(sys.argv)==5;total=Counter()
 for (name,h),path in zip(ROMS.items(),sys.argv[1:]):
  r=Path(path).read_bytes();assert len(r)==262144 and sha256(r).hexdigest()==h;print('SHA256',name,h,flush=True);total.update(run(name,r))
 print('TOTAL',dict(total),flush=True)
