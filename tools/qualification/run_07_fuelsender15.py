#!/usr/bin/env python3
"""Exact 05269854, opt-in raw mux code experiment, no hardware or stock edit.
Usage: python run_07_fuelsender15.py --pinned-local <root> <output-directory>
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
SELECTED={0x10fe0,0x10fdc,0x10fe2,0x10ff8,0x10ffc,0x11000,0x1100c,0x11014,0x11018,0x1101c,0x11028,0x1102e,0x11032,0x11034,0x11040,0x11044,0x11048,0x11054,0x1105c,0x11060,0x11064,0x14b90}
WATCH={0xf8328,0xf846c,0xf824b,0xf846b}
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def req(ok,msg):
    if not ok:raise AssertionError(msg)
def snapshot(c):
    return dict(clock=c.clk,steps=c.steps,pc=(c.pk<<16)|c.pc,ccr=c.ccr(),a=c.a,b=c.b,e=c.e,ix=c.ix,iy=c.iy,iz=c.iz,sp=c.sp,
                raw=c.ram_byte(0x328),processed=c.ram_byte(0x46c),correction=c.ram_byte(0x46b),filtered=c.ram_byte(0x24b),adc_sel=c.adc_sel,
                memory_sha256=sha(bytes(c.mem)),faults=dict(c.faults),cam_errors=c.cam_err_events,div_overflows=c.div_overflows.copy())
def experiment(root,output,code):
    CODES=[code]
    image=(root/'05269854.bin').read_bytes();req(len(image)==131072 and sha(image)==ROM,'ROM pin')
    req(all(blob((root/p).read_bytes())==v for p,v in PINS.items()),'source pins')
    sys.path.insert(0,str(root/'tools'))
    from crank_cam_fixture import Bench,Timeline,labels,apply_image_profile,adc_mux
    from cpu16 import decode
    eq=labels('05269854');req(apply_image_profile(image,eq),'image profile')
    req(adc_mux(image,'05269854',eq)[(2,7)]=='$0328','unresolved raw mux key')
    decodes={hex(p):str(decode(image,p)) for p in sorted(SELECTED)}
    events=[];watched=[];pending=None
    class Trace(Bench):
        enabled=False;pass_index=-1;current=None
        def step(self,pc):
            self.current=pc
            if self.enabled and pc in SELECTED:
                row=dict(pass_index=self.pass_index,pc=pc,clock=self.clk,a=self.a,b=self.b,ix=self.ix,e=self.e,
                         raw=self.ram_byte(0x328),processed=self.ram_byte(0x46c),correction=self.ram_byte(0x46b),filtered=self.ram_byte(0x24b),
                         ccr=self.ccr(),mux=self.adc_sel,accesses=[],queries=[])
                self.record=row
            else:self.record=None
            super().step(pc)
            if self.record is not None:
                self.record.update(after_a=self.a,after_b=self.b,after_ccr=self.ccr(),next_pc=(self.pk<<16)|self.pc,
                                   after_raw=self.ram_byte(0x328),after_processed=self.ram_byte(0x46c),after_correction=self.ram_byte(0x46b))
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
        for i in range(40):
            c.adc_in['$0328']=code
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
    # Actual producer stores must precede each fuel consumer and match the raw-key schedule.
    producers=[w for w in watched if w['address']==0xf8328]
    req([w['value'] for w in producers]==[code for w in producers],'raw producer value')
    req(set(w['value'] for w in producers)==set(CODES),'requested code published')
    transitions=[]
    for r in events:
        if r['pc'] not in (0x11000,0x1100c,0x11048,0x11054,0x14b90):continue
        req(r['accesses']==[['r',0xf8328,r['raw']]],'raw read')
        p=[w for w in producers if w['clock']<=r['clock']]
        req(p and p[-1]['value']==r['raw'],'live producer lifetime')
        if r['pc'] in (0x1100c,0x11054):req(r['after_a']==(r['a']+r['raw'])%256,'raw add')
        if r['pc']==0x14b90:req(r['after_a']==r['raw'],'other consumer load')
    bypass={}
    for r in events:bypass.setdefault(r['pass_index'],[]).append(r)
    # Preserve actual pre-lookup corrected input, actual table result and publication.
    for i,records in sorted(bypass.items()):
        d={r['pc']:r for r in records}
        if 0x11064 not in d:continue
        req(all(p in d for p in (0x11014,0x1101c,0x11028,0x1102e,0x11032,0x11034,0x1105c,0x11064)),'complete fuel chain')
        a,b=d[0x11014],d[0x1105c]
        raw=a['raw']
        for q,pc,store,key in [(a,0x1101c,0xf846c,'after_b'),(b,0x11064,0xf846b,'after_a')]:
            z=d[pc];req(z['accesses']==[['w',store,q['a']]],'identity table store')
            req(z[key]==q['a'],'identity table result')
        push=d[0x11028];call=d[0x1102e];ret=d[0x11032];st=d[0x11034]
        old=push['b'];target=push['e'];k=call['a'];diff=target-old
        expect=old+((abs(diff)*k+255)//256)*(1 if diff>=0 else -1)
        req(push['a']==0 and old==push['filtered'] and target==d[0x1101c]['b'] and k==image[0x3d33],'filter provenance')
        req(expect==(ret['a']<<8|ret['b'])==st['b'] and st['accesses']==[['w',0xf824b,expect]],'filter oracle')
        transitions.append(dict(pass_index=i,raw=raw,first_corrected=a['a'],second_corrected=b['a'],old_filtered=old,filtered=expect,coef=k))
    req(set(t['raw'] for t in transitions)==set(CODES),'one code fuel consumer coverage')
    result=dict(status='NATIVE_FUELSENDER15_SCOPED_PASS',source_pin=BASE,rom_sha256=ROM,source_pins=PINS,runner_sha256=sha(Path(__file__).read_bytes()),
      fixture='exact historical Bench, no crank/cam edges, raw $0328 only, 32-loop stages',digital_codes=CODES,passes=40,traced_and_untraced_sessions=2,trace_boundary_equal=40,native_executions=2,
      physical='DEFERRED',acquisition_identity='UNKNOWN',additive_global_coverage=0,raw_producers=producers,transitions=transitions,
      selected_records=len(events),watched_writes=len(watched),selected_decodes=decodes,environment=platform.platform()+' '+sys.version)
    data=dict(result=result,trace=traced,reference=reference,selected_events=events,watched=watched)
    payload={'summary.json':json.dumps(result,indent=2).encode(),'observations.json':json.dumps(data,indent=2).encode(),'runner.py':Path(__file__).read_bytes()}
    path=output/('07_FUELSENDER15_CODE'+str(code)+'_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.zip')
    with zipfile.ZipFile(path,'x',zipfile.ZIP_DEFLATED) as z:
        for k,v in payload.items():z.writestr(k,v)
        z.writestr('SHA256SUMS.txt',''.join(sha(v)+'  '+k+'\n' for k,v in sorted(payload.items())))
    print(result['status'],path,sha(path.read_bytes()),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--pinned-local',nargs=2,required=True);p.add_argument('--code',type=int,choices=CODES,required=True);a=p.parse_args()
    experiment(*(Path(x).resolve() for x in a.pinned_local),a.code)

