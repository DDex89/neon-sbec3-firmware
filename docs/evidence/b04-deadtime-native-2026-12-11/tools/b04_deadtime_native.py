"""Offline nominal arithmetic qualification; no ECU or peripheral I/O."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

PINS = {'cpu16sim.py':'6d3b53e241085d4f686af59a06cb5a3c05315d37',
        'cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085',
        'cpu16_isa.json':'7cc7427ae08bd042e4ec007aab8f3458257d5742'}
ROMS = {
    '91cb7e264c3cc657153ccab9c8137ef2ae12d96ce5dae670ed29a4a3ed6af9da': ('AH',0xaea,0xa51),
    '37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd': ('AI',0xaea,0xa51),
    '936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3': ('AJ',0xaea,0xa51),
    'f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea': ('F',0xb76,0xa51),
    '0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4': ('G',0xb74,0xa56),
}
B=0xf8000; END=B+4096
ENTRY=0x1001c; STOP=0x10036; LOOKUP=0xc08e; LOOKUP_END=0xc1a8
LOOKUP_HASH='bdc350aae931e546593b2a83d0654b384ad3eeb404e82feee4497be4772b6f9a'
def digest(raw):return hashlib.sha256(raw).hexdigest()
def check(ok,info):
    if not ok:raise AssertionError(info)
def expected(points,x):
    if x<=points[0][0]:return points[0][1]
    if x>=points[-1][0]:return points[-1][1]
    for (a,b),(c,d) in zip(points,points[1:]):
        if a<=x<=c:return b-(x-a)*(b-d)//(c-a)
    raise AssertionError(x)
def preflight(paths):
    images={}; reference=None
    for p in paths:
        r=Path(p).read_bytes(); h=digest(r)
        if h not in ROMS:continue
        n,t,v=ROMS[h];check(len(r)==262144,('size',n));check(n not in images,('duplicate ROM',n))
        routine=r[ENTRY:STOP];check(routine[2:4]==v.to_bytes(2,'big') and routine[6:8]==t.to_bytes(2,'big'),('operands',n))
        masked=routine[:2]+b'\0\0'+routine[4:6]+b'\0\0'+routine[8:]
        if reference is None:reference=masked
        check(masked==reference,('routine shape',n));check(digest(r[LOOKUP:LOOKUP_END])==LOOKUP_HASH,('lookup identity',n))
        data=r[t:t+12];check(data[:2]==b'\x05\x80',('table header',n));points=list(zip(data[2::2],data[3::2]))
        check(all(a<c and b>=d for (a,b),(c,d) in zip(points,points[1:])),('table order',n))
        values=[expected(points,x)*8 for x in range(256)]
        print('ROM_PREFLIGHT',json.dumps(dict(rom=n,sha256=h,bytes=len(r),routine_sha256=digest(routine),table_sha256=digest(data),lookup_sha256=LOOKUP_HASH,points=points,min=min(values),max=max(values))),flush=True)
        images[n]=(r,points,v)
    check(set(images)=={'AH','AI','AJ','F','G'},('missing ROM',sorted(set(['AH','AI','AJ','F','G'])-set(images))))
    return images

def main():
    p=argparse.ArgumentParser();p.add_argument('--core',type=Path);p.add_argument('--preflight',action='store_true');p.add_argument('roms',nargs='+',type=Path);a=p.parse_args()
    print('Python',sys.version.split()[0],flush=True);images=preflight(a.roms)
    if a.preflight:print('PREFLIGHT PASS 5/5; NATIVE NOT RUN',flush=True);return
    check(a.core is not None,'--core directory is required')
    for n,h in PINS.items():
        b=(a.core/n).read_bytes(); b=b.replace(b'\r\n',b'\n');actual=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
        check(actual==h,('core pin',n,actual));print('CORE PIN',n,actual,flush=True)
    sys.path.insert(0,str(a.core.resolve()))
    from cpu16sim import CPU
    class Bench(CPU):
        def rb(self,a):
            a&=0xfffff;check(a<self.rom_size or B<=a<END,('read guard',hex(a)));return super().rb(a)
        def wb(self,a,v):
            a&=0xfffff;check(B<=a<END,('write guard',hex(a)));return super().wb(a,v)
    total_cases=total_steps=0
    for n,(r,points,v) in sorted(images.items()):
        c=Bench(r);count=steps=0;out=hashlib.sha256()
        for seed in (0,0x55,0xaa,0xff):
            for x in range(256):
                c.reset_regs();c.mem[B:END]=bytes([seed])*4096;c.ram_byte(v,x)
                exp=bytearray(c.mem[B:END]); y=expected(points,x); word=y*8
                exp[0xc5d]=y;exp[0x80a:0x80c]=word.to_bytes(2,'big')
                sp=c.sp;retired=c.call(ENTRY,max_steps=500)
                check(c.mem[B:END-32]==exp[:-32],('RAM',n,seed,x,[(hex(i),a,b) for i,(a,b) in enumerate(zip(c.mem[B:END-32],exp[:-32])) if a!=b][:10]))
                check(c.sp==sp and c.ccr()&0xe0==0xe0 and c.d==word,('register/stack',n,seed,x))
                check(c.mem[:len(r)]==r,('FLASH',n,seed,x))
                count+=1;steps+=retired;out.update(bytes([seed,x,y])+word.to_bytes(2,'big'))
                print('PASS',n,seed,x,word,retired,flush=True)
        print('ROM TOTAL',n,count,steps,out.hexdigest(),flush=True);total_cases+=count;total_steps+=steps
    print('TOTAL',total_cases,total_steps,flush=True);print('EXIT=0',flush=True)
if __name__=='__main__':main()
