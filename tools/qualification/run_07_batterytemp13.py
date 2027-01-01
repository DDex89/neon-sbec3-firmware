#!/usr/bin/env python3
"""Exact 05269854, opt-in raw mux code experiment, no hardware or stock edit.
Usage: python run_07_batterytemp13.py --pinned-local <root> <output-directory>
"""
import argparse, hashlib, json, sys, zipfile, datetime, platform
from pathlib import Path
from collections import Counter

BASE='c1c27611af370f5a1e6a0342215c2caac6e066d6'
ROM='aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38'
PINS={'tools/cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085',
 'tools/cpu16sim.py':'6d3b53e241085d4f686af59a06cb5a3c05315d37',
 'tools/cpu16frames.py':'2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7',
 'tools/cpu16_isa.json':'7cc7427ae08bd042e4ec007aab8f3458257d5742',
 'tools/crank_cam_fixture.py':'095e72114092887429cb8c0abbbee068cd15514f',
 'src/05269854/bank0.asm':'a29905d26d99f79d36cf41ae991b0f764dea5b11',
 'src/05269854/bank1.asm':'d52ae25c07425b84b3b70d4dba4e6aa60cfc4d26',
 'src/05269854/00_equates.asm':'e510d3e87bda0bd149d810dd883fd147888086f1',
 'third_party/ecu-test-bench/NEON_420A_CANDIDATE_01.json':'47399df4e92b60eaaba2f3d7fe7594f48b8c7c9c'}
FSYS=16777216
CODES=[16,128,240,0,255]
SELECTED={0x10fd0,0x10fd4,0x11fde,0x1201c,0x12024,0x12028,0x1202e,0x12036,0x1203a,0x12044,0x1204a,0x1204c,0x12050,0x12174,0x12178,0x1217e}
WATCH={0xf8316,0xf8315,0xf8415}
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def req(ok,msg):
    if not ok:raise AssertionError(msg)
def lookup(image,table,x):
    n,flags=image[table:table+2];req(flags==128 and n>0,'table format')
    pts=[tuple(image[table+2+i*2:table+4+i*2]) for i in range(n)]
    req(all(a[0]<b[0] for a,b in zip(pts,pts[1:])),'table order')
    if x<=pts[0][0]:return pts[0][1]
    if x>=pts[-1][0]:return pts[-1][1]
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        if x0<=x<=x1:
            mag=abs(y1-y0)*(x-x0)//(x1-x0)
            return y0+(mag if y1>=y0 else -mag)
    raise AssertionError('lookup domain')
def snapshot(c):
    return dict(clock=c.clk,steps=c.steps,pc=(c.pk<<16)|c.pc,ccr=c.ccr(),a=c.a,b=c.b,e=c.e,ix=c.ix,iy=c.iy,iz=c.iz,sp=c.sp,
                raw=c.ram_byte(0x316),processed=c.ram_byte(0x315),correction=c.ram_byte(0x415),adc_sel=c.adc_sel,
                memory_sha256=sha(bytes(c.mem)),faults=dict(c.faults),cam_errors=c.cam_err_events,div_overflows=c.div_overflows.copy())
def experiment(root,output):
    image=(root/'05269854.bin').read_bytes();req(len(image)==131072 and sha(image)==ROM,'ROM pin')
    req(all(blob((root/p).read_bytes())==v for p,v in PINS.items()),'source pins')
    sys.path.insert(0,str(root/'tools'))
    from crank_cam_fixture import Bench,Timeline,labels,apply_image_profile,adc_mux
    from cpu16 import decode
    eq=labels('05269854');req(apply_image_profile(image,eq),'image profile')
    req(adc_mux(image,'05269854',eq)[(1,4)]=='$0316','unresolved raw mux key')
    decodes={hex(p):str(decode(image,p)) for p in sorted(SELECTED)}
    events=[];watched=[];pending=None
    class Trace(Bench):
        enabled=False;pass_index=-1;current=None
        def step(self,pc):
            self.current=pc
            if self.enabled and pc in SELECTED:
                row=dict(pass_index=self.pass_index,pc=pc,clock=self.clk,a=self.a,b=self.b,ix=self.ix,e=self.e,
                         raw=self.ram_byte(0x316),processed=self.ram_byte(0x315),correction=self.ram_byte(0x415),
                         ccr=self.ccr(),mux=self.adc_sel,accesses=[],queries=[])
                self.record=row
            else:self.record=None
            super().step(pc)
            if self.record is not None:
                self.record.update(after_a=self.a,after_b=self.b,after_ccr=self.ccr(),next_pc=(self.pk<<16)|self.pc,
                                   after_raw=self.ram_byte(0x316),after_processed=self.ram_byte(0x315),after_correction=self.ram_byte(0x415))
                events.append(self.record)
            self.record=None;self.current=None
        def rb(self,a):
            v=super().rb(a)
            if self.enabled and getattr(self,'record',None) is not None:self.record['accesses'].append(['r',a&0xfffff,v])
            return v
        def wb(self,a,v):
            super().wb(a,v);a&=0xfffff;v&=255
            if self.enabled and a in WATCH:watched.append(dict(pass_index=self.pass_index,pc=self.current,clock=self.clk,address=a,value=v,memory=self.mem[a]))
            if self.enabled and getattr(self,'record',None) is not None:self.record['accesses'].append(['w',a,v])
        def adc_value(self,ch):
            v=super().adc_value(ch)
            if self.enabled and getattr(self,'record',None) is not None:self.record['queries'].append([ch,self.adc_sel,v])
            return v
    def run(traced):
        cls=Trace if traced else Bench
        c=cls(image,eq,{'crank':1,'cam':1},[],Timeline([(0,800),(720,800)],FSYS),500,{},FSYS)
        c.div_policy='halt';req(c.boot(FSYS//2)==0xd0ae,'MainLoop')
        init=snapshot(c)
        if traced:c.enabled=True
        passes=[]
        for i in range(8*len(CODES)):
            code=CODES[i//8];c.adc_in['$0316']=code
            if traced:c.pass_index=i
            begin=c.clk;c.run(begin+1)
            req(c.run(begin+FSYS,stop_pc=0xd0ae),'MainLoop bound')
            passes.append(dict(index=i,requested=code,**snapshot(c)))
        req(not c.div_overflows and not c.cam_err_events,'model faults')
        req(bytes(c.mem[:len(image)])==image,'ROM immutable')
        return dict(initial=init,passes=passes)
    traced=run(True);print('traced 40 passes',flush=True)
    reference=run(False);print('untraced 40 passes',flush=True)
    req(traced==reference,'trace/reference mismatch')
    req(all(w['value']==w['memory'] for w in watched),'write value')
    mux=[];tables=[];stores=Counter();faults=Counter();clamp=[]
    for j,r in enumerate(events):
        p=r['pc']
        if p==0x10fd0 and r['mux']==4:
            req(r['queries']==[[1,4,CODES[r['pass_index']//8]]],'raw query')
            s=events[j+1];req(s['pc']==0x10fd4 and s['accesses']==[['w',0xf8316,r['after_b']]],'raw publication')
            mux.append([r['pass_index'],r['after_b']])
        if p==0x12024:
            req(r['ix'] in (0x403e,0x4054),'raw table selection')
            # JSR result is observed at the following selected SUBB instruction.
            q=events[j+1];req(q['pc']==0x12028,'lookup return missing')
            expected=lookup(image,r['ix'],r['a'])
            req(q['a']==q['b']==expected,'raw table oracle')
            tables.append(dict(pass_index=r['pass_index'],raw=r['a'],table=hex(r['ix']),lookup=expected,old=q['processed']))
        if p==0x1203a or p==0x12044:faults[hex(r['a'])+'@'+hex(r['pc'])]+=1
        if p==0x1204c:
            req(r['accesses']==[['w',0xf8315,r['a']]] and r['after_processed']==r['a'],'processed publication')
            stores[r['a']]+=1
        if p==0x12174:
            q=events[j+1];req(q['pc']==0x12178 and q['a']==lookup(image,0x4064,r['a']),'correction lookup')
            clamp.append([r['pass_index'],r['a'],q['a'],max(216,q['a'])])
        if p==0x1217e:
            req(r['accesses']==[['w',0xf8415,r['a']]] and r['after_correction']==r['a'],'correction publication')
    req(sorted(v for _,v in mux)==sorted(CODES),'natural selector coverage')
    # A MainLoop boundary may see another writer, or the branch can skip the correction.
    # Match the actual call-return-publication sequence instead of imposing a pass count.
    corr_by_pass={c[0]:c for c in clamp}
    corr_store={r['pass_index']:r for r in events if r['pc']==0x1217e}
    req(len(corr_by_pass)==len(clamp)==len(corr_store) and set(corr_by_pass)==set(corr_store) and clamp,'correction presence')
    req(all(c[3]==corr_store[c[0]]['a']==corr_store[c[0]]['after_correction'] for c in clamp),'actual correction sequence')
    boundary_matches=sum(c[3]==traced['passes'][c[0]]['correction'] for c in clamp)
    lookup_store={t['pass_index']:t for t in tables}
    proc_store={r['pass_index']:r for r in events if r['pc']==0x1204c}
    proc_reads={r['pass_index']:r for r in events if r['pc']==0x12050}
    fault_default={r['pass_index'] for r in events if r['pc']==0x1204a}
    req(len(lookup_store)==len(tables),'lookup per pass')
    transitions=[]
    for i,t in sorted(lookup_store.items()):
        target,old=t['lookup'],t['old']
        expect=(target-1)&255 if target<old else ((target+1)&255 if target-old>=3 else old)
        wrote=target<old or target-old>=3
        req((i in proc_store)==wrote,'processed store admission')
        req(proc_reads[i]['processed']==expect,'processed update oracle')
        transitions.append(dict(pass_index=i,raw=t['raw'],looked_up=target,old=old,expected=expect,stored=wrote))
    for i in fault_default:
        req(proc_store[i]['a']==190 and proc_store[i]['after_processed']==190,'invalid code default')
    print('correction publications',len(clamp),'boundary matches',boundary_matches,'normal lookups',len(tables),'fault default',len(fault_default),flush=True)
    result=dict(status='NATIVE_BATTERYTEMP13_SCOPED_PASS',source_pin=BASE,rom_sha256=ROM,source_pins=PINS,runner_sha256=sha(Path(__file__).read_bytes()),
      fixture='exact historical Bench, no crank/cam edges, after-reset raw $0316 input only, natural 8-loop selector cadence',
      digital_codes=CODES,passes=40,traced_and_untraced_sessions=2,trace_boundary_equal=40,native_executions=2,
      physical='DEFERRED',acquisition_identity='UNKNOWN',additive_global_coverage=0,raw_mux_publications=mux,lookups=tables,
      processed_stores=dict(stores),fault_calls=dict(faults),default_fault_passes=sorted(fault_default),processed_transitions=transitions,correction_checks=clamp,correction_boundary_matches=boundary_matches,selected_records=len(events),watched_writes=len(watched),
      selected_decodes=decodes,table_points={hex(t):[list(image[t+2+i*2:t+4+i*2]) for i in range(image[t])] for t in (0x403e,0x4054,0x4064)},
      environment=platform.platform()+' '+sys.version)
    data=dict(result=result,trace=traced,reference=reference,selected_events=events,watched=watched)
    payload={'summary.json':json.dumps(result,indent=2).encode(),'observations.json':json.dumps(data,indent=2).encode(),'runner.py':Path(__file__).read_bytes()}
    path=output/('07_BATTERYTEMP13_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.zip')
    with zipfile.ZipFile(path,'x',zipfile.ZIP_DEFLATED) as z:
        for k,v in payload.items():z.writestr(k,v)
        z.writestr('SHA256SUMS.txt',''.join(sha(v)+'  '+k+'\n' for k,v in sorted(payload.items())))
    print(result['status'],path,sha(path.read_bytes()),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--pinned-local',nargs=2,required=True);a=p.parse_args()
    experiment(*(Path(x).resolve() for x in a.pinned_local))
