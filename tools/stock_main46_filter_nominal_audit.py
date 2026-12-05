#!/usr/bin/env python3
"""Replacement nominal temperature-dependent filter test; not original MAIN-43.
Read-only stock images, supplied ordinary measurement states; no timing/IRQ model.
"""
from pathlib import Path
import itertools, hashlib, re, sys
if len(sys.argv)!=3 or not __debug__: raise SystemExit('usage: python runner SOURCE_ROOT ROM_DIR (without -O)')
root,roms=map(Path,sys.argv[1:]);sys.path.insert(0,str((root/'tools').resolve()))
from cpu16sim import CPU
from cpu16frames import RawFrameCPU
from cpu16 import decode
refs={'04887050':'04887050','04887051':'04887050','05293013AC':'05293013AC','05293014AC':'05293013AC','05269854':'05269854','05007038':'05007038','05293148AA':'05007038','05269833AH':'05269833AH','05269833AI':'05269833AI','05269834AJ':'05269833AI','05293190AC':'05293190AC','05032017AA':'05032017AA'}
for name in ('cpu16.py','cpu16sim.py','cpu16frames.py','cpu16_isa.json'):
 b=(root/'tools'/name).read_bytes().replace(b'\r\n',b'\n');print(name,hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),flush=True)
def body(im,a):
 start=a
 while a<start+4096:
  i=decode(im,a);a+=i.size
  if i.mn=='RTS':return im[start:a]
 raise AssertionError('no return')
def lookup(im,a,x):
 n,flag=im[a:a+2];assert flag in (0x80,0x40),(a,flag)
 pts=list(zip(im[a+2:a+2+2*n:2],im[a+3:a+2+2*n:2]));assert pts and all(p[0]<q[0] for p,q in zip(pts,pts[1:]))
 if x<=pts[0][0]:return pts[0][1]
 if x>=pts[-1][0]:return pts[-1][1]
 for (l,y),(r,z) in zip(pts,pts[1:]):
  if l<=x<=r:
   if x==l:return y
   if x==r:return z
   if flag==0x40:y,z=y or 256,z or 256
   d=abs(z-y)*(x-l)//(r-l)
   return (y+(d if z>=y else -d))&255
 raise AssertionError(x)
def filt(w,t,c):return t*256 if c==0 else w+(t-(w>>8))*c
alliso=allseq=0
for v,ref in refs.items():
 im=(roms/(v+'.bin')).read_bytes();src=root/'src'/ref
 eq={k:int(s,16) for k,s in re.findall(r'^([\w]+)\s+equ\s+\$([A-Fa-f0-9]+)',(src/'00_equates.asm').read_text(),re.M|re.I)}
 asm='\n'.join(p.read_text() for p in src.glob('bank*.asm'));labels={k:int(s,16) for k,s in re.findall(r'^; (\w+) \(\$([A-Fa-f0-9]+)\)',asm,re.M)}
 if ref=='05269854':eq.update(MapLast=0x329,MapFilterCoef=0x32c,ThrottleLast=0x32d,Throttle=0x32f,TpsFilterCoef=0x330,StartCoolantTemp=0x331,CoolantTemp=0x333,MapTps805=0x577)
 temp='StartCoolantTemp2' if ref=='05007038' else 'StartCoolantTemp'
 start=asm.index('\nMapTpsFilters:');section=asm[start:asm.index('\n        RTS',start)];tabnames=re.findall(r'LDX\s+#(\w+)\s*\n',section);tabnames=[t for t in tabnames if not t.startswith('$')];extra=len(tabnames)==5;assert len(tabnames) in (4,5),(ref,tabnames)
 tabs=[labels[t] for t in tabnames]
 if v!=ref:
  orig=(roms/(ref+'.bin')).read_bytes()
  for lab in ('MapTpsFilters','FilterWord','Lookup2D'):assert body(im,labels[lab])==body(orig,labels[lab]),(v,lab)
 def run_case(cpu,state,m,t,c,p,mode):
  mw,tw,hw,mc,tc,hc,count=state
  cpu.ram_byte(eq['Map'],m);cpu.ram_byte(eq['Throttle'],t);cpu.ram_byte(eq['CoolantTemp'],c)
  if extra:cpu.ram_byte(eq['PurgeLoad'],p)
  if mode==0:
   h=hw>>8
   if mw>>8!=m:
    if mw>>8<m:
     mc=lookup(im,tabs[0],h)
     if extra and p:mc=max(1,mc-lookup(im,tabs[1],p))
    else:mc=lookup(im,tabs[1+extra],h);mw=filt(mw,m,mc)
   if tw>>8!=t:
    if tw>>8<t:tc=lookup(im,tabs[2+extra],h)
    else:tc=lookup(im,tabs[3+extra],h);tw=filt(tw,t,tc)
   count=0 if count==128 else (count+1)&255
   if count==0 and hw>>8!=c:hw=filt(hw,c,hc)
  else:
   if mw>>8<m:mw=filt(mw,m,mc)
   if tw>>8<t:tw=filt(tw,t,tc)
  cpu.reset_regs();cpu.a=mode;sp=cpu.sp;steps=cpu.call(labels['MapTpsFilters'],max_steps=1000)
  want=(mw,tw,hw,mc,tc,hc,count)
  got=tuple(cpu.ram_word(eq[k]) for k in ('MapLast','ThrottleLast',temp))+tuple(cpu.ram_byte(eq[k]) for k in ('MapFilterCoef','TpsFilterCoef'))+(cpu.ram_byte(eq[temp]+3),cpu.ram_byte(eq['MapTps805']))
  assert got==want,(v,mode,m,t,c,p,state,got,want)
  assert cpu.sp==sp and tuple(cpu.ram_byte(eq[k]) for k in ('Map','Throttle','CoolantTemp'))==(m,t,c)
  return want,steps
 def initialize(cpu,h,count):
  state=(100*256+17,100*256+203,h*256+91,37,129,19,count)
  for k,w in zip(('MapLast','ThrottleLast',temp),state[:3]):cpu.ram_word(eq[k],w)
  for k,w in zip(('MapFilterCoef','TpsFilterCoef'),state[3:5]):cpu.ram_byte(eq[k],w)
  cpu.ram_byte(eq[temp]+3,state[5]);cpu.ram_byte(eq['MapTps805'],count)
  return state
 traces=[];ni=ns=0;maxsteps=0
 for cls in (CPU,RawFrameCPU):
  cpu=cls(im,0x800 if len(im)==0x20000 else 0x1000);trace=hashlib.sha256()
  for h,m,t,mode,count,p in itertools.product((50,100,145,190,230),(70,100,150),(80,100,160),(0,1),(0,128),(0,100) if extra else (0,)):
   state=initialize(cpu,h,count);state,steps=run_case(cpu,state,m,t,180,p,mode);maxsteps=max(maxsteps,steps);ni+=1
   trace.update(b''.join(w.to_bytes(2,'big') for w in state))
  for h in (80,140,210):
   state=initialize(cpu,h,0)
   for i in range(260):
    m=70+(i*13)%101;t=60+(i*19)%121;c=100+(i*7)%121;p=(i%2)*100 if extra else 0
    for mode in (0,1):
     state,steps=run_case(cpu,state,m,t,c,p,mode);maxsteps=max(maxsteps,steps);ns+=1;trace.update(b''.join(w.to_bytes(2,'big') for w in state))
  assert bytes(cpu.mem[:len(im)])==im;traces.append(trace.hexdigest())
 assert traces[0]==traces[1];print(v,'PASS',ni,'isolated',ns,'sequential','max instructions',maxsteps,'trace',traces[0],flush=True);alliso+=ni;allseq+=ns
print('TOTAL',alliso,allseq,alliso+allseq,flush=True)
