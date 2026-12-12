#!/usr/bin/env python3
"""14B: natural P1495 freeze-frame capture provenance, no frame injection."""
import argparse, hashlib, importlib.util, json, platform, sys, tempfile, traceback, zipfile
from pathlib import Path
from datetime import datetime, timezone

TASK='B01-DTC-FREEZE-FRAME-14B'
AGING_SHA='76044103451a06a51c62de102f3b6a0decebfea071c94b66cb478e673e174cf7'
BASELINES={
    '04887050':('9b38f51b6e512b26e8e0c985bdfa76f6dcb3cb7fc8ca748bd62c81cd13721a35','f9efe20af870738bc8b86eda8ba749fba65e409dee45c648c6f3d6bcdde530ea'),
    '05293013AC':('f3f8adc83cd7c679e9804d3102dcecaf85db020327dfb026f52eb34ef569b586','812e5766f0c9d1e02f13c47ab310848e6d27771dc1340986216eef78642141fb'),
    '04887051':('c78b900960d43f4436d1d6136825fa66335ca82c84e87ab406f372349fc0ab6e','71fb45b9b157d06e57cae12d9a5dea1a2a1719b0c7671cba4d36ea27b96b3f88'),
    '05293014AC':('c4d6776b14194c586ffb62dbc900bb924b7ee1b866ce234c1695ddaf7f8fbc5d','77d336b2aad751df7da26ad8644423b77acad175f7929f68b22a236f53d154e3'),
}
PROFILE={'04887050':(0x77,0x133,0x1BE16,0x1BE1C), '05293013AC':(0x78,0x163,0x1E75C,0x1E762)}
DIAG=('MilFaultCount','FreezeFrameFault','DiagStatusFlags')
LIMIT=52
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

CAPTURE={'04887050':(0x1F85A,0x1F8D0,0xCF,0x1232A,0xE400),
         '05293013AC':(0x1F904,0x1F99A,0xD7,0x1224E,0xE500)}
CONFIRM={'04887050':(14136870,14137308,14312298),
         '04887051':(14137682,14138120,14312450),
         '05293013AC':(14143796,14145160,14318854),
         '05293014AC':(14142928,14144292,14318678)}
DIRECT={2:'FuelSystemStatusPid',3:'FuelSystem529',4:'LoadValue',
        6:'ShortTermTrim1',7:'O2AdaptValue1',8:'ShortTermTrim2',
        9:'O2AdaptValue2',11:'ManifoldVacuum',12:'EngineRpm',13:'VehicleSpeed'}

def classify_capture(e):
    a,b=e['args'][:2]; before=e['before']
    return ('rejected' if a>=5 or a<=before[0] else
            'priority_only' if b==before[1] else 'full')

def validate_capture(e,eq,off,scale,lookup,parent):
    mode=classify_capture(e); ins=e['instructions']
    writes=[(i,w) for i,t in enumerate(ins) for w in t['writes']]
    offsets=[w['address']-RAM-off for i,w in writes]
    expected=list(e['before'])
    for i,w in writes:
        j=w['address']-RAM-off
        assert 0<=j<14 and expected[j]==w['before']
        expected[j]=w['after']
    assert expected==e['after'],'payload write replay'
    if mode!='full':
        assert offsets==([] if mode=='rejected' else [0]),(mode,offsets)
        if mode=='priority_only': assert expected[0]==e['args'][0]
        return mode,{}
    assert sorted(offsets)==list(range(14)),('full frame stores',offsets)
    assert expected[:2]==e['args'][:2]
    # Every direct field must have a preceding source load of the exact byte.
    by_offset={w['address']-RAM-off:(i,w) for i,w in writes}
    provenance={}
    for j,name in DIRECT.items():
        i,w=by_offset[j]; prior=ins[i-1]; store=ins[i]
        assert prior['mn'] in ('LDAA','LDAB') and store['mn'] in ('STAA','STAB')
        assert prior['mn'][-1]==store['mn'][-1]
        address=RAM+eq[name]
        assert [v for a,v in prior['reads'] if a==address]==[w['after']],(j,name,prior,w)
        assert store['regs'][0 if store['mn']=='STAA' else 1]==w['after']
        provenance[str(j)]={'source':name,'address':address,'value':w['after'],'load_pc':prior['pc'],'store_pc':store['pc']}
    assert parent=='05293013AC','target full-frame validation is B special path only'
    assert e['args'][2]==0xF006 and any(t['pc']==0x1F93A for t in ins)
    pointer_reads=[(a,v) for t in ins if 0x1F904<=t['pc']<0x1F93A for a,v in t['reads'] if a in (0x1F016,0x1F017)]
    assert pointer_reads==[(0x1F016,0xF1),(0x1F017,0x32)],pointer_reads
    i,w=by_offset[10]; j=next(j for j,t in enumerate(ins) if t['pc']==scale)
    assert ins[j-1]['mn']=='JSR' and ins[j-2]['mn']=='LDAA'
    raw=ins[j]['regs'][0]
    assert [v for a,v in ins[j-2]['reads'] if a==RAM+eq['MapRaw']]==[raw]
    value=min(255,(244*raw+0x15DC)//256)
    assert j<i and ins[i]['regs'][0]==w['after']==value
    provenance['10']={'source':'RawScaleF4(MapRaw)','input':raw,'value':value,'store_pc':ins[i]['pc'],'descriptor_pointer':0xF132}
    i,w=by_offset[5]; j=next(j for j,t in enumerate(ins) if t['pc']==lookup)
    raw=ins[j]['regs'][0]; table=ins[j]['regs'][2]
    assert any(t['mn']=='LDAA' and [v for a,v in t['reads'] if a==RAM+eq['CoolantRaw']]==[raw] for t in ins[:j])
    ctl=[v for t in ins[:j] for a,v in t['reads'] if a==RAM+eq['IoCtl12']]
    assert len(ctl)==1 and table==(0x4024 if ctl[0]&8 else 0x4034)
    assert j<i and ins[i-1]['mn']=='RTS' and ins[i]['regs'][0]==w['after']
    provenance['5']={'source':'Lookup2D(CoolantRaw)','input':raw,'table':table,'value':w['after'],'store_pc':ins[i]['pc'],'qualification':'observed lookup result, not independent interpolation oracle'}
    provenance['0']={'source':'input A','value':expected[0]}
    provenance['1']={'source':'input B','value':expected[1]}
    assert len(provenance)==14
    return mode,provenance

def qualify(aging,base,fixture,image,pn,parent,emit):
    eq=fixture.labels(parent); entry,end,off,scale,lookup=CAPTURE[parent]
    main,tail=base.MAIN_TAIL[parent]; rf,names=fixture.fault_rows(image,parent)
    mem,bits,success,reject=PROFILE[parent]
    offsets=tuple(eq[k] for k in aging.FIELDS)
    row=next(a for a,n in names.items() if n=='P1495')
    mask,delta=image[row+4:row+6]
    assert image[row]==0xB7 and mask==0x80 and delta==0x17
    assert eq['FreezeFrame00']==off and eq['FreezeFrame0D']==off+13
    Original=fixture.Bench; instances=[]; captures=[]; reports=[]; samples=[]
    class Trace(Original):
        def __init__(self,*a,**kw):
            self.active_frames={}; self.active_targets={}; self.prev={}; self.record=None; self.loop=0
            super().__init__(*a,**kw); instances.append(self)
        def frame(self): return list(self.mem[RAM+off:RAM+off+14])
        def regs(self): return [self.a,self.b,self.ix,self.iy,self.e,self.xk,self.yk]
        def rb(self,a):
            v=super().rb(a)
            if self.record is not None: self.record['reads'].append([a&0xFFFFF,v])
            return v
        def wb(self,a,v):
            address=a&0xFFFFF
            if not RAM+off<=address<RAM+off+14: return super().wb(a,v)
            old=self.mem[address]; result=super().wb(a,v)
            w={'address':address,'before':old,'after':self.mem[address]}
            if self.record is not None: self.record['writes'].append(w)
            elif self.active_frames:
                for e in self.active_frames.values(): e['external_writes'].append(w)
            return result
        def step(self,pc):
            depth=len(self.isr_stack)
            if pc==rf and self.iy==row:
                assert depth not in self.active_targets
                e={'clock':self.clk,'loop':self.loop,'before':self.frame(),'row':self.iy}
                reports.append(e); self.active_targets[depth]=e
            if pc in (success,reject) and depth in self.active_targets:
                e=self.active_targets.pop(depth); e.update(exit_clock=self.clk,exit_pc=pc,after=self.frame())
                emit(json.dumps({'target_report':e},sort_keys=True))
            if pc==entry:
                assert depth not in self.active_frames
                target=self.active_targets.get(depth)
                e={'clock':self.clk,'loop':self.loop,'depth':depth,'caller':self.prev.get(depth),
                   'target_report_clock':target['clock'] if target else None,
                   'args':self.regs(),'before':self.frame(),'instructions':[],'external_writes':[]}
                self.active_frames[depth]=e; captures.append(e)
            if pc==end and depth in self.active_frames:
                e=self.active_frames.pop(depth); e.update(after=self.frame(),exit_clock=self.clk,epilogue_pc=pc)
                emit(json.dumps({'capture':e},sort_keys=True))
            e=self.active_frames.get(depth)
            self.record={'pc':pc,'clock':self.clk,'regs':self.regs(),'reads':[],'writes':[]} if e is not None else None
            super().step(pc)
            if self.record is not None:
                self.record.update(mn=self.ins.mn,next_pc=self.pk<<16|self.pc)
                e['instructions'].append(self.record)
            self.record=None
            self.prev[depth]={'pc':pc,'mn':self.ins.mn,'next_pc':self.pk<<16|self.pc}
    fixture.Bench=Trace
    try: baseline=base.execute(image,pn,parent,'early',0x032F,emit)
    finally: fixture.Bench=Original
    assert len(instances)==1; cpu=instances[0]
    baseline['faults']=dict(baseline['faults']); b_hash=digest(baseline)
    assert b_hash==BASELINES[pn][0],('baseline regression',b_hash)
    error=None; mode='unobserved'; provenance={}; selected=[]; prefix_hash=None
    try:
        for i in range(1,LIMIT+1):
            cpu.loop=i
            assert cpu.run(cpu.clk+base.FSYS,stop_pc=tail),('tail timeout',i)
            assert cpu.run(cpu.clk+base.FSYS,stop_pc=main),('main timeout',i)
            assert not cpu.isr_stack and not cpu.div_overflows and not cpu.active_frames and not cpu.active_targets
            sample={'loop':i,'clock':cpu.clk,'counter':cpu.ram_byte(eq['MainLoopCounter']),
                    'phase':cpu.ram_byte(eq['MainLoopPhaseMask']),'pending':[cpu.ram_byte(a) for a in offsets[:4]],
                    'diag':[cpu.ram_byte(eq[k]) for k in DIAG],
                    'bits':[bool(cpu.ram_byte(mem+delta)&mask),bool(cpu.ram_byte(bits+delta)&mask)]}
            samples.append(sample); emit(json.dumps({'sample':sample},sort_keys=True))
        prefix_hash=digest(samples)
        assert prefix_hash==BASELINES[pn][1],('52-loop historical prefix mismatch',prefix_hash)
        begin,finish,boundary=CONFIRM[pn]
        assert cpu.clk==boundary and samples[-1]['bits']==[True,True]
        hit=[e for e in reports if e['clock']==begin]
        assert len(hit)==1 and hit[0]['exit_clock']==finish and hit[0]['exit_pc']==success
        selected=[e for e in captures if e['target_report_clock']==begin]
        if parent=='04887050':
            assert image[row+3]==0x83 and not selected and hit[0]['before']==hit[0]['after']
            mode='target_capture_not_called'
        else:
            assert image[row+3]==0xC3 and len(selected)==1
            e=selected[0]
            assert e['depth']==0 and e['args'][:3]==[3,0xB7,0xF006] and begin<e['clock']<e['exit_clock']<finish
            assert e['caller']['mn']=='JSR' and rf<=e['caller']['pc']<success and e['caller']['next_pc']==entry
            assert not e['external_writes']
            mode,provenance=validate_capture(e,eq,off,scale,lookup,parent)
            assert e['after']==hit[0]['after']
            emit(json.dumps({'target_provenance':provenance,'mode':mode},sort_keys=True))
    except Exception as exc: error=repr(exc); emit(traceback.format_exc())
    return {'baseline':baseline,'baseline_sha256':b_hash,'prefix_sha256':prefix_hash,
            'samples':samples,'target_reports':reports,'captures':captures,'selected_capture_count':len(selected),
            'mode':mode,'provenance':provenance,'final_frame':cpu.frame(),'error':error,
            'status':'FAIL' if error else 'PASS' if mode in ('full','target_capture_not_called') else 'PARTIAL'}

def main():
    assert __debug__
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--aging',type=Path,required=True); p.add_argument('--base',type=Path,required=True); p.add_argument('--stock',type=Path); p.add_argument('--rom-dir',type=Path,action='append',default=[]); p.add_argument('--output',type=Path,required=True); a=p.parse_args(); a.output.mkdir(parents=True,exist_ok=True)
    result={'id':TASK,'status':'BLOCKED','planned':4,'passed':0,'additive_native_pass':0,'limit':LIMIT,'python':platform.python_version(),'cases':[]}
    with tempfile.TemporaryDirectory(prefix='b01_dtc_14b_') as td:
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
                    result['cases'].append(c); emit('CASE %s %s loops=%d captures=%d mode=%s'%(pn,c['status'],len(c.get('samples',[])),len(c.get('captures',[])),c.get('mode','unobserved')))
                result['passed']=sum(c['status']=='PASS' for c in result['cases']); result['status']='PASS' if result['passed']==4 else 'PARTIAL' if any(c['status'] in ('PASS','PARTIAL') for c in result['cases']) else 'BLOCKED_OR_FAIL'
            except Exception as exc: result['error']=repr(exc); emit(traceback.format_exc())
            emit('SUMMARY %s %d/4 additive_native_pass=0'%(result['status'],result['passed']))
        result.update(log_sha256=sha(log.read_bytes()),runner_sha256=sha(Path(__file__).read_bytes()),aging_sha256=sha(a.aging.read_bytes()),base_sha256=sha(a.base.read_bytes()))
        out=a.output/('B01_DTC_FREEZE_FRAME_14B_NATIVE_'+datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%f')+'.zip')
        with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
            z.writestr('result.json',json.dumps(result,indent=2)); z.write(log,'full.log'); z.write(Path(__file__),'runner.py'); z.write(a.aging,'aging_runner.py'); z.write(a.base,'base_runner.py')
        print('RESULT ZIP:',out,flush=True)
    return int(result['status']!='PASS')

if __name__=='__main__': sys.exit(main())
