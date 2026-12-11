#!/usr/bin/env python3
"""B01 DTC lifecycle 12C: sibling ROM confirmation and second ordinary early rekey."""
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

TASK = 'B01-DTC-LIFECYCLE-12C'
BASELINE_SHA = {'04887051':'c78b900960d43f4436d1d6136825fa66335ca82c84e87ab406f372349fc0ab6e','05293014AC':'c4d6776b14194c586ffb62dbc900bb924b7ee1b866ce234c1695ddaf7f8fbc5d'}
EXPECTED_FAMILY = {'04887050': (0,0,0), '05293013AC': (1,0xB7,0x84)}
EEPROM_SITES = {'04887050': {0x13ED4:'power_down_write',0x13F4C:'read_byte',0x14050:'write_queue',0x140EA:'read_init',0x14188:'write_service',0x1F982:'obd_fault_process',0x1F85A:'freeze_frame_capture'}, '05293013AC': {0x170F6:'power_down_write',0x1716E:'read_byte',0x172E6:'write_queue',0x17380:'read_init',0x1741E:'write_service',0x1FA50:'obd_fault_process',0x1F904:'freeze_frame_capture'}}
TRACE_LIMIT = 20000
OBSERVER_SHA = '28380582ab3317f02dd24088db97ac6d7a3276b520c866793344432d69b841ca'
PIN = '804af3afbc053940aba680dd3c234df2c558ce55'
AGE = {'04887050': (0x1BA1A, 0x1BA6C), '05293013AC': (0x1E336, 0x1E388)}
RAM = 0xF8000
PENDING = ('FaultPending1','FaultPending2','FaultPendingCount1','FaultPendingCount2')
LIMIT = 128

def sha(data):
    return hashlib.sha256(data).hexdigest()

def load(path, expected):
    assert sha(path.read_bytes()) == expected, ('observer identity', path)
    spec = importlib.util.spec_from_file_location('observer11c', path)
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

def rekey_observation(cpu, base, eq, row, parent, records, confirmed_boundary_clock, emit):
    """Only switch the existing model key input; no diagnostic RAM injection."""
    reset,entry,qualified,hold,adc,keywait,rekey,nv_end=base.LAYOUT[parent]
    main,tail=base.MAIN_TAIL[parent]
    def snap(stage):
        result={'stage':stage,'clock':cpu.clk,'pc':(cpu.pk<<16)|cpu.pc,
                'checksum_or_vss_word':cpu.ram_word(6),
                'diagnostic':cpu.dtc_snapshot(row),'freeze_frame_count':cpu.ram_byte(eq['FreezeFrameCount']),
                'eeprom_flags':cpu.ram_byte(eq['EepromFlags']),
                'sri':cpu.ram_word(eq['SriMileage'])}
        emit(json.dumps({'rekey_boundary':result},sort_keys=True))
        return result
    stages=[]; error=None; checksums=[]; report_start=len(records)
    expected=EXPECTED_FAMILY[parent]
    stage='precondition'
    try:
        pre=snap('confirmed_pre_keyoff'); stages.append(pre)
        d=pre['diagnostic']; assert pre['pc']==main and pre['clock']==confirmed_boundary_clock
        assert d['mem_bit'] and d['set_bit']
        assert tuple(d['ram'][k] for k in ('MilFaultCount','FreezeFrameFault','DiagStatusFlags'))==expected
        assert not cpu.isr_stack and not cpu.active_reports and not cpu.off
        # Reset only Python-side observation bookkeeping inherited from 10A.
        cpu.counts={k:0 for k in cpu.counts}; cpu.first_checksum=None; cpu.gate_trace=[]
        cpu.rekey_trace=True
        stage='keyoff_to_reset'; cpu.rekey_stage=stage
        cpu.active=True; cpu.off=True
        assert cpu.run(cpu.clk+10*base.FSYS,stop_pc=reset),('reset not reached',cpu.counts)
        assert cpu.first_checksum is not None
        checksums=[cpu.first_checksum,cpu.check_sum()]
        assert cpu.counts['qualified']==1 and cpu.counts['rekey']==64
        assert cpu.counts['hold']==3 and cpu.counts['adc']==0
        assert not cpu.off
        stages.append(snap('reset_entry'))
        cpu.active=False; cpu.warm_gate=True
        stage='reset_to_warm_main'; cpu.rekey_stage=stage
        assert cpu.run(cpu.clk+base.FSYS,stop_pc=main),'warm MainLoop not reached'
        assert cpu.ram_word(6)==0x4AB5 and len(cpu.gate_trace)==1
        assert not cpu.isr_stack and not cpu.div_overflows
        cpu.warm_gate=False
        stages.append(snap('warm_main_entry'))
        stage='warm_first_foreground'; cpu.rekey_stage=stage
        assert cpu.run(cpu.clk+base.FSYS,stop_pc=tail),'tail not reached'
        stages.append(snap('warm_tail'))
        assert cpu.run(cpu.clk+base.FSYS,stop_pc=main),'second MainLoop not reached'
        assert not cpu.isr_stack and not cpu.div_overflows and not cpu.active_reports
        stages.append(snap('warm_second_main'))
        assert not cpu.rekey_overflow,'QSPI trace limit reached'
        assert all(st['sri']==0x032F for st in stages), 'SRI retention'
        assert stages[-1]['checksum_or_vss_word']==0x00FF, 'final VSS publication'
        assert [st['diagnostic']['mem_bit'] for st in stages]==[True]*5, 'FaultMem retention differs from primary'
        assert [st['diagnostic']['set_bit'] for st in stages]==[True,True,False,False,False], 'FaultSet lifecycle differs from primary'
        assert tuple(stages[-1]['diagnostic']['ram'][k] for k in ('MilFaultCount','FreezeFrameFault','DiagStatusFlags'))==(expected[0],expected[1],expected[2]&~4), 'final MIL/freeze-frame state differs from primary'
        assert [stages[2]['diagnostic']['ram'][k] for k in PENDING]==[0,0,0,0], 'pending reset differs'
        assert [stages[-1]['diagnostic']['ram'][k] for k in PENDING]==[0xB7,0,1,0], 'pending readmission differs'
        final_reports=records[report_start:]
        assert len(final_reports)==2 and [e['name'] for e in final_reports]==['P1495','P0412'], 'rekey report sequence differs'
        assert [validate_event(e) for e in final_reports]==['incremented','rejected']
    except Exception as exc:
        error=repr(exc); emit(traceback.format_exc())
    finally:
        cpu.rekey_trace=False
    def classify(field):
        bits=[st['diagnostic'][field] for st in stages]
        if len(bits)!=5 or error: return 'INCOMPLETE'
        if all(bits): return 'RETAINED_AT_SAMPLED_BOUNDARIES'
        if not bits[-1]: return 'CLEAR_AT_FINAL_BOUNDARY'
        return 'CLEARED_THEN_SET_AT_SAMPLED_BOUNDARIES'
    events=cpu.rekey_events
    for e in events: emit(json.dumps({'rekey_event':e},sort_keys=True))
    extra=records[report_start:]
    for e in extra: emit(json.dumps({'rekey_report':e},sort_keys=True))
    return {'status':'OBSERVED' if not error else 'INCOMPLETE','error':error,'last_stage':stage,
            'boundaries':stages,'checksums':checksums,'shutdown_counts':dict(cpu.counts),
            'faultmem_disposition':classify('mem_bit'),'faultset_disposition':classify('set_bit'),
            'events':events,'reports':extra,'trace_overflow':cpu.rekey_overflow,
            'eeprom_persistence':'NOT_QUALIFIED_IDEAL_QSPI_NO_EXTERNAL_STORAGE_MODEL'}

def observe_case(obs, base, fixture, image, pn, emit):
    profile = obs.PROFILES[pn]
    parent = profile['parent']
    eq = fixture.labels(parent)
    main, tail = base.MAIN_TAIL[parent]
    names = fixture.fault_rows(image,parent)[1]
    row = next(a for a,n in names.items() if n=='P1495')
    age_lo, age_hi = AGE[parent]
    watch = {RAM+eq[k]:k for k in (*PENDING,'MilFaultCount','FreezeFrameFault','DiagStatusFlags')}
    watch[RAM+profile['mem']+image[row+5]] = 'P1495_FaultMem_byte'
    watch[RAM+profile['bits']+image[row+5]] = 'P1495_FaultSet_byte'
    rekey_watch=dict(watch)
    rekey_watch.update({RAM+eq[k]:k for k in ('FreezeFrameCount','EepromFlags')})
    samples, writes, captured = [], [], []
    real_execute = base.execute
    def capture(*args, **kwargs):
        Original = fixture.Bench
        class Capture(Original):
            def __init__(self,*a,**kw):
                self.lifecycle_trace = False
                self.rekey_trace=False; self.rekey_events=[]; self.rekey_overflow=False
                self.rekey_stage=None; self.rekey_pc=None
                super().__init__(*a,**kw)
                captured.append(self)
            def rekey_record(self,kind,**kw):
                if len(self.rekey_events)>=TRACE_LIMIT:
                    self.rekey_overflow=True; return
                self.rekey_events.append(dict(kind=kind,stage=self.rekey_stage,clock=self.clk,pc=self.rekey_pc,**kw))
            def step(self,pc):
                self.rekey_pc=pc
                if self.rekey_trace and pc in EEPROM_SITES[parent]:
                    self.rekey_record('routine_entry',name=EEPROM_SITES[parent][pc],queue_flags=self.ram_byte(eq['EepromFlags']),eeprom_addr=self.ram_word(eq['EepromAddr']),eeprom_data=self.ram_byte(eq['EepromData']))
                super().step(pc)
                self.rekey_pc=None
            def rb(self,a):
                value=super().rb(a); address=a&0xFFFFF
                if self.rekey_trace and address in (0xFFC1F,0xFFD12,0xFFD13):
                    self.rekey_record('qspi_read',address=address,value=value)
                return value
            def wb(self,a,v):
                address = a & 0xFFFFF
                if self.rekey_trace and (address in (0xFFC1C,0xFFC1D) or 0xFFD28<=address<=0xFFD31 or address in (0xFFD46,0xFFD49)):
                    self.rekey_record('qspi_write',address=address,value=v&0xFF)
                if self.rekey_trace and address in rekey_watch:
                    before=self.mem[address]; result=super().wb(a,v); after=self.mem[address]
                    if before!=after:
                        self.rekey_record('diagnostic_ram_write',address=address,field=rekey_watch[address],before=before,after=after)
                    return result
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
        initial = obs.observe(base,fixture,image,pn,None,emit)
    finally:
        base.execute = real_execute
    assert len(captured)==1
    cpu = captured[0]
    records = initial['reports']
    # Freeze the original report dictionary at its original boundary.
    initial['baseline']['faults']=dict(initial['baseline']['faults'])
    baseline_digest=sha(json.dumps(initial['baseline'],sort_keys=True,separators=(',',':')).encode())
    assert baseline_digest==BASELINE_SHA[pn], ('11C exact baseline mismatch',baseline_digest,BASELINE_SHA[pn])
    emit('11C exact baseline verified '+pn+' '+baseline_digest)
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
    result={'baseline':initial['baseline'],'baseline_11c_sha256':baseline_digest,'initial_reports':initial_reports,'initial_state':initial_state,
            'reports':list(records[initial_count:]),'decisions':decisions,'samples':samples,'writes':writes,
            'final':cpu.dtc_snapshot(row),'outcome':outcome,'error':failure,'additional_loops':len(samples),
            'admitted_increments':increments,'aging_decrements':aged,'confirmation_observed':confirmed}
    if not failure and confirmed:
        result['rekey']=rekey_observation(cpu,base,eq,row,parent,records,samples[-1]['clock'],emit)
    else:
        result['rekey']={'status':'NOT_REACHED'}
    return result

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
    with tempfile.TemporaryDirectory(prefix='b01_dtc_12c_') as td:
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
                    case={'rom':pn,'family_source':p['parent'],'status':'BLOCKED'}; emit('BEGIN '+pn)
                    try:
                        im,source=base.locate(pn,p['sha'],[*roots,repo])
                        assert len(im)==131072 and sha(im)==p['sha']
                        case.update(source=source,rom_sha256=sha(im),status='FAIL')
                        case.update(observe_case(obs,base,fixture,im,pn,emit))
                        case['status']='FAIL' if case['outcome']=='FAIL' else 'PASS' if case['rekey']['status']=='OBSERVED' else 'PARTIAL'
                    except Exception as exc:
                        case['error']=repr(exc); emit(traceback.format_exc())
                    result['cases'].append(case); emit('CASE '+pn+' '+case['status']+' '+case.get('outcome',''))
                result['passed']=sum(c['status']=='PASS' for c in result['cases'])
                result['confirmed']=sum(c.get('confirmation_observed',False) for c in result['cases'])
                result['rekey_observed']=sum(c.get('rekey',{}).get('status')=='OBSERVED' for c in result['cases'])
                result['status']='PASS' if result['passed']==2 else 'PARTIAL' if any(c['status'] in ('PASS','PARTIAL') for c in result['cases']) else 'BLOCKED_OR_FAIL'
            except Exception as exc:
                result['error']=repr(exc); emit(traceback.format_exc())
            emit('SUMMARY '+result['status']+' confirmed='+str(result['confirmed'])+'/2 additive_native_pass=0')
        result.update(log_sha256=sha(log.read_bytes()),runner_sha256=sha(Path(__file__).read_bytes()),observer_sha256=sha(a.observer.read_bytes()),base_sha256=sha(a.base.read_bytes()))
        out=a.output/('B01_DTC_LIFECYCLE_12C_NATIVE_'+datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%f')+'.zip')
        with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
            z.writestr('result.json',json.dumps(result,indent=2)); z.write(log,'full.log'); z.write(Path(__file__),'runner.py'); z.write(a.observer,'observer.py'); z.write(a.base,'base_runner.py')
        print('RESULT ZIP:',out,flush=True)
    return int(result['status']!='PASS')

if __name__=='__main__':
    sys.exit(main())
