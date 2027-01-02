"""Offline selected stock raw ADC acquisition; no hardware, no security or EEPROM."""
from pathlib import Path
from hashlib import sha1,sha256
import sys
from cpu16sim import CPU
from cpu16 import decode
PINS={'cpu16sim.py':'6d3b53e241085d4f686af59a06cb5a3c05315d37','cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085','cpu16_isa.json':'7cc7427ae08bd042e4ec007aab8f3458257d5742'}
ROMS={'05269833AI':'37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd','05269834AJ':'936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3','05293190AC':'f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea','05032017AA':'0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4'}
B=0xf8000;END=B+4096;PORT=0xffa19;CTRL=0xff70d;STAT=0xff70e;RR=[0xff711+2*i for i in range(8)];IO=B+0x1012;SWSR=0xffa27;PC=0xffa41;SYN=0xffa04
INITIAL=(13,21,22,23,24,25,26,27)
def vec(a,b,c):return (a,b,c,33,34,35,36,37)
class ADC(CPU):
 def __init__(self,r,g,req,retain):
  super().__init__(r);self.req=req;self.starts=[];self.polls=[];self.ready=[];self.result_reads=[];self.watch=[];self.pending=False;self.delays=[];self.g=g
  for a,v in zip(RR,INITIAL):self.mem[a]=v
  self.mem[PORT]=0x1b;self.mem[PC]=0x20;self.mem[SYN]=0x7f;self.ram_word(0x1012,0x1800);self.ram_word(6,0x4ab5);self.ram_byte(0xc,0x5a);self.ram_byte(0xa,0xa3 if retain else 0x83)
  if g:
   self.ram_word(0x400,0xa5a5);self.ram_word(0x402,0x5a5a)
 def rb(self,a):
  a&=0xfffff
  assert a<self.rom_size or B<=a<END or a in {PORT,CTRL,STAT,IO,IO+1,PC,SYN,SWSR,*RR},('read',hex(a),hex(self.ins.addr))
  if a==STAT:
   assert self.ins.addr in ({0xd5ce,0xd646,0xd66e,0xd6a0} if self.g else {0xd5a8,0xd60c,0xd634,0xd666}) and self.pending
   j=len(self.starts)-1;self.polls[j]+=1;_,data,delay=self.req[j]
   if self.polls[j]==delay:
    for x,v in zip(RR,data):self.mem[x]=v
    self.pending=False;self.ready.append(j);self.mem[STAT]=0x80
  if a in RR:
   assert not self.pending
   self.result_reads.append((len(self.ready),RR.index(a),self.mem[a]))
  return super().rb(a)
 def wb(self,a,v):
  a&=0xfffff;v&=255
  assert B<=a<END or a in {PORT,CTRL,IO,IO+1,PC,SWSR},('write',hex(a),hex(self.ins.addr))
  super().wb(a,v)
  if a==SWSR:self.watch.append(v)
  if a==CTRL:
   assert v==0x20 and not self.pending
   j=len(self.starts);assert j<len(self.req) and self.mem[PORT]==self.req[j][0]|0x1b
   self.starts.append(self.mem[PORT]);self.polls.append(0);self.pending=True;self.mem[STAT]=0
 def step(self,pc):
  if pc in ({0xd5b8,0xd630,0xd68a} if self.g else {0xd592,0xd5f6,0xd650}):self.delays.append(self.e)
  return super().step(pc)
def audit(r,g,name,ect,iat,mapraw,retain,delays,blocked=False):
 req=[(0xc0,vec(mapraw,ect,0x45),delays[0])]
 if ect<64:req.append((0xc0,vec(0x99,0xb3,0x57),delays[1]))
 req.append((0x80,vec(0x97,0x71,iat),delays[len(req)]))
 if iat<64:req.append((0x80,vec(0x96,0x72,0xc4),delays[len(req)]))
 c=ADC(r,g,req,retain);sp=c.sp;start=0xd556 if g else 0xd542;stop=0xd6b6 if g else 0xd67c;wait=0xd5ce if g else 0xd5a8;c.jump(start)
 while (pc:=(c.pk<<16)|c.pc)!=stop:
  assert c.steps<220000,hex(pc)
  if blocked and pc==wait and c.polls and c.polls[0]==128:break
  c.step(pc)
 assert c.mem[:len(r)]==r and c.ram_word(6)==0x4ab5 and c.ccr()&0xe0==0xe0
 initial_reads=[(0,k,INITIAL[k]) for k in (7,6,5,4,2,1)]
 init={0x97b+2*g:2,0x8ff:255,0xa50+5*g:27,0xa51+5*g:27,0xa57+5*g:27,0xa58+5*g:0,0xa74+4*g:26,0x729:25,0x701:24,0x733:22,0x70b:21}
 if g:init[0x404]=26
 for off,v in init.items():assert c.ram_byte(off)==v,(name,hex(off),c.ram_byte(off),v)
 if blocked:
  assert pc==wait and c.polls==[128] and not c.ready and c.pending and c.result_reads==initial_reads and c.ram_byte(0xa80+4*g)==0
  print(f'PASS {name} bounded wait={pc:05X} polls=128 steps={c.steps}',flush=True);return c.steps,1,128,0,1
 assert c.sp==sp and c.starts==[x[0]|0x1b for x in req] and c.polls==[x[2] for x in req] and c.ready==list(range(len(req)))
 mul=r[0x7000] if g else 244;off=int.from_bytes(r[0x7001:0x7003],'big') if g else 0x15dc
 m=min(255,(mapraw*mul+off)//256);alt=(m*105+128)//256
 ec=0xb3 if ect<64 else ect;ac=0x57 if ect<64 else 0x45;air=0xc4 if iat<64 else iat;bat=0x72 if iat<64 else 0x71
 expected={0xa80+4*g:mapraw,0xa7e+4*g:m,0xa81+4*g:m,0xa7c+4*g:m,0xa82+4*g:alt,0xc:0x5a if retain else m,0xa8c+4*g:255,0xa6c+4*g:ec,0xa87+4*g:ac,0xa61+5*g:air,0xa59+5*g:bat}
 for offset,v in expected.items():assert c.ram_byte(offset)==v,(name,hex(offset),c.ram_byte(offset),v)
 if g:assert c.ram_word(0x400)==(0 if retain else int.from_bytes(r[0x43b:0x43d],'big')) and c.ram_word(0x402)==0
 idx=1;reads=initial_reads+[(1,0,mapraw),(1,1,ect)]
 if ect<64:idx+=1;reads.append((idx,1,ec))
 reads.append((idx,2,ac));idx+=1;reads.append((idx,2,iat))
 if iat<64:idx+=1;reads.append((idx,2,air))
 reads.append((idx,1,bat));assert c.result_reads==reads,(c.result_reads,reads)
 assert c.ram_word(0x1012)==(0x1800&~(0x800 if ect<64 else 0)&~(0x1000 if iat<64 else 0))
 assert c.delays==[3000]+[15000]*(int(ect<64)+int(iat<64)) and c.watch==[0x55,0xaa]*len(c.delays)
 assert c.ram_byte(0xa)==(0xa3 if retain else 0x83)
 print(f'PASS {name} ECT={ect:02X}->{ec:02X} IAT={iat:02X}->{air:02X} MAP={mapraw:02X}->{m:02X}/{alt:02X} BARO={c.ram_byte(0xc):02X} polls={c.polls} delay={c.delays} steps={c.steps} stop={pc:05X}',flush=True)
 return c.steps,len(req),sum(c.polls),len(c.ready),0
print('Python',sys.version.split()[0],flush=True)
for n,p in PINS.items():
 b=Path(__file__).with_name(n).read_bytes().replace(b'\r\n',b'\n');h=sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();assert h==p;print('pin',n,h,flush=True)
tail=sys.argv[1]=='--g-tail';args=sys.argv[2:] if tail else sys.argv[1:];items=list(ROMS.items())[-1:] if tail else list(ROMS.items());assert len(args)==len(items);total=[0]*5
cases=[('both_at',64,64,0,False,[1]*4),('ect_below',63,64,127,False,[3,2,1,4]),('iat_below',64,63,255,True,[1,3,2,1]),('both_below',63,63,200,True,[2,3,4,5]),('missing_scf',64,64,0,False,[None,1,1,1],True)]
for (name,h),path in zip(items,args):
 r=Path(path).read_bytes();assert len(r)==262144 and sha256(r).hexdigest()==h;g=name=='05032017AA'
 print('ROM',name,h,'scale',r[0x7000:0x7003].hex() if g else 'f415dc',flush=True)
 rows=[audit(r,g,*case) for case in (cases[3:] if tail else cases)]
 subtotal=[sum(row[i] for row in rows) for i in range(5)];print('ROM TOTAL',name,subtotal,flush=True);total=[a+b for a,b in zip(total,subtotal)]
print('TOTAL expected outcomes',2 if tail else 20,'[steps,requests,polls,completions,bounded_wait]',total,flush=True)
