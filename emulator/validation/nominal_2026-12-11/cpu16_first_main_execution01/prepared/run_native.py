"""Native synthetic CPU-only Main fixture on exact historical core."""
import argparse,json,sys,tempfile,subprocess
from pathlib import Path
from startup_runner import REV,PINS,sha,blob,require
from reset_handler import FIXTURES
from main_execution import scenario

def run(repo,report):
    require(__debug__,'assertions disabled')
    report.mkdir(parents=True,exist_ok=True)
    require(not (report/'native.json').exists(),'refuse to overwrite report')
    root=Path(__file__).resolve().parent
    manifest=json.loads((root/'manifest.json').read_text())
    for name,pin in manifest['dependencies'].items(): require(sha((root/name).read_bytes())==pin,'dependency mismatch '+name)
    inputs={};cases=[]
    with tempfile.TemporaryDirectory(prefix='cpu16_main_exact_') as tmp:
        src=Path(tmp)
        for name,pin in PINS.items():
            b=subprocess.check_output(['git','-C',str(repo),'show',f'{REV}:tools/{name}'])
            require(blob(b)==pin,'core mismatch '+name)
            (src/name).write_bytes(b);inputs[name]={'gitBlob':pin,'sha256':sha(b)}
        sys.path.insert(0,str(src))
        from cpu16sim import CPU
        from cpu16frames import RawFrameCPU
        for name in ('cpu16sim','cpu16frames','cpu16'):
            require(Path(sys.modules[name].__file__).resolve().parent==src.resolve(),'unpinned import')
        for cls in (CPU,RawFrameCPU):
            for f in FIXTURES:
                for kind in ('warm','power_on'):
                    for flags in (0,0x7f00):
                        row=scenario(cls,f,kind,flags);cases.append(row)
                        print('PASS',cls.__name__,hex(f.entry),kind,hex(flags),row['mainSteps'],flush=True)
    require(len(cases)==32 and sum(x['mainSteps'] for x in cases)==512 and sum(x['startupSteps'] for x in cases)==192,'coverage')
    result=dict(id=manifest['id'],status='PASS',revision=REV,inputs=inputs,dependencies=manifest['dependencies'],runnerSha256=sha(Path(__file__).read_bytes()),python=sys.version,cases=cases,mainCases=32,mainLoops=128,mainSteps=512,startupSupportingSteps=192,newISAForms=0,nominalClt=None,observedClt=None,physicalClt=None,scope='synthetic flat-RAM CPU-only Main, no peripherals or stock firmware')
    (report/'native.json').write_text(json.dumps(result,indent=2)+'\n')
    print('FIRST MAIN PASS 32 cases 128 loops 512 main steps; 192 supporting startup steps')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--firmware-repo',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args();run(a.firmware_repo,a.report)
