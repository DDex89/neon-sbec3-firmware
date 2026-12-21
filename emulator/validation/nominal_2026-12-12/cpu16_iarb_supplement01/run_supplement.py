#!/usr/bin/env python3
"""Supplement only the three uncovered synthetic IARB/CPU paths."""
import argparse, hashlib, json, sys, tempfile, subprocess
from collections import Counter
from pathlib import Path

ID='CPU16-G05-IARB-SUPPLEMENT-01-20261212'
PIN='937c109948e90b163ea90283ba58dfd0ba2653a8af775cf1f40b17f28df86075'
def sha(b):return hashlib.sha256(b).hexdigest()
def ck(ok,msg):
    if not ok:raise AssertionError(msg)
ck(sha(Path(__file__).with_name('run_composite.py').read_bytes())==PIN,'composite pin')
import run_composite as comp
import run_entry as entry
import run_iarb as iarb
import run_integration as integration

def qualify(report):
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    rows=[]
    for cls in (CPU,RawFrameCPU):
        class Traced(cls):
            def __init__(self):
                super().__init__(b'');self.trace=[];self.fail_address=None
            def ww(self,a,v):
                super().ww(a,v);self.trace.append(['write',a&0xfffff,v&0xffff])
            def rw(self,a):
                if a==self.fail_address:
                    self.trace.append(['read_fault',a&0xfffff,None])
                    raise integration.SyntheticVectorFault()
                v=super().rw(a);self.trace.append(['read',a&0xfffff,v]);return v
        for level in range(1,8):
            for name in ('owner_berr','odd_handler','vector_fault'):
                c=Traced();c.jump(0x1fffc);c.set_ccr(0x1101|((level-1)<<5));c.set20('S',0x90000)
                c.d=0x1234;c.e=0xabcd
                handler=0x5000;kind='berr' if name=='owner_berr' else 'device'
                number=None if kind=='berr' else 56
                vector=24 if kind=='berr' else 56;addr=2*vector
                word=handler if name=='owner_berr' else handler+1 if name=='odd_handler' else None
                c.mem[handler:handler+4]=bytes.fromhex('274c2777')
                if word is None:c.fail_address=addr
                else:c.mem[addr:addr+2]=word.to_bytes(2,'big')
                modules=(iarb.Module('A',level,2,True),iarb.Module('B',level,12,True),
                         iarb.Module('C',level%7+1,15,True))
                x=comp.Composite(c);initial=x.state();x.ready(level);x.start(level,modules)
                frame=x.state();o=x.active().offer()
                ck(o.decision.outcome=='owner' and o.decision.owner=='B','selected owner')
                x.respond(o,None,'pending')
                ck(x.state()==frame,'pending mutation')
                origin=None if kind=='berr' else 'B'
                wrong='B' if kind=='berr' else 'A'
                x.reject(lambda:x.respond(o,wrong,kind,number),'wrong_origin')
                x.reject(x.fetch,'early_fetch')
                x.reject(lambda:x.step('NOP',handler+2,level),'early_dispatch')
                x.respond(o,origin,kind,number)
                ack=x.state();s=ack['ownership'][-1]['state']
                ck((s['vector'],s['address'],s['logical_iack'],s['logical_fetch'])==(vector,addr,1,0),'ack')
                ck(ack['ownership'][-1]['origin']==origin,'origin')
                ck(c.trace==frame['cpu']['trace'] and entry.pc(c)==frame['cpu']['pc'] and c.steps==0,'ack CPU mutation')
                x.reject(lambda:x.respond(o,origin,kind,number),'duplicate_ack')
                if name=='owner_berr':x.pin(0,False)
                x.fetch();fetched=x.state();s=fetched['ownership'][-1]['state']
                ck(s['logical_fetch']==1 and s['logical_iack']==1,'logical counters')
                ck(c.trace[len(frame['cpu']['trace']):]==
                   ([['read_fault',addr,None]] if word is None else [['read',addr,word]]),'exact vector trace')
                ck(fetched['ownership'][-1]['modules']==frame['ownership'][-1]['modules'],'requests preserved')
                if name=='owner_berr':
                    ck(s['phase']=='ready' and s['handler']==handler and entry.pc(c)==handler and c.steps==0,'handler transfer')
                    x.reject(x.fetch,'duplicate_fetch')
                    x.step('NOP',handler+2,level);x.step('RTI',0x1fffc,level-1)
                    ck(not x.owners and not x.u.frames and c.steps==2 and x.u.a.boundary==2,'completed return')
                    ck(entry.sp(c)==0x90000 and c.ccr()==initial['cpu']['ccr'],'restored frame')
                else:
                    reason='odd_handler_out_of_scope' if name=='odd_handler' else 'vector_fetch_fault_unqualified'
                    ck(s['phase']=='blocked' and s['reason']==reason and s['handler'] is None,'fault classification')
                    ck(x.u.a.snapshot.fault and x.u.a.closed and x.u.a.boundary==0 and c.steps==0,'no retirement')
                    ck(entry.pc(c)==frame['cpu']['pc'] and entry.sp(c)==0x8fffc,'no transfer / frame preserved')
                    x.reject(x.fetch,'blocked_fetch')
                    x.reject(lambda:x.step('NOP',handler+2,level),'blocked_dispatch')
                final=x.state()
                ck(final['cpu']['registers']==initial['cpu']['registers'],'register preservation')
                rows.append(dict(cpu=cls.__name__,level=level,case=name,initial=initial,frame=frame,
                                 events=x.events,final=final))
                (report/'partial.json').write_text(json.dumps(rows)+'\n')
                print('PASS',cls.__name__,level,name,flush=True)
    events=[e for r in rows for e in r['events']]
    totals=dict(Counter(e['event'] for e in events))
    totals.update(cases=len(rows),events=len(events),
        pending=sum(e['event']=='iack' and e['kind']=='pending' for e in events),
        terminal=sum(e['event']=='iack' and e['kind']!='pending' for e in events),
        ready=sum(e['event']=='fetch' and e['state']['ownership'][-1]['state']['phase']=='ready' for e in events),
        blocked=sum(e['event']=='fetch' and e['state']['ownership'][-1]['state']['phase']=='blocked' for e in events))
    expected=dict(cases=42,frame=42,pending=42,terminal=42,fetch=42,ready=14,blocked=28,step=28,reject=238)
    ck(all(totals[k]==v for k,v in expected.items()),('totals',totals))
    pairs={}
    for r in rows:
        key=(r['case'],r['level']);v={k:x for k,x in r.items() if k!='cpu'}
        if key in pairs:ck(pairs[key]==v,('core pair',key))
        else:pairs[key]=v
    ck(len(pairs)==21,'pair count')
    return rows,totals

def main():
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--firmware-repo',type=Path);g.add_argument('--core-dir',type=Path)
    p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    a.report.mkdir(parents=True,exist_ok=True)
    ck(not (a.report/'native.json').exists(),'refuse overwrite')
    with tempfile.TemporaryDirectory(prefix='cpu16_iarb_supplement_') as t:
        for name,pin in entry.PINS.items():
            b=(a.core_dir/name).read_bytes() if a.core_dir is not None else subprocess.check_output(
                ['git','-C',str(a.firmware_repo),'show',f'{entry.REV}:tools/{name}'])
            ck((entry.blob(b),sha(b))==pin,('core pin',name));(Path(t)/name).write_bytes(b)
        sys.path.insert(0,t);rows,totals=qualify(a.report)
        for name in ('cpu16','cpu16sim','cpu16frames'):
            ck(Path(sys.modules[name].__file__).resolve().parent==Path(t).resolve(),'import pin')
    r=dict(id=ID,status='PASS',firmwareRevision=entry.REV,corePins=entry.PINS,
           runnerSha256=sha(Path(__file__).read_bytes()),compositeSha256=PIN,python=sys.version,
           totals=totals,cases=rows,newISAForms=0,physicalIackCount=0,hardwareWakeCount=0,
           nominalClt=None,observedClt=None,physicalClt=None,rom=None)
    (a.report/'native.json').write_text(json.dumps(r,indent=2)+'\n')
    (a.report/'partial.json').unlink();print(ID,'PASS',totals)
if __name__=='__main__':main()
