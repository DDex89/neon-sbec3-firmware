#!/usr/bin/env python3
"""13C: bounded natural expiry of the pending slot observed in 13B."""
import argparse, hashlib, importlib.util, json, platform, sys, tempfile, traceback, zipfile
from pathlib import Path
from datetime import datetime, timezone

TASK='B01-DTC-PENDING-AGING-13C'
PREFIX_13B={
    '04887050':'e341df1dda7fc7f98b56a543671a873926f0b8f3abaed178eef2bababc34b7f1',
    '04887051':'7b458f5b7389f84447a61d2a00f9ebdcd15f5409a6ed15216f57fcbd83665eb0',
    '05293013AC':'887f731e3b683d7515947910603aa94c91bd7b3d24bcb0a57a34f39b8dc417a3',
    '05293014AC':'d2ee10f5fea8249795ab22f19dcf819b0b17693c2db6312e1cead54511ad37c5',
}
PREFIX_LOOPS=255
TARGET_ID=0x2C
AGING_SHA='76044103451a06a51c62de102f3b6a0decebfea071c94b66cb478e673e174cf7'
BASELINES={
    '04887050':('9b38f51b6e512b26e8e0c985bdfa76f6dcb3cb7fc8ca748bd62c81cd13721a35','f9efe20af870738bc8b86eda8ba749fba65e409dee45c648c6f3d6bcdde530ea'),
    '05293013AC':('f3f8adc83cd7c679e9804d3102dcecaf85db020327dfb026f52eb34ef569b586','812e5766f0c9d1e02f13c47ab310848e6d27771dc1340986216eef78642141fb'),
    '04887051':('c78b900960d43f4436d1d6136825fa66335ca82c84e87ab406f372349fc0ab6e','71fb45b9b157d06e57cae12d9a5dea1a2a1719b0c7671cba4d36ea27b96b3f88'),
    '05293014AC':('c4d6776b14194c586ffb62dbc900bb924b7ee1b866ce234c1695ddaf7f8fbc5d','77d336b2aad751df7da26ad8644423b77acad175f7929f68b22a236f53d154e3'),
}
PROFILE={'04887050':(0x77,0x133,0x1BE16,0x1BE1C), '05293013AC':(0x78,0x163,0x1E75C,0x1E762)}
DIAG=('MilFaultCount','FreezeFrameFault','DiagStatusFlags')
LIMIT=PREFIX_LOOPS+13*256
RAM=0xF8000

def sha(b): return hashlib.sha256(b).hexdigest()
def digest(obj): return sha(json.dumps(obj,sort_keys=True,separators=(',',':')).encode())
def load(path):
    assert sha(path.read_bytes())==AGING_SHA,'13A runner identity'
    spec=importlib.util.spec_from_file_location('aging13a',path)
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod

def prepare(aging,base):
    assert base.ROMS=={'05293013AC':aging.ROMS['05293013AC']}
    base.ROMS=dict(aging.ROMS)
    base.STOCK_OPTIONS0324.update({'04887051':0x32,'05293014AC':0x72})

def qualify(aging,base,fixture,image,pn,parent,emit):
    eq=fixture.labels(parent); entry,off,table=aging.LAYOUT[parent]; ret=entry+0x50
    main,tail=base.MAIN_TAIL[parent]; rf,names=fixture.fault_rows(image,parent)
    mem,bits,success,reject=PROFILE[parent]
    offsets=tuple(eq[k] for k in aging.FIELDS)
    assert offsets==tuple(range(off,off+6))
    row=next(a for a,n in names.items() if n=='P1495'); mask,delta=image[row+4:row+6]
    assert image[row]==0xB7 and mask==0x80 and delta==0x17
    Original=fixture.Bench; instances=[]; ages=[]; reports=[]; samples=[]; prefix=[]
    class Trace(Original):
        def __init__(self,*a,**kw):
            self.age_enabled=False; self.age_pending={}; self.report_pending={}; self.previous={}; self.loop=0; self.trace_pc=None
            super().__init__(*a,**kw); instances.append(self)
        def slots(self): return [self.ram_byte(a) for a in offsets]
        def wb(self,a,v):
            address=a&0xFFFFF; event=self.age_pending.get(len(self.isr_stack)) if self.age_enabled else None
            if event is None or not RAM+off<=address<RAM+off+6: return super().wb(a,v)
            before=self.mem[address]; result=super().wb(a,v); after=self.mem[address]
            if before!=after: event['writes'].append({'clock':self.clk,'pc':self.trace_pc,'offset':address-RAM,'before':before,'after':after})
            return result
        def step(self,pc):
            if not self.age_enabled: return super().step(pc)
            depth=len(self.isr_stack); self.trace_pc=pc
            if pc==entry:
                assert depth not in self.age_pending
                e={'loop':self.loop,'clock':self.clk,'depth':depth,'caller':self.previous.get(depth),'counter':self.ram_byte(eq['MainLoopCounter']),'phase':self.ram_byte(eq['MainLoopPhaseMask']),'before':self.slots(),'writes':[]}
                self.age_pending[depth]=e; ages.append(e)
            if pc==ret and depth in self.age_pending:
                e=self.age_pending.pop(depth); e.update(after=self.slots(),exit_clock=self.clk,return_pc=pc)
                before=e['before']; thresholds={}
                if before[5]:
                    a=table+10*before[4]; assert a+10<=len(image) and image[a]==before[4],('work descriptor',before)
                    thresholds[before[4]]=image[a+1]
                e['thresholds']=thresholds; e['expected']=list(aging.expected(before,thresholds)); emit(json.dumps({'age':e},sort_keys=True))
            if pc==rf:
                assert depth not in self.report_pending
                e={'loop':self.loop,'clock':self.clk,'row':self.iy,'name':names.get(self.iy,'unknown'),'before':self.slots(),'depth':depth,'caller':self.previous.get(depth)}
                self.report_pending[depth]=e; reports.append(e)
            if pc in (success,reject) and depth in self.report_pending:
                e=self.report_pending.pop(depth); e.update(after=self.slots(),exit_clock=self.clk,exit_pc=pc)
                emit(json.dumps({'report':e},sort_keys=True))
            super().step(pc)
            self.previous[depth]={'pc':pc,'next_pc':self.pk<<16|self.pc,'mn':self.ins.mn}; self.trace_pc=None
    fixture.Bench=Trace
    try: baseline=base.execute(image,pn,parent,'early',0x032F,emit)
    finally: fixture.Bench=Original
    assert len(instances)==1; cpu=instances[0]
    baseline['faults']=dict(baseline['faults']); b_hash=digest(baseline)
    assert b_hash==BASELINES[pn][0],('initial baseline mismatch',b_hash)
    assert cpu.ram_byte(eq['MainLoopCounter'])==1
    cpu.age_enabled=True; error=None; prefix_hash=None; prefix_13b_hash=None
    checked_ages=0; checked_reports=0; target_expiry=None; stop_reason='BUDGET_EXHAUSTED'; target_changes=[]
    try:
        for i in range(1,LIMIT+1):
            cpu.loop=i
            assert cpu.run(cpu.clk+base.FSYS,stop_pc=tail),('tail timeout',i)
            assert cpu.run(cpu.clk+base.FSYS,stop_pc=main),('main timeout',i)
            assert not cpu.isr_stack and not cpu.div_overflows and not cpu.age_pending and not cpu.report_pending
            pending=cpu.slots(); count=cpu.ram_byte(eq['MainLoopCounter'])
            sample={'loop':i,'clock':cpu.clk,'counter':count,'phase':cpu.ram_byte(eq['MainLoopPhaseMask']),'pending':pending[:4],'diag':[cpu.ram_byte(eq[k]) for k in DIAG],'bits':[bool(cpu.ram_byte(mem+delta)&mask),bool(cpu.ram_byte(bits+delta)&mask)]}
            samples.append(dict(sample,work=pending[4:])); emit(json.dumps({'sample':samples[-1]},sort_keys=True))
            assert count==(1+i)&255,('counter sequence',i,count)
            if i<=52: prefix.append(sample)
            if i==52:
                prefix_hash=digest(prefix); assert prefix_hash==BASELINES[pn][1],('52-loop historical prefix mismatch',prefix_hash)
                emit('52-loop historical prefix PASS '+pn)
            for e in ages[checked_ages:]:
                caller=e['caller']
                assert e['loop']==127+256*checked_ages and e['counter']==0x80 and e['depth']==0
                assert caller and caller['mn']=='JSR' and caller['pc']==({'04887050':0x0D170,'05293013AC':0x0D2B0}[parent]) and caller['next_pc']==entry
                assert e['after']==e['expected'],('natural age transition',e)
                state=list(e['before'])
                for w in e['writes']:
                    j=w['offset']-off; assert 0<=j<6 and entry<=w['pc']<=ret and state[j]==w['before']; state[j]=w['after']
                assert state==e['after'],('age write replay',state,e)
                checked_ages+=1
                emit('AGE %s loop=%d before=%s after=%s'%(pn,i,e['before'],e['after']))
                if i>PREFIX_LOOPS and e['before'][1]==TARGET_ID and e['before'][3]==1 and e['after'][1]==e['after'][3]==0:
                    target_expiry=e
            assert len(ages)==max(0,1+(i-127)//256),('age schedule',i,len(ages))
            if i==PREFIX_LOOPS:
                prefix_13b_hash=digest({'samples':samples,'ages':ages,'reports':reports})
                assert prefix_13b_hash==PREFIX_13B[pn],('13B exact prefix mismatch',prefix_13b_hash)
                assert pending[1]==TARGET_ID and pending[3]==13
                emit('13B exact 255-loop prefix PASS '+pn)
            if i>PREFIX_LOOPS:
                for e in reports[checked_reports:]:
                    if e['before'][1]==TARGET_ID and e['before'][1:4:2]!=e['after'][1:4:2]:
                        target_changes.append(e)
                if target_expiry is not None:
                    stop_reason='TARGET_NATURAL_EXPIRY'
                elif any(e['after'][1]!=TARGET_ID for e in target_changes) or pending[1]!=TARGET_ID:
                    stop_reason='TARGET_LEFT_SLOT_WITHOUT_OBSERVED_AGING_EXPIRY'
                if stop_reason!='BUDGET_EXHAUSTED':
                    emit('STOP '+pn+' '+stop_reason+' loop='+str(i))
                    break
            checked_reports=len(reports)
        assert prefix_13b_hash==PREFIX_13B[pn]
        assert checked_ages==len(ages)
    except Exception as exc: error=repr(exc); emit(traceback.format_exc())
    finally: cpu.age_enabled=False
    decrements=sum(1 for e in ages if 'after' in e for j in (0,1) if e['before'][j] and e['after'][j+2]==((e['before'][j+2]-1)&255))
    expiries=sum(1 for e in ages if 'after' in e for j in (0,1) if e['before'][j] and not e['after'][j])
    return {'baseline':baseline,'baseline_sha256':b_hash,'prefix_sha256':prefix_hash,'prefix_13b_sha256':prefix_13b_hash,'samples':samples,'ages':ages,'reports':reports,'decrements':decrements,'expiries':expiries,'target_expiry':target_expiry,'target_report_changes':target_changes,'stop_reason':stop_reason,'new_loops':max(0,len(samples)-PREFIX_LOOPS),'new_ages':sum(e['loop']>PREFIX_LOOPS for e in ages),'status':'FAIL' if error else 'PASS' if target_expiry is not None else 'PARTIAL','error':error,'coverage':'natural_target_expiry' if target_expiry is not None else 'bounded_observation_only'}

def main():
    assert __debug__
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--aging',type=Path,required=True); p.add_argument('--base',type=Path,required=True); p.add_argument('--stock',type=Path); p.add_argument('--rom-dir',type=Path,action='append',default=[]); p.add_argument('--output',type=Path,required=True); a=p.parse_args(); a.output.mkdir(parents=True,exist_ok=True)
    result={'id':TASK,'status':'BLOCKED','planned':4,'passed':0,'additive_native_pass':0,'limit':LIMIT,'python':platform.python_version(),'cases':[]}
    with tempfile.TemporaryDirectory(prefix='b01_dtc_13c_') as td:
        work=Path(td); log=work/'full.log'
        with log.open('w',encoding='utf-8',buffering=1) as f:
            def emit(s):
                f.write(str(s)+'\n')
                if not str(s).startswith('{'): print(s,flush=True)
            try:
                sys.dont_write_bytecode=True; aging=load(a.aging); base=aging.load_base(a.base); prepare(aging,base)
                roots=base.candidates(a); repo,pin=base.find_stock(roots); assert pin==aging.PIN; result['stock_pin']=pin
                copy=work/'stock'; v=base.export_snapshot(repo,pin,copy,emit); assert sha('\n'.join(k+' '+v[k] for k in sorted(v)).encode())==aging.MANIFEST; result['verified_files']=v
                sys.path.insert(0,str(copy/'tools')); import crank_cam_fixture as fixture
                for pn,(parent,h) in aging.ROMS.items():
                    c={'rom':pn,'parent':parent,'status':'BLOCKED'}; emit('BEGIN '+pn)
                    try:
                        image,source=base.locate_or_rebuild(pn,h,roots,repo,copy,emit) if pn==parent else base.locate(pn,h,[*roots,repo]); assert len(image)==131072 and sha(image)==h
                        c.update(rom_sha256=h,source=source,status='FAIL'); c.update(qualify(aging,base,fixture,image,pn,parent,emit))
                    except Exception as exc: c['error']=repr(exc); emit(traceback.format_exc())
                    result['cases'].append(c); emit('CASE %s %s loops=%d ages=%d decrements=%d expiries=%d'%(pn,c['status'],len(c.get('samples',[])),len(c.get('ages',[])),c.get('decrements',0),c.get('expiries',0)))
                result['passed']=sum(c['status']=='PASS' for c in result['cases']); result['status']='PASS' if result['passed']==4 else 'PARTIAL' if any(c['status'] in ('PASS','PARTIAL') for c in result['cases']) else 'BLOCKED_OR_FAIL'
            except Exception as exc: result['error']=repr(exc); emit(traceback.format_exc())
            emit('SUMMARY %s %d/4 additive_native_pass=0'%(result['status'],result['passed']))
        result.update(log_sha256=sha(log.read_bytes()),runner_sha256=sha(Path(__file__).read_bytes()),aging_sha256=sha(a.aging.read_bytes()),base_sha256=sha(a.base.read_bytes()))
        out=a.output/('B01_DTC_PENDING_AGING_13C_NATIVE_'+datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%f')+'.zip')
        with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
            z.writestr('result.json',json.dumps(result,indent=2)); z.write(log,'full.log'); z.write(Path(__file__),'runner.py'); z.write(a.aging,'aging_runner.py'); z.write(a.base,'base_runner.py')
        print('RESULT ZIP:',out,flush=True)
    return int(result['status']!='PASS')

if __name__=='__main__': sys.exit(main())
