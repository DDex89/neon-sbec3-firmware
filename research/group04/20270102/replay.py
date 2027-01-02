import sys,hashlib,struct,itertools,json,pathlib
if not __debug__:raise RuntimeError()
root=pathlib.Path(sys.argv[1]);sys.path.insert(0,str(root/'core'))
import cpu16sim as sim
im=pathlib.Path(sys.argv[2]).read_bytes()
assert hashlib.sha256(im).hexdigest()=='0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4' and im[0x16a8]==0
decode=sim.decode;cache={}
def cached(m,p):
 assert 0x314ba<=p<0x31714
 if p not in cache:cache[p]=decode(m,p)
 return cache[p]
sim.decode=cached
c=sim.CPU(im);r=memoryview(c.mem)[0xf8000:0xf9000];empty=bytes(4096)
for s,p in [(23,0x316ee),(16,0x31586),(13,0x314ba),(130,0x314ba)]:
 cases=itertools.product([0,1,59,60,254,255,256,15359,15360,65535],[0,1,127,254,255],[0,128],[0,1,127,255],[0,1]) if s==130 else ((x,17,0,0,0) for x in range(256 if s==23 else 65536))
 log=hashlib.sha256();steps=0
 for i,(x,a,f,t,g) in enumerate(cases,1):
  c.reset_regs();r[:]=empty;c.yk=15;c.iy=0x89a4
  r[0x9a6:0x9a8]=(x<<8 if s==23 else x).to_bytes(2,'big')
  r[0x385]=a;r[0xa0b]=f;r[0x812]=t;r[0x770]=g;r[0x17c]=99 if s==130 else 9
  r[0x50d]=r[0x9bd]=255;sp=c.sp;n=c.call(p,100);steps+=n
  assert c.sp==sp
  if s in (13,130):
   assert c.rw(0xf89c3)==min(255,x//60)*256+x%60 and r[0x17b]==min(255,x)
   assert r[0x385]==(a if f else min(255,x+a)) and r[0xa0b]==128 and r[0x770]==g and r[0x17c]==(99 if s==130 else 9)
  elif s==16:assert r[0xa20]==((x+2)//4)%256 and r[0xa21]==2
  else:assert r[0x9c1]==(115*x//256-10)%256 and r[0xa00]==x
  if s!=23:assert r[0x50d]==253 and not r[0x9bd]
  log.update(r[:0xb00])
 assert c.mem[:len(im)]==im
 print(s,i,steps,log.hexdigest(),flush=True)
