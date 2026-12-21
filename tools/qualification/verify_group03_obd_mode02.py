"""Compare two stage 17 executions and validate SCI traffic against stage 16."""
import hashlib,json,sys,zipfile
from pathlib import Path

def check(test,label):
    if not test:
        raise ValueError(label)

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def read(path):
    with zipfile.ZipFile(path) as z:
        raw=z.read('trace.json')
        check(z.testzip() is None and z.read('SHA256SUMS.txt').decode()==digest(raw)+'  trace.json\n','archive')
        return raw

def main(first,second,out):
    raw=read(first)
    check(raw==read(second),'repeat mismatch')
    r=json.loads(raw)
    check(r['script_sha256']==digest(Path(__file__).with_name('run_group03_obd_mode02.py').read_bytes()),'runner')
    ref=Path(__file__).resolve().parents[2]/'docs/evidence/b01-warm-pass-history-2026-12-11/originals/G03_FREEZE_RESPONSE.json'
    check(digest(ref.read_bytes())=='1d7939a038209359b94bda475870adbf54d0523774d75e1a2c93019a49cdb1b0','reference')
    baseline=json.loads(ref.read_bytes())['profiles']
    check(set(baseline)==set(r['profiles']),'profiles')
    profiles={}
    for pn,p in r['profiles'].items():
        check(p['sha256']==baseline[pn]['sha256'],pn)
        h=p['handshake']
        changes=[x for x in h if x[0]!=x[3]]
        check(len(h)==1266 and [x[3] for x in changes]==[2,3,4,5,6,7,8,13] and changes[2][4]==51 and
              [x[5] for x in changes[3:]]==[85,8,8,247,204],pn+' handshake')
        cases=p['cases']
        expected={f'pid_{i:02X}' for i in range(256)}|{'empty','checksum','source','header','short','frame1','pid_high','recovery'}
        check(set(cases)==expected,'matrix')
        supported={0,2,3,4,5,6,7,11,12,13}
        for name,c in cases.items():
            req,resp=c['request'],c['out']
            check(req==c['rx'] and c['states'][-1][3]==13 and c['states'][0][3]==14,name+' receive')
            if name.startswith('pid_') and name!='pid_high':
                pid=int(name[4:],16)
                check(req[:-1]==[104,106,241,2,pid,0] and sum(req[:-1])%256==req[-1],name+' request')
            check(bool(resp)==(name in {'empty','recovery'} or name in {f'pid_{i:02X}' for i in supported}),name+' response')
            check(resp==c['buffer']==[x[1] for x in c['sent']],name+' transmit')
            if resp:
                check(resp[:6]==[72,107,64,66,req[4],0] and sum(resp[:-1])%256==resp[-1],name+' checksum')
                check((0x17e04 if pn.startswith('052930') else 0x1deca) in c['pcs'],name+' dispatch')
        check(cases['empty']['out'][6:8]==[0,0] and cases['recovery']['out']==cases['pid_02']['out']
              and bytes(cases['recovery']['out'][6:8]).hex().upper()==baseline[pn]['response_word'],'DTC')
        check(cases['pid_00']['out'][6:-1]==[126,56,0,0],'mask')
        profiles[pn]=dict(cases=len(cases),positive=sum(bool(c['out']) for c in cases.values()),
            transmitted_bytes=sum(len(c['out']) for c in cases.values()),reply=bytes(cases['recovery']['out']).hex(),handshake_calls=len(h))
    result=dict(status='PASS',profiles=profiles,head=r['head'],trace_sha256=digest(raw),archives={f.name:digest(f.read_bytes()) for f in (first,second)},
        historical_coverage=417,additive_coverage=0,runtime_profiles_qualified=0)
    out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(result)

if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
