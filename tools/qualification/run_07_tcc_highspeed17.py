#!/usr/bin/env python3
"""Group07 passive model TCC blend observer, exact stock ROM. No state forcing or firmware edits."""
import csv, datetime, hashlib, json, os, platform, statistics, subprocess, sys, tempfile, traceback, zipfile
from collections import Counter
from pathlib import Path

BASE = "c1c27611af370f5a1e6a0342215c2caac6e066d6"
ROM_REV = "93e9658ba48077c5a859d703110e9eca15de09ad"
ROM_SHA = "aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38"
PN = "05269854"
PINS = {
    "tools/cpu16.py": "9da4a5068bda97cd35f7b0f7556c166edeee2085",
    "tools/cpu16sim.py": "6d3b53e241085d4f686af59a06cb5a3c05315d37",
    "tools/cpu16frames.py": "2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7",
    "tools/cpu16_isa.json": "7cc7427ae08bd042e4ec007aab8f3458257d5742",
    "tools/crank_cam_fixture.py": "095e72114092887429cb8c0abbbee068cd15514f",
    "src/05269854/bank0.asm": "a29905d26d99f79d36cf41ae991b0f764dea5b11",
    "src/05269854/bank1.asm": "d52ae25c07425b84b3b70d4dba4e6aa60cfc4d26",
    "src/05269854/00_equates.asm": "e510d3e87bda0bd149d810dd883fd147888086f1",
    "third_party/ecu-test-bench/NEON_420A_CANDIDATE_01.json": "47399df4e92b60eaaba2f3d7fe7594f48b8c7c9c",
}
FSYS = 16777216
def check(ok, msg):
    if not ok: raise AssertionError(msg)

def sha(b): return hashlib.sha256(b).hexdigest()
def blob(b): return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()



# Passive offline observer: historical MAIN composition input schedule, no physical I/O.
SCHEDULE=[(0,0,40,77),(1.5,1,40,77),(2.8,1,40,20),(3.7,1,40,77),(4.4,1,85,77),(5.1,0,85,77)]
DURATION=5.5
CALLS={0x168c0:('tps',0x294,0x168c6,0x297c,0x31b),0x168dc:('ratio',0x290,0x168e2,0x297d,0x33b)}
STORES={x[2]:pc for pc,x in CALLS.items()}
PUSHES={0x168ba:0x168c0,0x168d6:0x168dc}

def word(c,off):return (c.ram_byte(off)<<8)|c.ram_byte(off+1)

def blend(old,target,k):
    check(0<=old<=65535 and 0<=target<=65535 and 0<=k<=255,'operand out of range')
    d=target-old
    n=(abs(d)*k+255)//256
    return old+(n if d>=0 else -n)

def direction(old,new):return 'up' if new>old else 'down' if new<old else 'hold'

class Capture:
    def __init__(self):self.pending={};self.pushed={};self.records=[];self.monitor=None;self.pairs=[];self.later=[]
    def before(self,c,pc):
        if pc==0x168a8:
            check(self.monitor is None,'overlap monitor')
            self.monitor=dict(clock=c.clk,stage=c.stage,ratio=c.ram_byte(0x33b),relative=c.ram_byte(0x31b),ratio_word=word(c,0x290),tps_word=word(c,0x294),records_start=len(self.records))
        if pc in PUSHES:
            call=PUSHES[pc];ch,off,store,coeff,inp=CALLS[call]
            check(self.monitor is not None and not self.pending and not self.pushed,'unattributed/overlap operand push')
            # D and E are the values about to be saved by PSHM D,E.
            # At the later JSR, LDAA coefficient has already replaced D high byte.
            self.pushed[call]=dict(push_pc=pc,push_clock=c.clk,old=c.d,pushed_target=c.e,push_memory=word(c,off))
        if pc in CALLS:
            ch,off,store,coeff,inp=CALLS[pc]
            check(self.monitor is not None and not self.pending and set(self.pushed)=={pc},'unattributed/overlap blend')
            saved=self.pushed.pop(pc)
            self.pending[pc]=dict(channel=ch,offset=off,call_pc=pc,clock=c.clk,stage=c.stage,monitor_clock=self.monitor['clock'],**saved,call_d=c.d,target=c.e,coefficient=c.a,input_byte=c.ram_byte(inp),old_memory=word(c,off))
        if pc in STORES:
            r=self.pending.get(STORES[pc]);check(r is not None,'store without observed call');r.update(pre_store=c.d,store_clock=c.clk,old_at_store=word(c,r['offset']))
        if pc==0x16956:
            check(self.monitor is not None,'later ratio store outside monitor')
            self.later.append(dict(clock=c.clk,monitor_clock=self.monitor['clock'],before=word(c,0x290),value=c.d,stage=c.stage))
    def after(self,c,pc):
        if pc in STORES:
            r=self.pending.pop(STORES[pc]);r.update(stored=word(c,r['offset']),store_end_clock=c.clk)
            r['reference']=blend(r['old'],r['target'],r['coefficient'])
            r['comparable']=r['old']==r['push_memory']==r['old_memory']==r['old_at_store'] and r['pushed_target']==r['target']==r['input_byte']*256 and r['coefficient']==25 and r['call_d']==((r['coefficient']<<8)|(r['old']&255))
            r['match']=r['reference']==r['pre_store']==r['stored'] if r['comparable'] else None
            r['direction']=direction(r['old'],r['stored']);self.records.append(r)
        if pc==0x16956:
            r=self.later[-1];r.update(stored=word(c,0x290),store_end_clock=c.clk);r['match']=r['stored']==r['value']
        if pc==0x16a3e:
            r=self.monitor;check(r is not None,'return without monitor entry');check(not self.pending and not self.pushed,'unclosed blend at monitor return')
            r.update(return_clock=c.clk,ratio_out=c.ram_byte(0x33b),relative_out=c.ram_byte(0x31b),ratio_word_out=word(c,0x290),tps_word_out=word(c,0x294),records_end=len(self.records));self.pairs.append(r);self.monitor=None
    def report(self):return dict(blends=self.records,monitor_pairs=self.pairs,later_ratio_stores=self.later,incomplete_monitor=self.monitor,incomplete_blends=list(self.pending.values())+list(self.pushed.values()),scope='Selected arithmetic and model stores; not physical output or safety qualification')

def summarize(o):
    rows=o.records
    groups={ch:dict(count=sum(r['channel']==ch for r in rows),directions=dict(Counter(r['direction'] for r in rows if r['channel']==ch)),matches=sum(r['channel']==ch and r['match'] is True for r in rows),inputs=sorted({r['input_byte'] for r in rows if r['channel']==ch})) for ch in ('ratio','tps')}
    return groups

def self_test():
    checks=[]
    def test(ok,name):check(ok,name);checks.append(name)
    for old,t,k,w in [(0,65280,25,6375),(65280,3328,25,59230),(3328,3328,25,3328),(1,0,25,0),(0,1,25,1),(1000,0,0,1000)]:test(blend(old,t,k)==w,str((old,t,k)))
    # A is the high byte of D, matching the pinned CPU implementation.
    class Fake:
        clk=1;stage=1;e=3328;a=0;b=0
        def __init__(self):self.mem={0x290:255,0x291:0,0x33b:13,0x294:0,0x295:0,0x31b:37}
        @property
        def d(self):return (self.a<<8)|self.b
        @d.setter
        def d(self,v):self.a,self.b=divmod(v&65535,256)
        def ram_byte(self,off):return self.mem.get(off,0)
        def put(self,off,v):self.mem[off],self.mem[off+1]=divmod(v,256)
    c=Fake();o=Capture();c.d=65280;o.before(c,0x168a8);o.before(c,0x168d6);c.a=25;c.clk=2;o.before(c,0x168dc)
    test(c.d==6400 and o.pending[0x168dc]['old']==65280,'A/D alias preserves pre-push operand')
    c.d=59230;c.clk=3;o.before(c,0x168e2);c.put(0x290,c.d);c.clk=4;o.after(c,0x168e2)
    test(o.records[0]['match'] and o.records[0]['direction']=='down','downward store matches')
    c.d=60000;c.clk=5;o.before(c,0x16956);c.put(0x290,c.d);c.clk=6;o.after(c,0x16956);c.clk=7;o.after(c,0x16a3e)
    test(o.later[0]['match'] and o.pairs[0]['ratio_word_out']!=o.records[0]['stored'],'later overwrite separated')
    c.clk=8;c.d=60000;o.before(c,0x168a8);o.before(c,0x168d6);c.a=25;o.before(c,0x168dc);c.d=123;o.before(c,0x168e2);c.put(0x290,c.d);o.after(c,0x168e2)
    test(o.records[-1]['match'] is False,'wrong blend rejected')
    test(o.report()['incomplete_monitor'] is not None,'incomplete monitor retained')
    c=Fake();o=Capture();c.d=65280;o.before(c,0x168a8);o.before(c,0x168d6);test(bool(o.report()['incomplete_blends']),'incomplete pre-push retained')
    c.a=25;c.b=1;o.before(c,0x168dc);c.d=59230;o.before(c,0x168e2);c.put(0x290,c.d);o.after(c,0x168e2)
    test(o.records[-1]['match'] is None and not o.records[-1]['comparable'],'wrong call low byte rejected')
    c=Fake();o=Capture();c.d=0;c.e=9472;o.before(c,0x168a8);o.before(c,0x168ba);c.a=25;o.before(c,0x168c0);c.d=925;o.before(c,0x168c6);c.put(0x294,c.d);o.after(c,0x168c6)
    test(o.records[-1]['match'] is True and o.records[-1]['channel']=='tps','TPS alias path matches')
    print(json.dumps(dict(status='HOST_OBSERVER_SELF_TEST_PASS',passed=len(checks),checks=checks,cpu_steps=0,newNativeExecutions=0),indent=2))

# Seven selected actual MAP/TPS accesses in TccLockupControl and TccMonitor.
TCC_SITES={0x16774:('LDAA',0x32b),0x167ac:('LDAA',0x32b),0x167d0:('SUBA',0x32b),
           0x167e2:('LDAB',0x31b),0x16830:('CMPA',0x31b),0x1684e:('CMPA',0x31b),0x168ae:('LDAA',0x31b)}
GATES={0x1675c,0x16772,0x1677c,0x1678a,0x1678c,0x16792,0x167a0,0x167aa,0x167b4,0x167ba,
       0x167d4,0x167d6,0x167dc,0x167ea,0x16800,0x1680c,0x16810,0x1681e,0x16834,0x16852,
       0x1685c,0x1685e,0x16868,0x16872,0x16878,0x1687e,0x16884,0x1689c,0x168a8}
OFFSETS=(0x305,0x303,0x30c,0x31f,0x333,0x32b,0x31b,0x1f0,0x28e,0x28f,0x28c,0x28d,0x47e)
def tcc_snapshot(cpu):
    return {hex(o):cpu.ram_byte(o) for o in OFFSETS}
class AccessCapture:
    def __init__(self):
        self.pending=None;self.rows=[];self.calls=[];self.call=None;self.gates={}
    def begin(self,c,pc):
        if pc==0x1675c:
            check(self.call is None,'nested TCC control')
            self.call=dict(clock=c.clk,stage=c.stage,before=tcc_snapshot(c),pcs=[],gates=[])
        if self.call is not None and 0x1675c<=pc<=0x168a6:self.call['pcs'].append(pc)
        if pc in TCC_SITES or pc in GATES:
            check(self.pending is None,'nested selected site')
            self.pending=dict(pc=pc,clock=c.clk,stage=c.stage,a=c.a,b=c.b,ccr=c.ccr(),before=tcc_snapshot(c),accesses=[])
    def read(self,c,a,v):
        if self.pending is not None:self.pending['accesses'].append(dict(address=a&0xfffff,value=v,clock=c.clk))
    def finish(self,c,pc):
        if self.pending is not None:
            r=self.pending;self.pending=None;check(r['pc']==pc,'capture PC')
            r.update(next_pc=(c.pk<<16)|c.pc,after_a=c.a,after_b=c.b,after_ccr=c.ccr(),after=tcc_snapshot(c),end_clock=c.clk)
            self.rows.append(r)
            if pc in GATES and self.call is not None:self.call['gates'].append([pc,r['next_pc']])
        if pc==0x168a6:
            check(self.call is not None,'unpaired TCC control return')
            self.call.update(end_clock=c.clk,after=tcc_snapshot(c));self.calls.append(self.call);self.call=None
    def report(self):
        return dict(rows=self.rows,calls=self.calls,pending=self.pending,open_call=self.call,
                    scope='Selected true byte reads and actual CPU branch next-PC; not physical transmission qualification.')
def tcc_audit(data,decoded):
    check(data['pending'] is None and data['open_call'] is None,'incomplete TCC access/path')
    counts=Counter();bybranch=Counter();bygate=Counter()
    for r in data['rows']:
        pc=r['pc'];counts[pc]+=1
        if pc in GATES:
            target,fallthrough=decoded[pc];check(r['next_pc'] in (target,fallthrough),'branch target')
            bybranch[(hex(pc),hex(r['next_pc']))]+=1
            bygate[pc]+=1
        if pc not in TCC_SITES:continue
        mn,off=TCC_SITES[pc]
        check(len(r['accesses'])==1,'actual selected byte cardinality')
        a=r['accesses'][0];v=a['value'];check(a['address']==0xf8000+off and v==r['before'][hex(off)],'operand provenance')
        aa,bb=r['a'],r['b']
        if mn=='LDAA':aa=v
        if mn=='LDAB':bb=v
        if mn=='SUBA':aa=(aa-v)&255
        check((r['after_a'],r['after_b'])==(aa,bb),'register semantics')
        if mn in ('SUBA','CMPA'):
            check(bool(r['after_ccr']&0x100)==(r['a']<v),'borrow carry')
            check(bool(r['after_ccr']&0x400)==(r['a']==v),'zero')
    check(counts[0x16774] and counts[0x168ae] and data['calls'],'mandatory sites')
    for call in data['calls']:
        check(call['pcs'][0]==0x1675c and call['pcs'][-1]==0x168a6,'control pairing')
    # Coverage absence is explicit, not a failed arithmetic claim.
    return dict(read_site_counts={hex(p):counts[p] for p in TCC_SITES},branch_counts={a+'->'+b:n for (a,b),n in sorted(bybranch.items())},
                control_calls=len(data['calls']),newly_reached_sites=[hex(p) for p in (0x167ac,0x167d0,0x167e2,0x16830,0x1684e) if counts[p]],
                zero_sites=[hex(p) for p in TCC_SITES if not counts[p]],branch_records=sum(bygate.values()),actual_selected_reads=sum(counts[p] for p in TCC_SITES),
                additive_global_coverage=0,physical='DEFERRED')


def execute(t, gitdir, log, result):
    def emit(*x): print(*x,file=log,flush=True)
    def git(*args): return subprocess.check_output(["git","-C",str(gitdir),*args],stderr=log,timeout=180)
    local_pins=(gitdir / "05269854.bin").is_file()
    if not local_pins:check(git("cat-file","-t",BASE).strip()==b"commit","source commit unavailable")
    root=t/"stock"
    for name,pin in PINS.items():
        b=(gitdir/name).read_bytes() if local_pins else git("show",BASE+":"+name)
        check(blob(b)==pin,"blob mismatch "+name)
        f=root/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
        emit("PIN",name,pin,"PASS")
    roots=[Path.cwd()]
    image=None
    for r in roots:
        for d in (r,r/"roms",r/"build",r/"neon-sbec3-firmware"/"roms",r/"neon-sbec3-firmware"/"build",r/"recore-sbec3"/"references"/PN/"original"):
            for f in (d/(PN+".bin"),d/("P"+PN+".bin"),d/"flash.bin"):
                if f.is_file() and f.stat().st_size==131072:
                    b=f.read_bytes()
                    if sha(b)==ROM_SHA:
                        image=b;emit("local ROM",f);break
            if image is not None: break
        if image is not None: break
    if image is None:
        d=t/"rom-source";d.mkdir()
        subprocess.run(["git","init","-q",str(d)],check=True,stdout=log,stderr=log)
        subprocess.run(["git","-C",str(d),"fetch","--no-tags","--depth=1","https://github.com/DDex89/recore-sbec3.git",ROM_REV],check=True,stdout=log,stderr=log,timeout=180)
        check(subprocess.check_output(["git","-C",str(d),"rev-parse","FETCH_HEAD"]).decode().strip()==ROM_REV,"ROM revision")
        image=subprocess.check_output(["git","-C",str(d),"show",ROM_REV+":references/"+PN+"/original/flash.bin"],stderr=log)
    check(len(image)==131072 and sha(image)==ROM_SHA,"ROM identity")
    check(image[0x321]&0x20,"factory TCC option")
    emit("ROM",ROM_SHA,"PASS")
    sys.path.insert(0,str(root/"tools"))
    from crank_cam_fixture import Bench, Timeline, edges_from_profile, labels, DEFAULT_PROFILE, apply_image_profile, R
    from cpu16 import decode
    # Match the existing IAC/TCC ordinary fixture defaults; not --relays profile.
    profile=json.loads(Path(DEFAULT_PROFILE).read_bytes())
    eq=labels(PN)
    check(apply_image_profile(image,eq),"exact-image temperature profile")
    check(eq["CoolantRaw"]==0x314 and eq["AirTempRaw"]==0x312 and eq["IoCtl12"]==0x812,"thermal mapping")

    for pc,mn,op in [(0x168ba,'PSHM',3),(0x168d6,'PSHM',3),(0x168a8,'BRCLR',0x321),(0x168bc,'LDAA',0x297c),(0x168d8,'LDAA',0x297d),(0x168c0,'JSR',0xe824),(0x168dc,'JSR',0xe824),(0x168c6,'STD',0x294),(0x168e2,'STD',0x290),(0x16956,'STD',0x290),(0x16a3e,'RTS',None)]:
        ins=decode(image,pc);check(ins is not None and ins.mn==mn and (op is None or any(v==op for _,v in ins.vals)),'decode mismatch '+hex(pc))
    check(image[0x297c]==image[0x297d]==25,'coefficient identity')
    check(image[0x31d]==1 and image[0x323]==13 and image[0x36b]==185 and not image[0x325]&0x20,'historical composition option identity')
    for pc,(mn,off) in TCC_SITES.items():
        d=decode(image,pc);check(d.mn==mn and d.mode=='IND16, Z' and dict(d.vals)['gggg']==off,'selected static decode')
    decoded={}
    for pc in GATES:
        d=decode(image,pc);check(d is not None and d.mn in ('BRSET','BRCLR','BNE','BCS','BCC','BLS','BEQ','LBLS','LBHI'),'gate decode')
        decoded[pc]=(d.target(),pc+d.size)
    obs=AccessCapture()
    cycles=64;timeline=Timeline([(0,800),(cycles*720,800)],FSYS)
    pins,edges=edges_from_profile(profile,1,1,0,timeline,500,cycles)
    pins['vss']=1;hz=260;planned=3*hz
    for i in range(planned):
        for delta,level in ((0,0),(0.5,1)):
            sec=2+(i+delta)/hz;edges.append((round(sec*FSYS),'vss',level,500+sec*800*6))
    edges.sort();cap=Capture();counts=Counter();rows=[]
    class Trace(Bench):
        active=False;stage=0;input_bit=0
        def observe(self,event):
            rows.append(dict(clock=self.clk,event=event,stage=self.stage,pn_input=self.input_bit,tps_input=self.adc_in['ThrottleRaw'],map_input=self.adc_in['MapRaw'],working_map=self.ram_byte(0x32b),speed=self.ram_byte(0x30c),rpm_word=word(self,0x306),ratio=self.ram_byte(0x33b),relative=self.ram_byte(0x31b),filtered_ratio=word(self,0x290),filtered_tps=word(self,0x294),command=self.ram_byte(0x47e),coolant=self.ram_byte(0x333)))
        def rb(self,a):
            a&=0xfffff;v=super().rb(a)
            if a==0xf8801:v=(v&~0x20)|(self.input_bit<<5)
            elif a==R['PORTGP']:v=(v&~4)|(self.pin['vss']<<2)
            if self.active:obs.read(self,a,v)
            return v
        def apply_edge(self,t,pin,nl,ang):
            if pin!='vss':return super().apply_edge(t,pin,nl,ang)
            self.pa_account(t);old=self.pin[pin];self.pin[pin]=nl;sel=(self.mem[R['TCTL2']]>>4)&3;counts['vss_edges']+=1
            if old!=nl and (sel==3 or (sel==1 and nl) or (sel==2 and not nl)):
                counts['captures']+=1
                if self.tflg1&4:counts['capture_overruns']+=1
                self.tic[3]=self.tcnt_at(t);self.tflg1|=4
            self.events.append(('edge',ang,pin,nl))
        def step(self,pc):
            if self.active:
                if pc==0x0d0ae:
                    dt=self.clk-self.t0;stage=max(i for i,(s,_,_,_) in enumerate(SCHEDULE) if dt>=round(s*FSYS))
                    if stage!=self.stage:
                        self.stage=stage;_,self.input_bit,tps,mapraw=SCHEDULE[stage];self.adc_in['ThrottleRaw']=tps;self.adc_in['MapRaw']=mapraw;self.observe('INPUT_CHANGE');emit('STAGE',stage)
                if pc==0x520c:counts['ic3_entries']+=1
                if pc in (0x1675c,0x168a8):self.observe('CONTROL_IN' if pc==0x1675c else 'MONITOR_IN')
                cap.before(self,pc)
                obs.begin(self,pc)
            super().step(pc)
            if self.active:
                obs.finish(self,pc)
                cap.after(self,pc)
                if pc in (0x168a6,0x16a3e):self.observe('CONTROL_OUT' if pc==0x168a6 else 'MONITOR_OUT')
    cpu=Trace(image,eq,pins,edges,timeline,500,{'CoolantC':90,'AirC':25,'MapRaw':77,'ThrottleRaw':40},FSYS);cpu.div_policy='halt'
    try:
        result['nativeAttempted']=True
        check(cpu.boot(FSYS//2)==0x0d0ae,'unexpected MAIN entry');cpu.active=True;cpu.observe('BOOT');result['boot_clock']=cpu.t0
        check(cpu.run(cpu.t0+round(DURATION*FSYS)) is False,'unexpected stop');result['run_ok']=True;cpu.observe('END')
    finally:
        (t/'tcc_highspeed17.json').write_text(json.dumps(obs.report(),indent=2),encoding='utf-8')
        (t/'tcc_ratio08_observations.json').write_text(json.dumps(cap.report(),indent=2),encoding='utf-8')
        if rows:
            with (t/'trace.csv').open('w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
        result.update(cam_errors=cpu.cam_err_events,division_overflows=cpu.div_overflows,events=dict(Counter(r['event'] for r in rows)),counts=dict(counts),planned_captures=planned,vector43_returns=sum(v==0x43 for v,_,_ in cpu.isr_log),blend_summary=summarize(cap),later_ratio_stores=len(cap.later))
    check(not cpu.div_overflows and cpu.cam_err_events==0,'fixture execution errors');check(bytes(cpu.mem[:len(image)])==image,'FLASH changed')
    check(sum(r['event']=='INPUT_CHANGE' for r in rows)==len(SCHEDULE)-1,'schedule incomplete')
    check(counts['captures']==planned==counts['ic3_entries']==result['vector43_returns'] and not counts['capture_overruns'],'historical VSS capture chain mismatch')
    check(cap.monitor is None and not cap.pending and not cap.pushed,'incomplete capture')
    check(cap.pairs and all(p['records_end']-p['records_start']==2 and [r['channel'] for r in cap.records[p['records_start']:p['records_end']]]==['tps','ratio'] for p in cap.pairs),'missing paired blend stores')
    check(all(r['match'] is True for r in cap.records),'inconsistent operand or blend mismatch')
    check(all(r['match'] for r in cap.later),'later store mismatch')
    down=sum(r['channel']=='ratio' and r['direction']=='down' for r in cap.records)
    result.update(status='NATIVE_TCC_RATIO_DOWNWARD_OBSERVATION_PASS' if down else 'NATIVE_OBSERVATION_NO_DOWNWARD_COVERAGE',downward_ratio_stores=down,physical='DEFERRED',additive_global_coverage=0)
    result.update(tcc_audit(obs.report(),decoded))
    result['target_branches']={k:result['branch_counts'].get(k,0) for k in ('0x167aa->0x167cc','0x167d4->0x16804')}
    result['max_speed_code']=max(r['speed'] for r in rows)
    result['vss_hz']=hz
    result['schedule']=SCHEDULE
    result['status']='NATIVE_TCC_HIGHSPEED17_SCOPED_PASS' if all(result['target_branches'].values()) else 'NATIVE_TCC_HIGHSPEED17_PARTIAL_PASS'
    emit('RESULT',result)
def desktop():
    if os.name=='nt':
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders') as key:
            return Path(os.path.expandvars(winreg.QueryValueEx(key,'Desktop')[0]))
    return Path.home()/'Desktop'


def find_source(work, roots, log):
    for root in roots:
        if not root.is_dir(): continue
        for base,dirs,files in os.walk(root,followlinks=False):
            here=Path(base)
            if '.git' in dirs or '.git' in files:
                proc=subprocess.run(['git','-C',str(here),'cat-file','-t',BASE],capture_output=True,timeout=15)
                if proc.returncode==0 and proc.stdout.strip()==b'commit': return here
            dirs[:]=[d for d in dirs if not d.startswith('.') and d not in ('node_modules','__pycache__')]
    source=work/'stock_git';source.mkdir()
    subprocess.run(['git','init','-q',str(source)],check=True,stdout=log,stderr=log)
    subprocess.run(['git','-C',str(source),'fetch','--depth=1','--no-tags','https://github.com/DDex89/neon-sbec3-firmware.git',BASE],check=True,timeout=180,stdout=log,stderr=log)
    check(subprocess.check_output(['git','-C',str(source),'rev-parse','FETCH_HEAD']).decode().strip()==BASE,'source commit identity')
    return source


def find_rom(roots):
    import io
    def exact(b): return len(b)==131072 and sha(b)==ROM_SHA
    def scan(z,depth=0):
        for i in z.infolist():
            if i.file_size==131072:
                b=z.read(i)
                if exact(b): return b
            if depth<2 and i.filename.lower().endswith('.zip') and i.file_size<100_000_000:
                try:
                    with zipfile.ZipFile(io.BytesIO(z.read(i))) as zz:
                        b=scan(zz,depth+1)
                        if b is not None:return b
                except (OSError,RuntimeError,zipfile.BadZipFile):pass
        return None
    seen=set()
    for root in roots:
        if not root.is_dir():continue
        for base,dirs,files in os.walk(root,followlinks=False):
            here=Path(base).resolve()
            if here in seen:dirs[:]=[];continue
            seen.add(here)
            dirs[:]=[d for d in dirs if not d.startswith('.') and d not in ('node_modules','__pycache__')]
            for name in files:
                f=here/name
                try:
                    if f.suffix.lower() in ('.bin','.rom') and f.stat().st_size==131072:
                        b=f.read_bytes()
                        if exact(b):return b
                    if f.suffix.lower()=='.zip' and any(k in name.lower() for k in ('rom','sbec','neon','repo','fcc','07_')):
                        with zipfile.ZipFile(f) as z:
                            b=scan(z)
                            if b is not None:return b
                except (OSError,RuntimeError,zipfile.BadZipFile):pass
    return None


def main():
    if sys.argv[1:]==['--self-test']:self_test();return 0
    check(__debug__,'do not use -O')
    local=len(sys.argv)==4 and sys.argv[1]=='--pinned-local'
    local_source=Path(sys.argv[2]).resolve() if local else None
    desk=Path(sys.argv[3]).resolve() if local else desktop()
    check(desk.is_dir(),'output directory unavailable')
    roots=[desk/'repo',Path.home()/'Downloads',desk]
    with tempfile.TemporaryDirectory(prefix='07_tcc_highspeed17_') as td:
        t=Path(td); old=Path.cwd()
        result=dict(status='BLOCKED_OR_FAIL',source_commit=BASE,rom_sha256=ROM_SHA,
                    runner_sha256=sha(Path(__file__).read_bytes()),pins=PINS,
                    scope='Offline TCC synthetic higher VSS frequency with raw MAP rise and passive actual MAP/TPS reads; no hardware or calibration changes',
                    physical='DEFERRED',nativeAttempted=False,newNativeExecutions=0,additive_global_coverage=0)
        with (t/'full.log').open('w',encoding='utf-8') as log:
            print(platform.platform(),sys.version,'BASE',BASE,file=log,flush=True)
            try:
                source=local_source if local else find_source(t,roots,log)
                b=(source/(PN+'.bin')).read_bytes() if local else find_rom(roots)
                if b is not None:(t/(PN+'.bin')).write_bytes(b)
                os.chdir(t)
                execute(t,source,log,result)
                result['newNativeExecutions']=1
            except Exception:traceback.print_exc(file=log)
            finally:os.chdir(old)
            print('SUMMARY',result,file=log,flush=True)
        (t/'summary.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
        archive=desk/('07_TCC_HIGHSPEED17_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.zip')
        files={name:(t/name).read_bytes() for name in ('summary.json','full.log','trace.csv','tcc_ratio08_observations.json','tcc_highspeed17.json') if (t/name).is_file()}
        files['runner.py']=Path(__file__).read_bytes()
        with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
            for name,data in files.items():z.writestr(name,data)
            z.writestr('SHA256SUMS.txt',''.join(sha(data)+'  '+name+'\n' for name,data in sorted(files.items())))
        with zipfile.ZipFile(archive) as z:check(z.testzip() is None,'archive CRC')
        print(result['status'],archive,'SHA256',sha(archive.read_bytes()),flush=True)
        return int(result['status'] not in ('NATIVE_TCC_HIGHSPEED17_SCOPED_PASS','NATIVE_TCC_HIGHSPEED17_PARTIAL_PASS'))
if __name__=='__main__':sys.exit(main())

