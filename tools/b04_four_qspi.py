"""Offline QSPI startup call regression; synthetic status/completion, no physical device."""
from pathlib import Path
from hashlib import sha1, sha256
from collections import Counter
import sys
from cpu16sim import CPU
from cpu16 import decode
PINS={'cpu16sim.py':'6d3b53e241085d4f686af59a06cb5a3c05315d37','cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085','cpu16_isa.json':'7cc7427ae08bd042e4ec007aab8f3458257d5742'}
ROMS={'05269833AI':'37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd','05269834AJ':'936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3','05293190AC':'f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea','05032017AA':'0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4'}
B=0xf8000; E=B+0x6b6; SPSR=0xffc1f; SPCR1=0xffc1a; SPCR2=0xffc1c; RR1=0xffd02
Q={SPCR1,SPCR2,SPCR2+1,SPSR,0xffd41,0xffd42,0xffd22,0xffd23,0xffd24,0xffd25}
class Bench(CPU):
 def __init__(self,r,d,status,delays):
  super().__init__(r);self.doff=d;self.status=status;self.delays=delays;self.polls=[];self.transfers=[];self.events=[];self.rr=0
 def rb(self,a):
  a&=0xfffff;assert a<self.rom_size or B<=a<B+4096 or a in Q or a in (RR1,RR1+1),('read',hex(a))
  if a==SPSR and self.ins.addr==0x382a0+self.doff:
   self.polls[-1]+=1
   if self.polls[-1]==self.delays[len(self.polls)-1]:
    self.mem[SPSR]|=128
    if len(self.polls)==1:self.mem[RR1:RR1+2]=bytes([0xa5,self.status])
  if a in (RR1,RR1+1):self.rr+=1
  return super().rb(a)
 def wb(self,a,v):
  a&=0xfffff;assert a in Q or a==E or B+0xfe0<=a<B+4096,('write',hex(a))
  if a in Q or a==E:self.events.append((a,v&255))
  super().wb(a,v)
  if a==SPCR1 and self.ins.addr==0x38296+self.doff:
   sel=self.rw(SPCR2); k=sel&255;self.transfers.append((sel,self.rw(0xffd20+2*k),self.mem[0xffd40+k]));self.polls.append(0)
def case(r,g,status,first,second,seed,marker):
 d=8*g;start=0xd2f6+10*g; stop=start+decode(r,start).size
 c=Bench(r,d,status,(first,second));c.mem[B:B+4096]=bytes([seed])*4096;c.ram_word(6,marker);c.ram_byte(0x945+2*g,0);c.mem[SPCR1]=0;c.mem[SPSR]=0x11;c.mem[RR1:RR1+2]=bytes([0x5c,status]);before=bytearray(c.mem[B:B+0xfe0]);err=before[0x6b6];c.jump(start)
 while (pc:=(c.pk<<16)|c.pc)!=stop:
  assert c.steps<2500,hex(pc);c.step(pc)
 two=not(status&1) and bool(status&12); ds=[first]+([second] if two else []);counts=[255 if x is None else x for x in ds];timeouts=sum(x is None for x in ds)
 assert c.transfers==[(0x101,0x500,0x4b)]+([(0x202,0x100,0x4b)] if two else []) and c.polls==counts and c.rr==2
 before[0x6b6]=err|(2 if timeouts else 0)
 assert c.mem[B:B+0xfe0]==before and c.mem[:len(r)]==r and c.sp==0x8ffe and c.ccr()&0xe0==0xe0 and c.mem[SPSR]==0x11
 assert sum(a==E for a,v in c.events)==timeouts
 return c.steps,len(ds),sum(counts),timeouts

def main():
 print('Python',sys.version.split()[0]);assert len(sys.argv)==5
 for n,p in PINS.items():
  b=Path(__file__).with_name(n).read_bytes().replace(b'\r\n',b'\n');h=sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();assert h==p;print('pin',n,h)
 cases=[(s|hi,3,3,0x40,0x4ab5) for hi in (0,0xf0) for s in range(16)]
 extras=[(0,1,3),(1,255,3),(0,None,3),(5,None,3),(4,1,255),(8,255,1),(12,1,None),(4,None,1),(8,None,None),(12,255,255),(4,255,None),(8,1,1)]
 cases += [(s,a,b,0x42 if i%3==0 else 0x40,0x4ab6 if i%2 else 0x4ab5) for i,(s,a,b) in enumerate(extras)]
 total=Counter()
 for (name,h),path in zip(ROMS.items(),sys.argv[1:]):
  r=Path(path).read_bytes();assert len(r)==262144 and sha256(r).hexdigest()==h;g=int(name=='05032017AA');start=0xd2f6+10*g;assert decode(r,start).target()==0x382f2+8*g
  result=Counter()
  for s,a,b,seed,m in cases:
   v=case(r,g,s,a,b,seed,m);result.update(dict(zip(('steps','transfers','polls','timeouts'),v)));result['cases']+=1
   print(f'PASS {name} status={s:02X} delays={a},{b} marker={m:04X} steps={v[0]} transfers={v[1]} polls={v[2]} timeouts={v[3]}',flush=True)
  total.update(result);print('ROM TOTAL',name,h,dict(result),'stop',hex(start+decode(r,start).size),flush=True)
 print('TOTAL',dict(total),flush=True)
if __name__=='__main__':main()
