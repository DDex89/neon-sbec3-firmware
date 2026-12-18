#!/usr/bin/env python3
"""Hash-gated native B04 sibling Reset marker and shutdown admission slices.
Actual legacy stock CPU16 instruction interpreter. No peripheral timing model.
"""
import collections,hashlib,itertools,json,pathlib,sys
if not __debug__:raise RuntimeError('Assertions required')
sys.path.insert(0,str(pathlib.Path.cwd()/'tools'))
from cpu16sim import CPU,RAM_BASE
from stock_family_c_s01_audit import until
PINS={'cpu16sim.py':'6d3b53e241085d4f686af59a06cb5a3c05315d37','cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085',
      'cpu16_isa.json':'7cc7427ae08bd042e4ec007aab8f3458257d5742','stock_family_c_s01_audit.py':'04cdabcd8b1c40b7765ace4279574729c20e5235'}
# reset, initial marker-commit, shutdown entry, admission/gate entry, return,
# post-gate admission, reference byte offset, busy flag offset
ROMS={
 '05269833AH':('D','91cb7e264c3cc657153ccab9c8137ef2ae12d96ce5dae670ed29a4a3ed6af9da',0xd132,0xd192,0xdf3e,0xdf6e,0xe10c,None,0xabd,0x945),
 '05269833AI':('E','37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd',0xd08c,0xd0ec,0xdeae,0xded0,0xdf0a,0xdedc,0xabd,0x945),
 '05293190AC':('F','f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea',0xd08c,0xd0ec,0xded0,0xdef2,0xdf2c,0xdefe,0xabd,0x945),
 '05032017AA':('G','0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4',0xd08c,0xd0ec,0xdef6,0xdf18,0xdf52,0xdf24,0xac1,0x947)}
def emit(**r):print(json.dumps(r,sort_keys=True),flush=True)
def checkpins():
    for f,want in PINS.items():
        b=pathlib.Path('tools',f).read_bytes();assert hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==want
def markers(name,image,r,mark):
    # Independent checksum oracle, derived from NvChecksum at 0xC3F0 for all four.
    offsets=list(range(0xa,0xf0))+list(range(0x100,0x2ee))
    pats={k:bytes([v])*0x1000 for k,v in [('zero',0),('ones',255),('aa',170),('55',85)]}
    pats['alternating']=bytes([0,255])*0x800
    exact=bytearray(0x1000)
    for off in offsets[:257]:exact[off]=255
    exact[offsets[257]]=1;pats['overflow-exact']=bytes(exact)
    for off in (9,10,0xef,0xf0,0xff,0x100,0x2ed,0x2ee):
        p=bytearray(0x1000);p[off]=255;pats[f'boundary-{off:03x}']=bytes(p)
    steps=0
    for label,ram in pats.items():
        total=sum(ram[o] for o in offsets);want=total&65535
        for mask in (0,*(1<<i for i in range(16))):
            c=CPU(image,ram_size=0x1000);c.mem[RAM_BASE:RAM_BASE+0x1000]=ram
            c.ram_word(6,want^mask);c.writes.clear()
            assert until(c,r,{mark})==mark
            expected=0x4ab6 if mask else 0x4ab5
            assert c.iy==expected and c.ram_word(0xc5d)==want
            assert c.ram_byte(0xa)==(0x80 if mask else ram[0xa]|2)
            assert bytes(c.mem[RAM_BASE+0xf0:RAM_BASE+0x100])==bytes(16)
            c.step(mark);assert c.ram_word(6)==expected and c.mem[:len(image)]==image
            steps+=c.steps;emit(rom=name,kind='marker',pattern=label,mask=mask,sum=total,checksum=want,marker=expected,steps=c.steps)
    return len(pats)*17,steps
def admission(name,image,entry,admit,ret,refaddr):
    steps=0;admitted=0
    for ref in (0,3,4,255):
        hist=collections.Counter();h=hashlib.sha256()
        for delay,key in itertools.product(range(256),(False,True)):
            c=CPU(image,ram_size=0x1000);c.ram_byte(0xc40,delay);c.ram_byte(refaddr,ref);c.ram_byte(0x1000,8 if key else 0)
            count=delay or (20 if ref<4 else 8)
            yes=key and count==1;want=0 if not key else delay if yes else count-1
            stop=until(c,entry,{admit,ret},limit=20)
            assert stop==(admit if yes else ret) and c.ram_byte(0xc40)==want
            assert c.mem[:len(image)]==image
            steps+=c.steps;admitted+=yes;hist[c.steps]+=1
            h.update(f'{delay},{ref},{int(key)},{stop},{want},{c.steps}\n'.encode())
        emit(rom=name,kind='admission-ref',ref=ref,cases=512,admitted=1,step_hist=dict(hist),row_sha256=h.hexdigest())
    return 2048,steps,admitted
def gate(name,image,entry,gatepc,post,refaddr,busyaddr):
    if post is None:return 0,0
    n=steps=0
    # Begin at actual native CheckPowerDown entry, never jump into gate.
    for negative,busy in itertools.product((False,True),repeat=2):
        for release in ((0,1,2,8,32) if negative and busy else (0,)):
            c=CPU(image,ram_size=0x1000);c.ram_byte(0xc40,1);c.ram_byte(refaddr,5);c.ram_byte(0x1000,8)
            c.ram_word(0x7c1c,0x8000 if negative else 0);c.ram_byte(busyaddr,0x80 if busy else 0)
            assert until(c,entry,{gatepc},limit=20)==gatepc
            visits=0;start=c.steps
            while True:
                p=c.pk*65536+c.pc
                if p==post:break
                if p==gatepc:
                    visits+=1
                    if negative and busy and release and visits==release+1:
                        c.ram_byte(busyaddr,0)
                    if negative and busy and release==0 and visits==33:break
                assert c.steps-start<300
                c.step(p)
            blocked=negative and busy and release==0
            assert p==(gatepc if blocked else post)
            assert visits==(33 if blocked else release+1 if negative and busy else 1)
            assert c.ram_byte(0xc40)==1 and c.mem[:len(image)]==image
            n+=1;steps+=c.steps
            emit(rom=name,kind='gate',negative=negative,busy=busy,release_after_polls=release,visits=visits,blocked=blocked,endpoint=p,steps=c.steps)
    return n,steps
def main():
    checkpins()
    for name,(family,h,r,m,e,a,t,post,ref,busy) in ROMS.items():
        image=pathlib.Path('build',name+'.bin').read_bytes()
        assert len(image)==262144 and hashlib.sha256(image).hexdigest()==h
        assert int.from_bytes(image[2:4],'big')==r
        nm,ms=markers(name,image,r,m);na,ast,admitted=admission(name,image,e,a,t,ref);ng,gs=gate(name,image,e,a,post,ref,busy)
        assert nm==238 and na==2048 and admitted==4 and ng==(8 if post else 0)
        emit(rom=name,family=family,kind='summary',status='SCOPED_PASS',marker_cases=nm,admission_cases=na,gate_cases=ng,admitted=admitted,
             native_steps=ms+ast+gs,reset=r,commit=m,shutdown=e,admission=a,return_pc=t,post_gate=post,ref_offset=ref,busy_offset=busy)
if __name__=='__main__':main()
