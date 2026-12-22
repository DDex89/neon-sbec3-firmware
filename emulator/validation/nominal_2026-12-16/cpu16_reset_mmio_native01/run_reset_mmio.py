#!/usr/bin/env python3
"""Isolated RESET/MMIO host integration. No hardware timing or reset-policy claim."""
import argparse, hashlib, itertools, json, pathlib, shutil, subprocess, sys, tempfile, traceback, zipfile
from collections import Counter
from datetime import datetime, timezone

PINS = [["core/cpu16.py","DDex89/neon-sbec3-firmware","afa7bdb4043e2b3341a329a5c1bcca48dba3304e","tools/cpu16.py","9da4a5068bda97cd35f7b0f7556c166edeee2085"],["core/cpu16sim.py","DDex89/neon-sbec3-firmware","afa7bdb4043e2b3341a329a5c1bcca48dba3304e","tools/cpu16sim.py","f5c4cfb51094d65720a95ce361888025dac3b65c"],["core/cpu16frames.py","DDex89/neon-sbec3-firmware","afa7bdb4043e2b3341a329a5c1bcca48dba3304e","tools/cpu16frames.py","eb61ab99665496de6c06d94efd42b32c1cb49e58"],["core/cpu16_isa.json","DDex89/neon-sbec3-firmware","afa7bdb4043e2b3341a329a5c1bcca48dba3304e","tools/cpu16_isa.json","63f0b9ba88564ec65ea8768e58d8545180a14047"],["dependencies/mmio_routing.py","DDex89/ECU-Test-Bench","1a2443c9cb3a858c9377a5153fdd98a9f5b6cc7d","validation/nominal_2026-12-16/cpu16_mmio_clock_binding01/dependencies/mmio_routing.py","355562da3a1812c59b210fb2a0957e6a22c1f31c"],["dependencies/mmio_integration.py","DDex89/ECU-Test-Bench","1a2443c9cb3a858c9377a5153fdd98a9f5b6cc7d","validation/nominal_2026-12-16/cpu16_mmio_clock_binding01/dependencies/mmio_integration.py","8ca747bd85f17f76391676e123d870cd4e3ec42c"],["dependencies/mmio_fault.py","DDex89/ECU-Test-Bench","1a2443c9cb3a858c9377a5153fdd98a9f5b6cc7d","validation/nominal_2026-12-16/cpu16_mmio_clock_binding01/dependencies/mmio_fault.py","9bd40fb4a0faff6510f0cc724212eb9588fde89f"],["dependencies/run_reset.py","DDex89/ECU-Test-Bench","1a2443c9cb3a858c9377a5153fdd98a9f5b6cc7d","validation/nominal_2026-12-12/cpu16_reset_contract01/run_reset.py","8b97b442d916a96b5902772082c9e4bb91982e0d"],["dependencies/run_mmio_clock_binding.py","DDex89/ECU-Test-Bench","1a2443c9cb3a858c9377a5153fdd98a9f5b6cc7d","validation/nominal_2026-12-16/cpu16_mmio_clock_binding01/run_mmio_clock_binding.py","457cfc8db819ba7f3fe641c8a86a60d50a049136"]]
BASE=0x4000
OLD=0x1000
NEW=0x2000
WORDS=(0,NEW,0x9000,0x3456)

def blob(b):
    return hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest()
def sha(b):
    return hashlib.sha256(b).hexdigest()
def require(ok,msg):
    if not ok: raise AssertionError(msg)
def acquire(root):
    result={}
    for name,repo,rev,path,pin in PINS:
        b=subprocess.check_output(['gh','api','-H','Accept: application/vnd.github.raw+json',f'repos/{repo}/contents/{path}?ref={rev}'])
        require(blob(b)==pin,('source pin',name,blob(b)))
        p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
        result[name]={'gitBlob':pin,'sha256':sha(b),'bytes':len(b)}
    return result

def qualify(root):
    sys.path[:0]=[str(root/'core'),str(root/'dependencies')]
    from cpu16 import decode
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    from mmio_routing import Region,Kind,AddressMap,RouteError
    from mmio_integration import RoutedDataMixin,RegisterFixture
    from mmio_fault import FaultSession
    from run_mmio_clock_binding import Ledger
    import run_reset as reset
    for name in ('cpu16','cpu16sim','cpu16frames','mmio_routing','mmio_integration','mmio_fault','run_mmio_clock_binding','run_reset'):
        require(pathlib.Path(sys.modules[name].__file__).resolve().parent in (root/'core',root/'dependencies'),('import path',name))
    counts=Counter();rows=[]
    def ck(ok,msg):
        require(ok,msg);counts['assertions']+=1
    class Latch(RegisterFixture):
        def __init__(self,fail):super().__init__([0x55]);self.fail=fail
        def write(self,offset,width,value):
            super().write(offset,width,value)
            if self.fail:raise RouteError('device_fault')
    for core,fail,kind,policy,vector_fault,anchor in itertools.product(
            (CPU,RawFrameCPU),(False,True),('warm','por'),('retain','clear'),
            (False,True),('unanchored','local-zero')):
        class Routed(RoutedDataMixin,core):pass
        c=Routed(b'')
        c.mem[OLD:OLD+4]=bytes.fromhex('4500 4a01')
        c.mem[NEW:NEW+4]=bytes.fromhex('4500 274c')
        for a,w in zip(reset.ADDR,WORDS):c.mem[a:a+2]=w.to_bytes(2,'big')
        c.jump(OLD);c.set20('X',BASE);c.set_ccr(0x5500)
        counter=RegisterFixture([0xfe]);latch=Latch(fail)
        one=frozenset({1});two=frozenset({2});none=frozenset()
        c.bind_data_bus(AddressMap((Region('vectors',0,8,Kind.RAM,two,none,True),
            Region('counter',BASE,BASE+1,Kind.MMIO,one,none,False),
            Region('latch',BASE+1,BASE+2,Kind.MMIO,one,one,False))),
            {'counter':counter,'latch':latch})
        old=Ledger(c,FaultSession(c),decode,counter,2)
        current=old;token=object();old_token=token;ready=True
        def dispatch(t):
            if t is not token or not ready or current is None:raise ValueError('reset admission')
            row=current.dispatch(True)
            counts['actualDispatchDecisions']+=1
            return row
        ck(dispatch(token)['outcome']=='completed','old read')
        ck(c.a==0xfe and counter.data[0]==1,'old read/event')
        second=dispatch(token)
        ck(second['outcome']==('access_fault' if fail else 'completed'),'old write')
        ck(latch.data[0]==0xfe and old.session.latched==fail,'old mutation/latch')
        ck((old.known,old.coordinate,old.completed)==((6,None,1) if fail else (10,10,2)),'old ledger')
        old_archive=json.dumps(old.rows,sort_keys=True)
        old_session=tuple(old.session.records)
        old_counts=dict(old.session.totals)
        old_clock=(old.known,old.coordinate,old.completed,tuple(old.events))
        prior_device=(counter.data[0],latch.data[0])
        prior_trace=len(c.data_bus.trace)
        # Explicit new host epoch, not automatic recovery by the fault latch.
        token=object();ready=False;current=None;absolute=None
        def snapshot():
            return (c.steps,c.pk,c.pc,c.ccr(),bytes(counter.data),bytes(latch.data),
                    tuple(c.data_bus.trace),tuple(counter.calls),tuple(latch.calls),
                    old_clock,dict(old.session.totals))
        def deny(t):
            before=snapshot()
            try:dispatch(t)
            except ValueError:pass
            else:raise AssertionError('unexpected dispatch')
            ck(snapshot()==before,'denial mutation');counts['denials']+=1
        deny(old_token);deny(token)
        state=reset.assertion(1,kind,c.ccr(),65535)
        c.set_ccr(state.ccr);c.set_k(0);c.sk=0;c.steps=0
        c.suspended=None;c._lpstop_ip=None
        if policy=='clear':
            counter.data[0]=0;latch.data[0]=0
        # Both policies keep historical logical trace and callback records.
        expected_device=prior_device if policy=='retain' else (0,0)
        ck((counter.data[0],latch.data[0])==expected_device,'explicit device policy')
        state=reset.release(state);deny(token)
        prefix=[]
        for a,w in zip(reset.ADDR,WORDS):
            if vector_fault and a==4:
                state=reset.read(state,a,fault=True);break
            value=c.rw(a);ck(value==w,'routed vector read')
            state=reset.read(state,a,value);prefix.append(a)
        ck([x['address'] for x in c.data_bus.trace[prior_trace:]]==prefix,'vector trace')
        ck((counter.data[0],latch.data[0])==expected_device,'vector device isolation')
        if vector_fault:
            ck(state.phase=='blocked' and len(state.words)==2,'vector fault prefix')
            try:reset.projection(state)
            except ValueError:counts['blockedProjection']+=1
            else:raise AssertionError('blocked projection admitted')
            deny(token)
        else:
            p=reset.projection(state)
            c.set_k(p['k']);c.set20('S',p['sp']);c.iz=p['iz'];c.set_ccr(p['ccr']);c.jump(p['pc'])
            ck((c.pk<<16|c.pc,c.sk<<16|c.sp,c.iz,c.k(),c.ccr())==(NEW,0x9000,0x3456,0,p['ccr']),'projection')
            ck(p['known']==(65535 if kind=='warm' else 0x80ff),'known mask')
            ready=p['known']==65535
            if ready:
                # New ledger is local reference subtotal only. Absolute CLT stays null.
                current=Ledger(c,FaultSession(c),decode,counter,2)
                ck(current.session is not old.session and not current.session.latched,'new session')
                ck(current.known==0 and current.completed==0 and not current.events,'new subtotal')
                deny(old_token)
                first=dispatch(token)
                ck(first['outcome']=='completed' and c.a==expected_device[0],'new routed read')
                ck(len(first['accesses'])==1 and first['accesses'][0]['nominalAccessClt'] is None,'no access timestamp')
                ck(counter.data[0]==(expected_device[0]+3)&255,'new events')
                ck(dispatch(token)['outcome']=='completed','new NOP')
                ck((current.known,current.completed,current.events)==(8,2,[2,4,6,8]),'new subtotal/events')
                counts['newCompleted']+=2
            else:deny(token)
        ck(json.dumps(old.rows,sort_keys=True)==old_archive and tuple(old.session.records)==old_session
           and old.session.totals==old_counts and (old.known,old.coordinate,old.completed,tuple(old.events))==old_clock,'old history unchanged')
        ck(absolute is None,'absolute remains unknown')
        ck(bytes(c.mem[OLD:OLD+4])==bytes.fromhex('45004a01') and bytes(c.mem[NEW:NEW+4])==bytes.fromhex('4500274c'),'program unchanged')
        counts['scenarios']+=1;counts['oldCompleted']+=old.completed;counts['vectorReads']+=len(prefix)
        if fail:counts['oldFaults']+=1
        if vector_fault:counts['vectorFaults']+=1
        local=(current.known if ready and current is not None and anchor=='local-zero' else None)
        rows.append(dict(cpu=core.__name__,oldFault=fail,reset=kind,devicePolicy=policy,
            vectorFault=vector_fault,anchorPolicy=anchor,oldSubtotal=old.known,
            oldCoordinate=old.coordinate,oldDevice=prior_device,finalDevice=[counter.data[0],latch.data[0]],
            resetPhase=state.phase,knownMask=state.known,vectorPrefix=prefix,
            newSubtotal=current.known if current is not None else 0,newLocalCoordinate=local,
            absoluteClt=None,observedClt=None,physicalClt=None))
    ck(counts['scenarios']==64 and counts['oldFaults']==32 and counts['vectorFaults']==32
       and counts['newCompleted']==32 and counts['vectorReads']==192,'matrix totals')
    return dict(counts),rows

def main():
    p=argparse.ArgumentParser();p.add_argument('--desktop',required=True,type=pathlib.Path);a=p.parse_args()
    a.desktop.mkdir(parents=True,exist_ok=True)
    stamp=datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%f')
    out=a.desktop/('05_CPU16_RESET_MMIO_NATIVE01_'+stamp+'.zip')
    rc=1
    with tempfile.TemporaryDirectory(prefix='g05_reset_mmio_') as tmp:
        root=pathlib.Path(tmp).resolve();(root/'report').mkdir()
        shutil.copyfile(__file__,root/'runner.py')
        log=root/'report'/'launcher.log'
        try:
            inputs=acquire(root)
            counts,rows=qualify(root)
            report=dict(id='CPU16-RESET-MMIO-NATIVE01',status='PASS',python=sys.version,
                inputs=inputs,counts=counts,scenarios=rows,observedClt=None,physicalClt=None,
                fixedFormCredit=0,newUniqueSemanticCoverage=0,
                scope='Synthetic host reset projection, routed byte instructions and vector word reads; explicit device and local-anchor policies. Injected vector fault is host policy, not physical bus fault.')
            (root/'report'/'native.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
            log.write_text(json.dumps(counts,sort_keys=True)+'\nPASS\n',encoding='utf-8')
            rc=0
        except Exception:
            log.write_text(traceback.format_exc(),encoding='utf-8')
        (root/'report'/'exitcode.txt').write_text(str(rc)+'\n')
        files=sorted(x for x in root.rglob('*') if x.is_file() and '__pycache__' not in x.parts)
        (root/'SHA256SUMS.txt').write_text(''.join(f'{sha(x.read_bytes())}  {x.relative_to(root).as_posix()}\n' for x in files),encoding='utf-8')
        with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
            for x in files+[root/'SHA256SUMS.txt']:z.write(x,x.relative_to(root).as_posix())
        with zipfile.ZipFile(out) as z:require(z.testzip() is None,'ZIP CRC')
        print(log.read_text());print(out);print('SHA256',sha(out.read_bytes()))
    return rc
if __name__=='__main__':sys.exit(main())
