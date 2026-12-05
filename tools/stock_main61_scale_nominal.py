#!/usr/bin/env python3
"""Nominal byte sensor scaling only. No scheduler, peripheral, or hardware tests."""
from pathlib import Path
import hashlib, re, sys
if len(sys.argv) != 4 or not __debug__:
    raise SystemExit('usage: python stock_main61_scale_nominal.py SOURCE_ROOT ROM_DIR MANIFEST (without -O)')
root, roms, manifest = map(Path, sys.argv[1:]); sys.path.insert(0, str((root/'tools').resolve()))
from cpu16sim import CPU
from cpu16frames import RawFrameCPU
from cpu16 import decode
refs = {'04887050':'04887050','04887051':'04887050','05293013AC':'05293013AC','05293014AC':'05293013AC','05269854':'05269854','05007038':'05007038','05293148AA':'05007038','05269833AH':'05269833AH','05269833AI':'05269833AI','05269834AJ':'05269833AI','05293190AC':'05293190AC','05032017AA':'05032017AA'}
sha = dict(re.findall(r'`(\w+\.bin)`\s*\|[^|]+\|\s*`([a-f0-9]{64})`', manifest.read_text()))
images = {v:(roms/(v+'.bin')).read_bytes() for v in refs}
for v, im in images.items(): assert hashlib.sha256(im).hexdigest() == sha[v+'.bin'], v
for name in ('cpu16.py','cpu16sim.py','cpu16frames.py','cpu16_isa.json'):
    b=(root/'tools'/name).read_bytes().replace(b'\r\n',b'\n'); print(name,hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def body(im, a):
    start=a; mn=[]
    while len(mn)<8:
        ins=decode(im,a); mn.append(ins.mn); a+=ins.size
        if ins.mn=='RTS': return im[start:a],mn
    raise AssertionError('unexpected routine shape')
totals={'RawScaleF4':0,'RawScale69':0}; saturations=0
for v, ref in refs.items():
    im=images[v]; labels={}
    for path in (root/'src'/ref).glob('bank*.asm'):
        labels.update({k:int(a,16) for k,a in re.findall(r'^; (RawScaleF4|RawScale69) \(\$([0-9A-Fa-f]+)\)',path.read_text(),re.M)})
    g=v=='05032017AA'; k=im[0x7000] if g else 244; offset=int.from_bytes(im[0x7001:0x7003],'big') if g else 5596
    for name in (('RawScaleF4','RawScale69') if len(im)==262144 else ('RawScaleF4',)):
        addr=labels[name]; raw,mn=body(im,addr)
        assert raw==body(images[ref],addr)[0]
        expected_shape=['LDAB','MUL','ADDD','BCC','LDD' if g else 'LDAA','RTS'] if name=='RawScaleF4' else ['LDAB','MUL','ADCA','RTS']
        assert mn==expected_shape,(v,name,mn)
        traces=[]; calls=0; sat=0; lengths=set()
        for cls in (CPU,RawFrameCPU):
            cpu=cls(im,0x800 if len(im)==131072 else 0x1000); trace=hashlib.sha256(); outputs=[]
            for x in range(256):
                for b in (0,255):
                    cpu.reset_regs(); cpu.a=x; cpu.b=b; before=(cpu.sp,cpu.sk,cpu.e,cpu.ix,cpu.iy,cpu.iz,cpu.k())
                    if name=='RawScaleF4':
                        full=x*k+offset; expected=(min(65535,full) if g else ((0xff00|(full&255)) if full>65535 else full)); high=min(255,full//256); sat+=full>65535
                    else:
                        full=x*105; high=(full+128)//256; expected=(high<<8)|(full&255)
                    steps=cpu.call(addr,max_steps=16)
                    assert cpu.d==expected and cpu.a==high,(v,name,x,b,cpu.d,expected)
                    assert before==(cpu.sp,cpu.sk,cpu.e,cpu.ix,cpu.iy,cpu.iz,cpu.k())
                    lengths.add(steps); trace.update(cpu.d.to_bytes(2,'big')); outputs.append(cpu.a); calls+=1
            assert all(a<=b for a,b in zip(outputs,outputs[1:])); assert bytes(cpu.mem[:len(im)])==im
            traces.append(trace.hexdigest())
        assert traces[0]==traces[1]; totals[name]+=calls; saturations+=sat
        print(v,name,'PASS',calls,'saturation calls',sat,'instructions',sorted(lengths),'trace',traces[0],flush=True)
print('TOTAL',totals,'calls',sum(totals.values()),'saturation calls',saturations)
