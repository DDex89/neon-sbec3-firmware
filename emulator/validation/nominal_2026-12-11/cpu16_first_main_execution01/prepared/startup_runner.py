"""Qualification of a bounded synthetic startup to a marker, exact Q01 core."""
import argparse,hashlib,json,subprocess,sys,tempfile
from pathlib import Path
from cpu16_reset_ingress import reset_ingress
from cpu16_reset_contract import reset_reference, KnownCCR
from reset_handler import FIXTURES, address, expected_trace, run_to_marker
REV='afa7bdb4043e2b3341a329a5c1bcca48dba3304e'
PINS={'cpu16sim.py':'f5c4cfb51094d65720a95ce361888025dac3b65c','cpu16frames.py':'eb61ab99665496de6c06d94efd42b32c1cb49e58','cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085','cpu16_isa.json':'63f0b9ba88564ec65ea8768e58d8545180a14047'}
DEPENDENCIES={'cpu16_reset_contract.py':'05ca7a3d78b25fa2956bb2d457b3fd5e82876b41f406d938c643878fd29c5e39','cpu16_reset_ingress.py':'092334c8edb944d7c4f63624508f94f3d6e847c597e31c2c2a244364fb9fbed1'}
def sha(b): return hashlib.sha256(b).hexdigest()
def blob(b): return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
def require(ok,detail):
    if not ok: raise AssertionError(detail)

def scenario(cls, f, kind, flags):
    vector=f.vector()
    cpu=cls(vector)
    cpu.set_ccr(flags|5)
    cpu.d,cpu.e,cpu.ix=0xaaaa,0xbbbb,0xcccc
    cpu.iy,cpu.am,cpu.hr,cpu.ir=0xdddd,0x12345,0x2345,0x3456
    cpu.suspended='WAI'; cpu.steps=12
    code=b''.join(raw for _,raw in f.instructions())
    cpu.mem[f.entry:f.entry+len(code)]=code
    # The marker is a real NOP but is not executed.
    cpu.mem[f.main:f.main+2]=bytes.fromhex('274c')
    cpu.mem[f.scratch-1:f.scratch+3]=bytes.fromhex('a5dead5a')
    for sp in (f.initial_sp,f.final_sp):
        a=(f.sk<<16)|sp
        cpu.mem[a-4:a+4]=b'\x93'*8
    before=bytes(cpu.mem)
    preserved={r:getattr(cpu,r) for r in ('iy','am','hr','ir','xmsk','ymsk','sl')}
    kw={'prior_known_mask':0xffff} if kind=='warm' else {'unknown_ccr':flags}
    prior=KnownCCR(cpu.ccr(),0xffff) if kind=='warm' else None
    want=reset_reference(vector,kind=kind,bkpt=(1,1),previous_ccr=prior)
    got=reset_ingress(cpu,kind=kind,bkpt=(1,1),**kw)
    require(got.first_fetch==want.first_fetch==f.entry and got.ccr_known_mask==want.ccr.known_mask,'ingress receipt')
    require(cpu.ccr()&want.ccr.known_mask==want.ccr.value and cpu.steps==0 and cpu.reads==set(range(8)) and not cpu.writes,'ingress state')
    require((cpu.zk,cpu.sk,cpu.pk,cpu.iz,cpu.sp,cpu.xk,cpu.yk,cpu.ek)==(f.zk,f.sk,f.entry>>16,f.iz,f.initial_sp,0,0,0),'vector registers')
    require(not cpu.bdm_enabled and cpu.suspended is None and cpu._lpstop_ip is None,'lifecycle')
    require(cpu.ccr()==(0x80e0 | (flags&0x7f00) | (f.entry>>16)),'concrete ingress CCR')
    expected=expected_trace(f,0x80e0 | (flags&0x7f00) | (f.entry>>16)); trace=[]
    wanted=bytearray(before)
    def observe(i,pc,c):
        require(i<len(expected),'extra step')
        row={'opcode':c.ins.key,'pc':pc,'nextPc':address(c),'ccr':c.ccr(),'writes':sorted(c.writes),'reads':sorted(c.reads)}
        require(row==expected[i],('trace',i,row,expected[i]))
        require(c.steps==i+1,'retirement count')
        require(c.d==f.d,'D')
        require(c.e==(f.e if i>=2 else 0xbbbb),'E')
        require(c.ix==(f.x if i>=3 else 0xcccc),'X')
        require(c.sp==(f.final_sp if i>=4 else f.initial_sp),'SP')
        require((c.zk,c.sk,c.iz,c.xk,c.yk,c.ek)==(f.zk,f.sk,f.iz,0,0,0),'K/IZ preservation')
        require(all(getattr(c,r)==v for r,v in preserved.items()),'untouched registers')
        if i==1: wanted[f.scratch:f.scratch+2]=f.d.to_bytes(2,'big')
        require(c.mem==wanted,'unexpected memory change after step')
        trace.append(row)
    n=run_to_marker(cpu,marker=f.main,max_steps=6,observe=observe)
    require(n==cpu.steps==6 and address(cpu)==f.main and len(trace)==6,'marker')
    wanted=bytearray(before); wanted[f.scratch:f.scratch+2]=f.d.to_bytes(2,'big')
    require(cpu.mem==wanted,'unexpected memory change or return frame')
    return {'cpu':cls.__name__,'kind':kind,'flags':flags,'vector':vector.hex(),'entry':f.entry,'mainMarker':f.main,'initialKnownMask':got.ccr_known_mask,'fixtureSha256':sha(before),'steps':n,'trace':trace,'status':'PASS'}

def run(repo,report):
    require(__debug__,'assertions disabled')
    report.mkdir(parents=True,exist_ok=True)
    require(not (report/'native.json').exists(),'refuse to overwrite report')
    root=Path(__file__).resolve().parent
    for name,pin in DEPENDENCIES.items(): require(sha((root/name).read_bytes())==pin,'dependency mismatch '+name)
    inputs={}; cases=[]
    with tempfile.TemporaryDirectory(prefix='cpu16_start_exact_') as tmp:
        source=Path(tmp)
        for name,pin in PINS.items():
            b=subprocess.check_output(['git','-C',str(repo),'show',f'{REV}:tools/{name}'])
            require(blob(b)==pin,'core mismatch '+name)
            (source/name).write_bytes(b); inputs[name]={'gitBlob':pin,'sha256':sha(b)}
        sys.path.insert(0,str(source))
        from cpu16sim import CPU
        from cpu16frames import RawFrameCPU
        for name in ('cpu16sim','cpu16frames','cpu16'):
            require(Path(sys.modules[name].__file__).resolve().parent==source.resolve(),'unpinned import '+name)
        for cls in (CPU,RawFrameCPU):
            for f in FIXTURES:
                for kind in ('warm','power_on'):
                    for flags in (0,0x7f00):
                        cases.append(scenario(cls,f,kind,flags))
                        print('PASS',cls.__name__,hex(f.entry),kind,hex(flags),flush=True)
    require(len(cases)==32 and sum(x['steps'] for x in cases)==192,'coverage')
    result={'id':'CPU16-G05-RESET-HANDLER-01-20261211','status':'PASS','revision':REV,'inputs':inputs,'dependencies':DEPENDENCIES,'runnerSha256':sha(Path(__file__).read_bytes()),'fixtureSha256':sha((root/'reset_handler.py').read_bytes()),'python':sys.version,'cases':cases,'resetCases':32,'instructionSteps':192,'newISAForms':0,'nominalClt':None,'observedClt':None,'physicalClt':None,'scope':'synthetic reset to marker, marker unexecuted; no stock Main or physical reset'}
    (report/'native.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print('RESET HANDLER PASS 32 scenarios 192 steps')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--firmware-repo',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args();run(a.firmware_repo,a.report)
