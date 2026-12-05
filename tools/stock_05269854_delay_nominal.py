"""Nominal isolated delay routine verification in the software interpreter."""
import hashlib,json
from cpu16sim import CPU
from cpu16frames import RawFrameCPU
fragment=bytes.fromhex('340137b500042779b31037300001b31037300001b2f03724370b354027f727b6354027f7274c354027f7')
entry=0xe75e
image=bytes(entry)+fragment
out={'fragment_sha256':hashlib.sha256(fragment).hexdigest(),'results':{}}
inputs=list(range(5,513))+[1000,2000,3000,5000,10000]
for cls in (CPU,RawFrameCPU):
 c=cls(image); n=0; instructions=0; counts=[]; short=0; long=0
 for value in inputs:
  for d in [0,1,0x1234,0x8000,0xffff]:
   c.reset_regs();c.e=value;c.d=d
   c.ix=0x1234;c.iy=0x4321
   before=(c.d,c.ix,c.iy,c.iz,c.k(),c.sp,c.sk)
   steps=c.call(entry,max_steps=30000)
   assert (c.d,c.ix,c.iy,c.iz,c.k(),c.sp,c.sk)==before,(cls.__name__,value,d,'registers')
   assert c.e==0,(cls.__name__,value,d,c.e)
   rem=value-4
   expect=9+4*(rem//2) if rem%2 else 8+4*(rem//2)
   assert steps==expect,(cls.__name__,value,d,steps,expect)
   n+=1;instructions+=steps;counts.append(steps)
   short+=bool(rem%2);long+=not bool(rem%2)
 out['results'][cls.__name__]={'calls':n,'instructions':instructions,'min_steps':min(counts),'max_steps':max(counts),'odd_path':short,'even_path':long}
print(json.dumps(out,indent=2))
