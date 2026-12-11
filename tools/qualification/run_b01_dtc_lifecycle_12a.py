#!/usr/bin/env python3
"""B01 DTC lifecycle 12A: bounded, passive continuation of qualified 11B histories."""
import argparse
import hashlib
import importlib.util
import json
import sys
import tempfile
import traceback
import zipfile
from datetime import datetime, timezone
from pathlib import Path

TASK = 'B01-DTC-LIFECYCLE-12A'
OBSERVER_SHA = '2b2da07edc9fce57b981b3c4627558a028f6a0f71e80c3ef04759c9840a3ac14'
PIN = '804af3afbc053940aba680dd3c234df2c558ce55'
AGE = {'04887050': (0x1BA1A, 0x1BA6C), '05293013AC': (0x1E336, 0x1E388)}
RAM = 0xF8000
PENDING = ('FaultPending1','FaultPending2','FaultPendingCount1','FaultPendingCount2')
LIMIT = 128

def sha(data):
    return hashlib.sha256(data).hexdigest()

def load(path, expected):
    assert sha(path.read_bytes()) == expected, ('observer identity', path)
    spec = importlib.util.spec_from_file_location('observer11b', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def validate_event(e):
    b, a = e['before'], e['after']
    if e['name'] == 'P0412':
        assert not e['attr'] & 0x80 and not e['confirmed_path'] and not e['pending_path']
        assert all(b['ram'][k] == a['ram'][k] for k in PENDING)
        assert all(b[k] == a[k] for k in ('mem_byte','set_byte'))
        return 'rejected'
    assert e['name'] == 'P1495' and e['attr'] & 0x80
    if not e['pending_path']:
        assert not e['confirmed_path']
        return 'no_pending_path'
    assert len(e['pending_path']) == 1
    # Slot identity is established by actual RAM state, not call count.
    candidates = [i for i in (1,2) if b['ram']['FaultPending'+str(i)] in (0,e['fault_id']) and
                  ((a['ram']['FaultPending'+str(i)] == e['fault_id']) or e['confirmed_path'])]
    matched = []
    for i in candidates:
        key, count = 'FaultPending'+str(i), 'FaultPendingCount'+str(i)
        if e['confirmed_path']:
            if b['ram'][key] == e['fault_id'] and b['ram'][count] + 1 == e['threshold'] and a['ram'][key] == a['ram'][count] == 0:
                matched.append(i)
        elif a['ram'][key] == e['fault_id'] and a['ram'][count] == b['ram'][count]+1:
            matched.append(i)
    assert len(matched) == 1, ('pending transition',e)
    if e['confirmed_path']:
        assert not b['set_bit'] and a['mem_bit'] and a['set_bit'] and e['exit'] == 'success'
        return 'confirmed_ram'
    assert not a['set_bit']
    return 'incremented'

def observe_case(obs, base, fixture, image, pn, emit):
    eq = fixture.labels(pn)
    main, tail = base.MAIN_TAIL[pn]
    profile = obs.PROFILES[pn]
    names = fixture.fault_rows(image,pn)[1]
    row = next(a for a,n in names.items() if n=='P1495')
    age_lo, age_hi = AGE[pn]
    watch = {RAM+eq[k]:k for k in (*PENDING,'MilFaultCount','FreezeFrameFault','DiagStatusFlags')}
    watch[RAM+profile['mem']+image[row+5]] = 'P1495_FaultMem_byte'
    watch[RAM+profile['bits']+image[row+5]] = 'P1495_FaultSet_byte'
    samples, writes, captured = [], [], []
    real_execute = base.execute
    def capture(*args, **kwargs):
        Original = fixture.Bench
        class Capture(Original):
            def __init__(self,*a,**kw):
                self.lifecycle_trace = False
                super().__init__(*a,**kw)
                captured.append(self)
            def wb(self,a,v):
                address = a & 0xFFFFF
                if not self.lifecycle_trace or address not in watch:
                    return super().wb(a,v)
                before = self.mem[address]
                result = super().wb(a,v)
                after = self.mem[address]
                if before != after:
                    pc = self.trace_pc
                    writes.append({'clock':self.clk,'pc':pc,'address':address,'field':watch[address],
                                   'before':before,'after':after,'age':pc is not None and age_lo <= pc < age_hi})
                return result
        fixture.Bench = Capture
        try:
            return real_execute(*args,**kwargs)
        finally:
            fixture.Bench = Original
    base.execute = capture
    try:
        initial = obs.observe(base,fixture,image,pn,emit)
    finally:
        base.execute = real_execute
    assert len(captured)==1
    cpu = captured[0]
    records = initial['reports']
    initial_count = len(records)
    assert initial_count==2 and (cpu.pk<<16|cpu.pc)==main
    assert not cpu.active_reports and not cpu.isr_stack
    initial_reports = list(records)
    initial_state = cpu.dtc_snapshot(row)
    assert initial_state['ram']['FaultPending1']==0xB7 and initial_state['ram']['FaultPendingCount1']==1
    cpu.lifecycle_trace = True
    processed = initial_count
    decisions = []
    failure = None
    try:
        for i in range(1,LIMIT+1):
            assert cpu.run(cpu.clk+base.FSYS,stop_pc=tail), ('tail timeout',i)
            assert cpu.run(cpu.clk+base.FSYS,stop_pc=main), ('main timeout',i)
            assert not cpu.active_reports and not cpu.isr_stack and not cpu.div_overflows
            for e in records[processed:]:
                decision = validate_event(e)
                decisions.append({'clock':e['clock'],'name':e['name'],'decision':decision})
                emit(json.dumps({'lifecycle_report':e,'decision':decision},sort_keys=True))
            processed = len(records)
            state = cpu.dtc_snapshot(row)
            sample = {'loop':i,'clock':cpu.clk,'state':state,
                      'main_counter':cpu.ram_byte(eq['MainLoopCounter']),
                      'phase':cpu.ram_byte(eq['MainLoopPhaseMask']),
                      'battery':cpu.ram_byte(eq['BatteryVolts2']),
                      'start_delay':cpu.ram_byte(eq['MonStartDelay'])}
            samples.append(sample)
            emit(json.dumps({'sample':sample},sort_keys=True))
            if any(d['decision']=='confirmed_ram' for d in decisions):
                break
    except Exception as exc:
        failure = repr(exc)
        emit(traceback.format_exc())
    finally:
        cpu.lifecycle_trace = False
        for w in writes:
            emit(json.dumps({'write':w},sort_keys=True))
        for e in records[processed:]:
            emit(json.dumps({'unprocessed_report':e},sort_keys=True))
    increments = sum(d['decision']=='incremented' for d in decisions)
    aged = sum(w['age'] and w['field'] in PENDING[2:] and w['after']<w['before'] for w in writes)
    confirmed = any(d['decision']=='confirmed_ram' for d in decisions)
    outcome = 'FAIL' if failure else 'CONFIRMED_RAM' if confirmed else 'REPEATED_NO_CONFIRMATION' if increments else 'NO_ADMITTED_REPEAT'
    return {'baseline':initial['baseline'],'initial_reports':initial_reports,'initial_state':initial_state,
            'reports':records[initial_count:],'decisions':decisions,'samples':samples,'writes':writes,
            'final':cpu.dtc_snapshot(row),'outcome':outcome,'error':failure,'additional_loops':len(samples),
            'admitted_increments':increments,'aging_decrements':aged,'confirmation_observed':confirmed}

def main():
    assert __debug__, 'do not use Python -O'
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--observer',type=Path,required=True)
    ap.add_argument('--base',type=Path,required=True)
    ap.add_argument('--stock',type=Path)
    ap.add_argument('--rom-dir',type=Path,action='append',default=[])
    ap.add_argument('--output',type=Path,required=True)
    a=ap.parse_args()
    a.output.mkdir(parents=True,exist_ok=True)
    result={'id':TASK,'status':'BLOCKED','planned':2,'passed':0,'confirmed':0,'additive_native_pass':0,'loop_limit':LIMIT,'cases':[]}
    with tempfile.TemporaryDirectory(prefix='b01_dtc_12a_') as td:
        work=Path(td); log=work/'full.log'
        with log.open('w',encoding='utf-8',buffering=1) as f:
            def emit(s):
                print(s,flush=True); f.write(str(s)+'\n')
            try:
                sys.dont_write_bytecode=True
                obs=load(a.observer,OBSERVER_SHA); base=obs.load_base(a.base)
                roots=base.candidates(a); repo,pin=base.find_stock(roots)
                assert pin==PIN
                result['stock_pin']=pin
                copy=work/'stock'; result['verified_files']=base.export_snapshot(repo,pin,copy,emit)
                sys.path.insert(0,str(copy/'tools'))
                import crank_cam_fixture as fixture
                for pn,p in obs.PROFILES.items():
                    case={'rom':pn,'status':'BLOCKED'}; emit('BEGIN '+pn)
                    try:
                        im,source=base.locate_or_rebuild(pn,p['sha'],roots,repo,copy,emit)
                        assert len(im)==131072 and sha(im)==p['sha']
                        case.update(source=source,rom_sha256=sha(im),status='FAIL')
                        case.update(observe_case(obs,base,fixture,im,pn,emit))
                        case['status']='FAIL' if case['outcome']=='FAIL' else 'PASS' if case['confirmation_observed'] else 'PARTIAL'
                    except Exception as exc:
                        case['error']=repr(exc); emit(traceback.format_exc())
                    result['cases'].append(case); emit('CASE '+pn+' '+case['status']+' '+case.get('outcome',''))
                result['passed']=sum(c['status']=='PASS' for c in result['cases'])
                result['confirmed']=sum(c.get('confirmation_observed',False) for c in result['cases'])
                result['status']='PASS' if result['passed']==2 else 'PARTIAL' if any(c['status'] in ('PASS','PARTIAL') for c in result['cases']) else 'BLOCKED_OR_FAIL'
            except Exception as exc:
                result['error']=repr(exc); emit(traceback.format_exc())
            emit('SUMMARY '+result['status']+' confirmed='+str(result['confirmed'])+'/2 additive_native_pass=0')
        result.update(log_sha256=sha(log.read_bytes()),runner_sha256=sha(Path(__file__).read_bytes()),observer_sha256=sha(a.observer.read_bytes()),base_sha256=sha(a.base.read_bytes()))
        out=a.output/('B01_DTC_LIFECYCLE_12A_NATIVE_'+datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%f')+'.zip')
        with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
            z.writestr('result.json',json.dumps(result,indent=2)); z.write(log,'full.log'); z.write(Path(__file__),'runner.py'); z.write(a.observer,'observer.py'); z.write(a.base,'base_runner.py')
        print('RESULT ZIP:',out,flush=True)
    return int(result['status']!='PASS')

if __name__=='__main__':
    sys.exit(main())
