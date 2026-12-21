"""Binary-exact replay of the scoped synthetic numeric arithmetic suite."""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

PINS = (
    ('s','afa7bdb4043e2b3341a329a5c1bcca48dba3304e','f5c4cfb51094d65720a95ce361888025dac3b65c','source/cpu16sim.py'),
    ('s','afa7bdb4043e2b3341a329a5c1bcca48dba3304e','eb61ab99665496de6c06d94efd42b32c1cb49e58','source/cpu16frames.py'),
    ('s','afa7bdb4043e2b3341a329a5c1bcca48dba3304e','9da4a5068bda97cd35f7b0f7556c166edeee2085','source/cpu16.py'),
    ('s','afa7bdb4043e2b3341a329a5c1bcca48dba3304e','63f0b9ba88564ec65ea8768e58d8545180a14047','source/cpu16_isa.json'),
    ('s','6f97cc22f0b00ac8c9cd21c15f5dfc1bd760270f','5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14','reference.json'),
    ('b','f3a6bb5b35557182c15a2da735d9dd6bbf085489','6026464906b99af6c99742e3bafe23f0bf87aa55','cpu16_nominal_completion.py'),
    ('b','841bb9aa13df4dfd4fa571197e5961f80c818f3c','9ee410cb3f5fa0827d46851cecfa4006a781af6d','numeric.py'),
    ('b','b380581b434eb24f6cc5a66b49d962d91b63e6e1','91ea6999c119348e4648e6aefb936b2964d8c565','aggregate.mjs'),
    ('b','3f135270c55510a32a3d69b7496f0a0a6d96fbf9','11a3d78193fef35eeb4af7c1b2ad0fe82f076731','baseline.json'),
)
def require(ok, message):
    if not ok: raise RuntimeError(message)

def blob(data):
    return hashlib.sha1(('blob '+str(len(data))+'\0').encode()+data).hexdigest()

def execute(tag, argv, report):
    p = subprocess.run(argv, capture_output=True)
    (report/(tag+'.stdout.json')).write_bytes(p.stdout)
    (report/(tag+'.stderr.log')).write_bytes(p.stderr)
    with (report/'exit_codes.txt').open('a',encoding='utf-8') as f: print(tag,p.returncode,file=f)
    require(p.returncode==0,tag+' failed')
    return json.loads(p.stdout)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sbec3',required=True,type=Path)
    p.add_argument('--bench',required=True,type=Path)
    p.add_argument('--report',required=True,type=Path)
    a=p.parse_args()
    report=a.report.resolve()
    report.mkdir(parents=True,exist_ok=True)
    root=report.parent/'exact'
    repos={'s':a.sbec3.resolve(),'b':a.bench.resolve()}
    for repo,commit,pin,name in PINS:
        g=['git','-C',str(repos[repo])]
        if subprocess.run(g+['cat-file','-e',pin],capture_output=True).returncode:
            subprocess.run(g+['fetch','origin',commit],check=True)
        data=subprocess.check_output(g+['cat-file','blob',pin])
        require(blob(data)==pin,'identity: '+name)
        dst=root/name
        dst.parent.mkdir(parents=True,exist_ok=True)
        dst.write_bytes(data)
        print('VERIFIED',name,pin,flush=True)
    raw=execute('numeric',[sys.executable,str(root/'numeric.py'),'--source',str(root/'source'),'--reference',str(root/'reference.json')],report)
    require((raw['status'],raw['forms'],raw['instructionSteps'],raw['nominalClt'])==('PASS',8,180608,1468992),'numeric result')
    base=json.loads((root/'baseline.json').read_bytes())
    admission=dict(referenceId=PINS[4][2],runnerBlob=PINS[6][2],collectorBlob=PINS[5][2],runId='numeric-arithmetic-20261207',evidenceId='sha256:'+hashlib.sha256((report/'numeric.stdout.json').read_bytes()).hexdigest(),exitCode=0)
    (report/'admission.json').write_text(json.dumps(admission),encoding='utf-8')
    normalized=execute('normalize',['node',str(root/'aggregate.mjs'),'--completed-report',str(root/'reference.json'),str(report/'numeric.stdout.json'),str(report/'admission.json')],report)
    require(normalized['test']['checks']==3791 and normalized['completionTest']['checks']==640,'normalizer tests')
    base['reports'].append(normalized['normalized'])
    combined=report/'combined.json'
    combined.write_text(json.dumps(base),encoding='utf-8')
    result=execute('aggregate',['node',str(root/'aggregate.mjs'),str(combined)],report)['result']
    require((result['coveredCount'],result['remainingCount'],result['completed'],result['nominalClt'],result['observedClt'])==(124,669,203388,1525224,None),'aggregate result')
    summary=dict(status='PASS',verifiedBlobs=len(PINS),newForms=8,completed=180608,nominalClt=1468992,covered=124,remaining=669,observedClt=None)
    (report/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(json.dumps(summary),flush=True)

if __name__=='__main__': main()
