#!/usr/bin/env python3
"""Group07 passive model filter observer, exact stock ROM. No state forcing or firmware edits."""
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



# Digital input codes only. Independent changes, not a physical closed-loop plant.
SCHEDULE=[(0.0,25,77,40),(0.6,90,77,40),(2.0,90,55,65),(3.4,90,95,35),(5.0,90,55,65),(6.5,90,77,40)]
DURATION=8.6
WORDS={0x8329:'map_history',0x832d:'tps_history_032d',0x8331:'slow_ect'}
CALLS={0x7e9e:0x8329,0x7ede:0x832d,0x7f0c:0x8331,0x7f26:0x8329,0x7f3a:0x832d}
LOOKUPS={0x7e7a:(0x7e7e,0xed6,0x32c),0x7e8c:(0x7e90,0xf73,0x32c),0x7eba:(0x7ebe,0xeb0,0x330),0x7ecc:(0x7ed0,0xf64,0x330)}
STORES={v[0]:k for k,v in LOOKUPS.items()}
OPS={0xe646:'PSHM',0xe64c:'LDE',0xe650:'LDAB',0xe654:'LDAA',0xe660:'ADDE',0xe664:'STE',0xe66a:'RTS'}

def reference(old,target_word):
    k=target_word&255
    return target_word if not k else (old+k*((target_word>>8)-(old>>8)))&65535

def word(cpu,off):return (cpu.ram_byte(off)<<8)|cpu.ram_byte(off+1)

def verify_decode(image,decode):
    def ins(pc,mn,operand=None):
        v=decode(image,pc);check(v is not None and v.mn==mn,'opcode mismatch '+hex(pc))
        if operand is not None:check(any(n==operand for _,n in v.vals),'operand mismatch '+hex(pc))
    for pc,mn in OPS.items():ins(pc,mn,{0xe64c:2,0xe650:3,0xe654:0,0xe660:0,0xe664:0}.get(pc))
    for pc,x in CALLS.items():ins(pc,'JSR',0xe646)
    for pc,(store,table,off) in LOOKUPS.items():ins(pc,'JSR',0xe400);ins(store,'STAA',off)

class Capture:
    def __init__(self):self.stack=[];self.pending={};self.rows=[];self.coeffs=[];self.unattributed=[]
    def before(self,c,pc):
        if pc in CALLS:
            check(c.ix==CALLS[pc],'unexpected call pointer')
            self.stack.append(dict(call_pc=pc,ptr=c.ix,stage=c.stage,clock=c.clk,entry_word=word(c,c.ix-0x8000),temperature_reference=c.ram_byte(0x331),working_ect=c.ram_byte(0x333)))
        if pc in LOOKUPS:
            store,table,off=LOOKUPS[pc];check(c.ix==table,'unexpected table pointer');check(pc not in self.pending,'overlapping lookup')
            self.pending[pc]=dict(call_pc=pc,table=table,offset=off,stage=c.stage,clock=c.clk,input_a=c.a,temperature_reference=c.ram_byte(0x331))
        if pc in (0xe64c,0xe650,0xe654,0xe660,0xe664,0xe66a):
            if not self.stack or self.stack[-1]['ptr']!=c.ix:
                # Other callers (or unobserved startup) must not be assigned to these five call sites.
                if pc==0xe664:self.unattributed.append(dict(clock=c.clk,ptr=c.ix,stage=c.stage))
                return
            r=self.stack[-1]
            if pc==0xe660:r['old_at_add']=word(c,c.ix-0x8000)
            if pc==0xe664:r.update(pre_store_e=c.e,store_clock=c.clk,old_at_store=word(c,c.ix-0x8000))
        if pc in STORES:
            r=self.pending.get(STORES[pc]);check(r is not None,'lookup result without observed call');r['returned_a']=c.a
    def after(self,c,pc):
        if pc in STORES:
            r=self.pending.pop(STORES[pc]);r.update(stored=c.ram_byte(r['offset']),store_clock=c.clk);r['match']=r['stored']==r['returned_a'];self.coeffs.append(r)
        if not self.stack or self.stack[-1]['ptr']!=c.ix:return
        r=self.stack[-1]
        if pc==0xe64c:r['target_word']=c.e
        elif pc==0xe650:r['coefficient']=c.b
        elif pc==0xe654:r['old_high_loaded']=c.a
        elif pc==0xe664:
            r['stored_word']=word(c,c.ix-0x8000);r['store_end_clock']=c.clk
            k=r.get('coefficient');tw=r.get('target_word');old=r.get('old_at_add')
            if k is None or tw is None or k!=(tw&255) or (k and (old is None or r.get('old_high_loaded')!=old>>8)):
                r.update(comparable=False,match=None)
            else:
                r['reference']=reference(old if k else r['old_at_store'],tw);r.update(comparable=True,match=r['reference']==r['pre_store_e']==r['stored_word'])
        elif pc==0xe66a:
            r=self.stack.pop();r['return_clock']=c.clk;self.rows.append(r)
    def report(self):return dict(filters=self.rows,coefficient_stores=self.coeffs,incomplete_filters=self.stack,incomplete_lookups=list(self.pending.values()),unattributed_stores=self.unattributed,scope='Selected model operands and stores; no acquisition identity, lookup interpolation, or physical timing.')

def self_test():
    from types import SimpleNamespace
    checks=[]
    def verify(x,n):check(x,n);checks.append(n)
    for w,t,k,expected in [(0x1200,20,8,0x1210),(0x1400,18,8,0x13f0),(0x1234,18,8,0x1234),(0x1234,255,0,0xff00),(0,255,255,65025)]:
        verify(reference(w,(t<<8)|k)==expected,'reference '+str((w,t,k)))
    mem={0x329:18,0x32a:0,0x331:153,0x333:219,0x32c:8}
    c=SimpleNamespace(ix=0x8329,stage=1,clk=0,a=18,b=8,e=0,ram_byte=lambda a:mem.get(a,0))
    o=Capture();o.before(c,0x7e9e);c.e=0x1408;o.after(c,0xe64c);o.after(c,0xe650);o.after(c,0xe654);o.before(c,0xe660);c.e=0x1210;o.before(c,0xe664);mem[0x32a]=16;o.after(c,0xe664);o.after(c,0xe66a)
    verify(o.rows[-1]['match'],'matched filter capture')
    o.before(c,0x7e9e);c.e=0x1408;o.after(c,0xe64c);o.after(c,0xe650);o.after(c,0xe654);o.before(c,0xe660);c.e=0x1221;o.before(c,0xe664);mem[0x32a]=33;o.after(c,0xe664);o.after(c,0xe66a)
    verify(o.rows[-1]['match'] is False,'wrong result detected')
    o.before(c,0x7e9e);c.e=0x1408;o.after(c,0xe64c);o.after(c,0xe650);c.a=17;o.after(c,0xe654);o.before(c,0xe660);c.e=0x1221;o.before(c,0xe664);o.after(c,0xe664);o.after(c,0xe66a)
    verify(o.rows[-1]['match'] is None,'inconsistent operand snapshot not credited')
    c.ix=0xed6;c.a=153;o.before(c,0x7e7a);c.a=8;o.before(c,0x7e7e);o.after(c,0x7e7e);verify(o.coeffs[-1]['match'],'coefficient store match')
    c.ix=0x8329;o.before(c,0x7e9e);verify(len(o.report()['incomplete_filters'])==1,'incomplete call retained')
    print(json.dumps(dict(status='HOST_OBSERVER_SELF_TEST_PASS',passed=len(checks),checks=checks,cpu_steps=0,newNativeExecutions=0),indent=2))
# Selected effective byte accesses, statically decoded from the exact original ROM.
# A history byte is not a working sensor value. No physical sensor units inferred.
READ_SITES={
    0x16774:('tcc_control_map_reference','LDAA',0x32b),
    0x167ac:('tcc_control_map_delta','LDAA',0x32b),
    0x167d0:('tcc_control_map_delta_reverse','SUBA',0x32b),
    0x167e2:('tcc_control_relative_tps','LDAB',0x31b),
    0x16830:('tcc_control_relative_tps_upper','CMPA',0x31b),
    0x1684e:('tcc_control_relative_tps_lower','CMPA',0x31b),
    0x168ae:('tcc_monitor_relative_tps','LDAA',0x31b),
    0x11c86:('tps_working_compare','CMPA',0x32f),
    0x11c90:('tps_relative_working','LDAA',0x32f),
    0x11c94:('tps_relative_baseline','SUBA',0x009),
    0x11c9e:('tps_previous_working','LDAA',0x32f),
    0x7e66:('filter_map_history_high','LDAA',0x329),
    0x7e6a:('filter_map_target','CMPA',0x32b),
    0x7ea6:('filter_tps_history_high','LDAA',0x32d),
    0x7eaa:('filter_tps_target','CMPA',0x32f),
}
WRITE_SITES={0x11c9a:('tps_relative_publication','STAA',0x31b)}
SITES={**READ_SITES,**WRITE_SITES}

def verify_consumer_decode(image,decode):
    for pc,(_,mn,off) in SITES.items():
        ins=decode(image,pc)
        check(ins is not None and ins.mn==mn and ins.mode in ('IND8, Z','IND16, Z') and ins.vals==[(('ff' if ins.mode=='IND8, Z' else 'gggg'),off)],'consumer decode '+hex(pc))

def sensor_snapshot(c):
    return dict(map_working=c.ram_byte(0x32b),map_history=c.ram_word(0x329),
                tps_working=c.ram_byte(0x32f),tps_history=c.ram_word(0x32d),
                tps_raw=c.ram_byte(0x31a),tps_baseline=c.ram_byte(9),tps_relative=c.ram_byte(0x31b))

class ConsumerCapture:
    def __init__(self): self.pending=None;self.rows=[];self.incomplete=[]
    def begin(self,c,pc):
        if pc not in SITES:return
        check(self.pending is None,'nested selected instruction')
        name,mn,off=SITES[pc]
        self.pending=dict(pc=pc,name=name,mn=mn,offset=off,address=0xf8000+off,clock=c.clk,stage=c.stage,
                          before=sensor_snapshot(c),before_a=c.a,before_b=c.b,accesses=[])
    def access(self,c,kind,addr,value):
        r=self.pending
        if r is None:return
        # Capture every actual byte access during selected instruction, including unexpected addresses.
        # Direct mem inspection is not another CPU bus read.
        r['accesses'].append(dict(kind=kind,address=addr&0xfffff,value=value&255,memory=c.mem[addr&0xfffff],clock=c.clk))
    def finish(self,c,pc):
        if pc not in SITES:return
        r=self.pending;check(r is not None and r['pc']==pc,'missing selected instruction')
        self.pending=None
        r.update(after=sensor_snapshot(c),after_a=c.a,after_b=c.b,end_clock=c.clk)
        kind='read' if pc in READ_SITES else 'write'
        accesses=r['accesses'];valid=len(accesses)==1
        if valid:
            a=accesses[0];valid=a['kind']==kind and a['address']==r['address'] and a['value']==a['memory']
            if r['mn']=='LDAA':valid=valid and c.a==a['value']
            elif r['mn']=='LDAB':valid=valid and c.b==a['value']
            elif r['mn']=='STAA':valid=valid and r['before_a']==a['value']==r['after']['tps_relative']
        r['match']=bool(valid);self.rows.append(r)
    def report(self):
        return dict(rows=self.rows,incomplete=self.incomplete+([self.pending] if self.pending else []),scope='Actual selected CPU byte accesses; no complete reader/writer census, acquisition ID or physical timing.')

def consumer_self_test():
    from types import SimpleNamespace
    checks=[]
    def verify(ok,name):check(ok,name);checks.append(name)
    mem=bytearray(1<<20);c=SimpleNamespace(mem=mem,clk=20,stage=0,a=0,b=0,
        ram_byte=lambda off:mem[0xf8000+off],ram_word=lambda off:(mem[0xf8000+off]<<8)|mem[0xf8000+off+1])
    cap=ConsumerCapture()
    def trial(pc,value=95,kind='read',addr=None,loads=True,n=1):
        name,mn,off=SITES[pc];addr=0xf8000+off if addr is None else addr;mem[addr]=value
        c.a=0;c.b=0
        if mn=='STAA':c.a=value
        cap.begin(c,pc)
        for _ in range(n):cap.access(c,kind,addr,value)
        if loads and mn=='LDAA':c.a=value
        if loads and mn=='LDAB':c.b=value
        cap.finish(c,pc);return cap.rows[-1]['match']
    for pc in READ_SITES:verify(trial(pc),'selected read '+hex(pc))
    verify(trial(0x11c9a,37,'write'),'relative publication')
    verify(not trial(0x16774,95,addr=0xf8329),'history cannot substitute MAP')
    verify(not trial(0x16774,95,loads=False),'wrong destination register rejected')
    verify(not trial(0x168ae,n=0),'missing read rejected')
    verify(not trial(0x168ae,n=2),'duplicate read rejected')
    verify(not trial(0x11c9a,37,'read'),'wrong access kind rejected')
    cap.begin(c,0x1234);cap.access(c,'read',0xf832b,95);cap.finish(c,0x1234);verify(cap.pending is None,'unselected instruction ignored')
    cap.begin(c,0x168ae);verify(len(cap.report()['incomplete'])==1,'incomplete selected instruction retained')
    print(json.dumps(dict(status='HOST_CONSUMER_SELF_TEST_PASS',passed=len(checks),checks=checks,cpu_steps=0,newNativeExecutions=0),indent=2))

# Exact historical operands; ADC result bytes are synthesized, not RAM snapshots.
PROD_SITES={
    0x04946:('LDAA',0x7711),0x0494a:('STAA',0x33e),
    0x10f74:('LDAB',0x771d),0x10f78:('STAB',0x31a),
    0x119f0:('LDAA',0x31a),0x11a6a:('LDAA',0x31a),
    0x11a92:('LDAA',0x31a),0x11adc:('STAA',0x32f),
    0x12412:('LDAA',0x7711),0x1244c:('LDAB',0x33e),
    0x12460:('ADDA',0x33f),0x12466:('STAB',0x33f),
    0x1246a:('STAA',0x32b),
}
# Observe branch and arithmetic boundaries, without calls/forcing.
PROD_MARKS={0x12446:'limp_call',0x12450:'map_average_add',0x12452:'map_average_rotate',
            0x12454:'map_scale_call',0x12458:'map_scale_return',
            0x1245e:'optional_average_begin',0x12464:'optional_average_rotate'}
ADC_PCS={0x04946:0,0x10f74:6,0x12412:0}
REQUIRED_PROD={0x04946,0x0494a,0x10f74,0x10f78,0x119f0,0x11a92,0x11adc,0x12412,0x1244c,0x12450,0x12452,0x12454,0x12458,0x1246a}

def prod_decode(image,decode):
    for pc,(mn,off) in PROD_SITES.items():
        i=decode(image,pc)
        check(i and i.mn==mn and i.mode in ('IND8, Z','IND16, Z') and i.vals==[('ff' if i.mode=='IND8, Z' else 'gggg',off)],'producer static '+hex(pc))
    for pc,mn in {0x12446:'JSR',0x12450:'ABA',0x12452:'RORA',0x12454:'JSR',0x12458:'BRCLR',0x1245e:'TAB',0x12464:'RORA'}.items():
        i=decode(image,pc);check(i and i.mn==mn,'producer marker '+hex(pc))

def pn_snapshot(c):
    return {hex(off):c.ram_byte(off) for off in (0x31a,0x32f,0x32b,0x33e,0x33f)}

class ProducerCapture:
    def __init__(self):
        self.pending=None;self.rows=[];self.write_census=[];self.pc=None
    def begin(self,c,pc):
        self.pc=pc
        if pc not in PROD_SITES and pc not in PROD_MARKS:return
        check(self.pending is None,'nested producer')
        self.pending=dict(pc=pc,clock=c.clk,stage=c.stage,a=c.a,b=c.b,ccr=c.ccr(),
                          before=pn_snapshot(c),accesses=[],queries=[])
    def access(self,c,kind,addr,value):
        addr &= 0xfffff;value &= 255
        if kind=='write' and addr in [0xf831a,0xf832f,0xf832b,0xf833e,0xf833f] and self.pc is not None:
            self.write_census.append(dict(pc=self.pc,clock=c.clk,stage=c.stage,address=addr,value=value,memory=c.mem[addr]))
        if self.pending is not None:
            self.pending['accesses'].append(dict(kind=kind,address=addr,value=value,memory=c.mem[addr],clock=c.clk))
    def query(self,c,ch,v):
        if self.pending is not None:
            self.pending['queries'].append(dict(channel=ch,value=v,clock=c.clk,mux=c.adc_sel,
                requested=c.adc_in['MapRaw' if ch==0 else 'ThrottleRaw'] if ch in (0,6) else None,
                acquisition_id=None,completion_clock=None))
    def finish(self,c,pc):
        self.pc=None
        if self.pending is None:return
        r=self.pending;self.pending=None;check(r['pc']==pc,'producer PC')
        r.update(after=pn_snapshot(c),after_a=c.a,after_b=c.b,after_ccr=c.ccr(),end_clock=c.clk)
        self.rows.append(r)
    def report(self):
        return dict(rows=self.rows,write_census=self.write_census,incomplete=[self.pending] if self.pending else [],
                    scope='Active episode, exact selected CPU accesses and observed byte writes; acquisition lifecycle unmodeled.')

def producer_audit(data):
    rows=data['rows'];counts=Counter(r['pc'] for r in rows);check(not data['incomplete'],'producer incomplete')
    check(REQUIRED_PROD<=set(counts),'missing producer site')
    adc=0
    for r in rows:
        pc=r['pc']
        if pc not in PROD_SITES:continue
        mn,off=PROD_SITES[pc];a=r['accesses'];check(len(a)==1,'producer access count')
        a=a[0];v=a['value'];kind='write' if mn.startswith('ST') else 'read'
        check(a['kind']==kind and a['address']==0xf8000+off,'producer address/kind')
        if pc in ADC_PCS:
            q=r['queries'];check(len(q)==1 and q[0]['channel']==ADC_PCS[pc] and q[0]['value']==v==q[0]['requested'],'ADC nested query')
            check(q[0]['acquisition_id'] is None and q[0]['completion_clock'] is None,'ADC unknown')
            adc+=1
        else:check(v==a['memory'],'RAM value')
        if mn=='LDAA':check(r['after_a']==v,'A read')
        if mn=='LDAB':check(r['after_b']==v,'B read')
        if mn=='STAA':check(r['a']==v==r['after'][hex(off)],'A write')
        if mn=='STAB':check(r['b']==v==r['after'][hex(off)],'B write')
        if mn=='ADDA':check((r['a']+v)&255==r['after_a'],'ADDA')
    # Adjacent selected ADC result and store pairs, no conversion identity implied.
    def adjacent(p,q,reg):
        paired=0
        for i,r in enumerate(rows):
            if r['pc']!=p:continue
            check(i+1<len(rows) and rows[i+1]['pc']==q,'missing immediate producer store '+hex(p))
            s=rows[i+1];check(r['accesses'][0]['value']==s['accesses'][0]['value']==s[reg],'ADC to RAM')
            paired+=1
        return paired
    pairs={'map_previous_raw':adjacent(0x4946,0x494a,'a'),'tps_raw':adjacent(0x10f74,0x10f78,'b')}
    # Match selected average and scaling boundaries within ReadMap; preserve incomplete scenario tail.
    blocks=[];current=None
    for r in rows:
        if r['pc']==0x12412:
            check(current is None,'uncompleted ReadMap')
            current=[r]
        elif current is not None and (r['pc'] in PROD_MARKS or r['pc'] in (0x1244c,0x12460,0x12466,0x1246a)):
            current.append(r)
            if r['pc']==0x1246a:blocks.append(current);current=None
    normal=limp=optional=0
    for block in blocks:
        by={r['pc']:r for r in block}
        src=by[0x12412]['after_a'];store=by[0x1246a]['accesses'][0]['value']
        scalein=by[0x12454]['a'];scaleout=by[0x12458]['a']
        check(scaleout==min(255,(scalein*244+0x15dc)>>8),'RawScaleF4 arithmetic')
        if 0x12446 in by:limp+=1
        else:
            prev=by[0x1244c]['accesses'][0]['value'];check(scalein==(src+prev)//2,'MAP average');normal+=1
        if 0x1245e in by:
            check(store==(scaleout+by[0x12460]['accesses'][0]['value'])//2,'optional MAP average');optional+=1
        else:check(store==scaleout,'MAP publication')
    check(current is None and len(blocks)==counts[0x12412]==counts[0x1246a],'ReadMap boundary count')
    census=Counter((hex(r['address']),hex(r['pc'])) for r in data['write_census'])
    check(all(r['value']==r['memory'] for r in data['write_census']),'write memory')
    # TPS working direct raw vs other fallback source: no forced equivalence when alternate branch executed.
    tps_work=[r for r in rows if r['pc']==0x11adc]
    tps_equal=sum(r['accesses'][0]['value']==r['before']['0x31a'] for r in tps_work)
    return dict(selected_rows=len(rows),site_counts={hex(p):counts[p] for p in sorted(set(PROD_SITES)|set(PROD_MARKS))},
                adc_result_reads=adc,adjacent_pairs=pairs,map_blocks=len(blocks),normal_map_blocks=normal,
                limp_map_blocks=limp,optional_map_average=optional,tps_working_stores=len(tps_work),
                tps_working_equal_raw=tps_equal,write_census={a+'@'+p:n for (a,p),n in sorted(census.items())},
                acquisition_identity='UNKNOWN',global_coverage_addition=0)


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
    from crank_cam_fixture import Bench, Timeline, edges_from_profile, labels, DEFAULT_PROFILE, apply_image_profile
    from cpu16 import decode
    # Match the existing IAC/TCC ordinary fixture defaults; not --relays profile.
    profile=json.loads(Path(DEFAULT_PROFILE).read_bytes())
    eq=labels(PN)
    check(apply_image_profile(image,eq),"exact-image temperature profile")
    check(eq["CoolantRaw"]==0x314 and eq["AirTempRaw"]==0x312 and eq["IoCtl12"]==0x812,"thermal mapping")

    verify_decode(image,decode)
    verify_consumer_decode(image,decode)
    prod_decode(image,decode)
    cycles=64
    timeline=Timeline([(0,800),(cycles*720,800)],FSYS)
    pins,edges=edges_from_profile(profile,1,1,0,timeline,500,cycles)
    cap=Capture();consumer=ConsumerCapture();producer=ProducerCapture();rows=[]
    def snapshot(c,event,pc):
        rows.append(dict(clock=c.clk,event=event,pc=pc,stage=c.stage,requested_map=c.adc_in['MapRaw'],requested_tps=c.adc_in['ThrottleRaw'],requested_ect=c.adc_in['CoolantC'],map_word=word(c,0x329),map_target=c.ram_byte(0x32b),map_coeff=c.ram_byte(0x32c),tps_history_word=word(c,0x32d),tps_working=c.ram_byte(0x32f),tps_coeff=c.ram_byte(0x330),tps_raw=c.ram_byte(0x31a),tps_baseline=c.ram_byte(0x009),tps_relative=c.ram_byte(0x31b),ect_ref=word(c,0x331),ect_working=c.ram_byte(0x333)))
    class Trace(Bench):
        active=False
        stage=0
        def rb(self,a):
            v=super().rb(a)
            consumer.access(self,'read',a,v)
            if self.active:producer.access(self,'read',a,v)
            return v
        def wb(self,a,v):
            super().wb(a,v)
            consumer.access(self,'write',a,v)
            if self.active:producer.access(self,'write',a,v)
        def adc_value(self,ch):
            v=super().adc_value(ch)
            if self.active:producer.query(self,ch,v)
            return v
        def step(self,pc):
            if self.active:
                stage=max(i for i,(t,_,_,_) in enumerate(SCHEDULE) if (self.clk-self.t0)/FSYS>=t)
                if stage!=self.stage:
                    self.stage=stage;_,ect,mp,tp=SCHEDULE[stage];self.adc_in.update(CoolantC=ect,MapRaw=mp,ThrottleRaw=tp);snapshot(self,'INPUT_CHANGE',pc);emit('STAGE',stage,ect,mp,tp)
                if pc in (0x7e60,0x0a200,0x1675c):snapshot(self,'BOUNDARY_IN',pc)
                cap.before(self,pc)
                consumer.begin(self,pc)
                producer.begin(self,pc)
            super().step(pc)
            if self.active:
                consumer.finish(self,pc)
                producer.finish(self,pc)
                cap.after(self,pc)
                if pc==0x7f3e:snapshot(self,'FILTER_ROUTINE_OUT',pc)
    cpu=Trace(image,eq,pins,edges,timeline,500,{'CoolantC':25,'AirC':25,'MapRaw':77,'ThrottleRaw':40},FSYS);cpu.div_policy='halt'
    try:
        result['nativeAttempted']=True
        check(cpu.boot(FSYS//2)==0x0d0ae,'unexpected MAIN entry');cpu.active=True;snapshot(cpu,'BOOT',-1)
        result['boot_clock']=cpu.t0
        check(cpu.run(cpu.t0+round(DURATION*FSYS)) is False,'unexpected stop');snapshot(cpu,'END',-1);result['run_ok']=True
    finally:
        (t/'producer11_observations.json').write_text(json.dumps(producer.report(),indent=2))
        (t/'consumer10_observations.json').write_text(json.dumps(consumer.report(),indent=2))
        (t/'maptps07_observations.json').write_text(json.dumps(cap.report(),indent=2))
        if rows:
            with (t/'trace.csv').open('w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
        result.update(cam_errors=cpu.cam_err_events,division_overflows=cpu.div_overflows,events=dict(Counter(r['event'] for r in rows)),filter_rows=len(cap.rows),coefficient_rows=len(cap.coeffs))
    check(not cpu.div_overflows and cpu.cam_err_events==0,'fixture execution errors');check(bytes(cpu.mem[:len(image)])==image,'FLASH changed')
    check(sum(r['event']=='INPUT_CHANGE' for r in rows)==len(SCHEDULE)-1,'input schedule incomplete')
    complete=[r for r in cap.rows if r.get('comparable')];check(complete,'no comparable filter observations');check(all(r['match'] for r in complete),'filter mismatch');check(all(r['match'] for r in cap.coeffs),'coefficient store mismatch')
    check(all(any(r['ptr']==p for r in complete) for p in (0x8329,0x832d)),'missing comparable MAP or TPS history observations')
    check(all(any(r['offset']==p for r in cap.coeffs) for p in (0x32c,0x330)),'missing MAP or TPS coefficient stores')
    check(not cap.stack and not cap.pending,'incomplete observation tail')
    result.update(status='BLOCKED_OR_FAIL',schedule=SCHEDULE,comparable=len(complete),noncomparable=len(cap.rows)-len(complete),matches=sum(r['match'] for r in complete),by_pointer={WORDS[p]:dict(count=sum(r['ptr']==p for r in complete),coefficients=sorted({r['coefficient'] for r in complete if r['ptr']==p}),temperature_references=sorted({r['temperature_reference'] for r in complete if r['ptr']==p})) for p in WORDS},lookup_calls=dict(Counter(str(r['call_pc']) for r in cap.coeffs)),lookup_reference_codes={hex(p):sorted({r['input_a'] for r in cap.coeffs if r['offset']==p}) for p in (0x32c,0x330)},lookup_coefficients={hex(p):sorted({r['stored'] for r in cap.coeffs if r['offset']==p}) for p in (0x32c,0x330)},unattributed=len(cap.unattributed),physical='DEFERRED',acquisition_identity='UNKNOWN',additive_global_coverage=0)
    # Retain per-site zero counts. The stationary profile may not enter gear-dependent paths.
    counts=Counter(r['pc'] for r in consumer.rows)
    result.update(consumer_sites={hex(pc):counts[pc] for pc in SITES},consumer_rows=len(consumer.rows),
                  consumer_matches=sum(r['match'] for r in consumer.rows),
                  consumer_incomplete=len(consumer.report()['incomplete']))
    result['status']='BLOCKED_OR_FAIL'
    check(not consumer.report()['incomplete'],'incomplete selected instruction')
    check(all(r['match'] for r in consumer.rows),'selected byte access mismatch')
    check(all(counts[pc]>0 for pc in (0x16774,0x168ae,0x11c90,0x11c94,0x11c9a,0x7e66,0x7e6a,0x7ea6,0x7eaa)),'required observation site not reached')
    result.update(producer_audit(producer.report()))
    result['status']='NATIVE_PRODUCER11_SCOPED_PASS'
    emit('PASS',result)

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
    if sys.argv[1:]==['--self-test']:consumer_self_test();return 0
    if sys.argv[1:]==['--filter-self-test']:self_test();return 0
    check(__debug__,'do not use -O')
    local=len(sys.argv)==4 and sys.argv[1]=='--pinned-local'
    local_source=Path(sys.argv[2]).resolve() if local else None
    desk=Path(sys.argv[3]).resolve() if local else desktop()
    check(desk.is_dir(),'output directory unavailable')
    roots=[desk/'repo',Path.home()/'Downloads',desk]
    with tempfile.TemporaryDirectory(prefix='07_consumer10_') as td:
        t=Path(td); old=Path.cwd()
        result=dict(status='BLOCKED_OR_FAIL',source_commit=BASE,rom_sha256=ROM_SHA,
                    runner_sha256=sha(Path(__file__).read_bytes()),pins=PINS,
                    scope='Offline passive ADC/raw/working publication and inherited consumer/filter observations; no acquisition identity or hardware changes',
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
        archive=desk/('07_PRODUCER11_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.zip')
        files={name:(t/name).read_bytes() for name in ('summary.json','full.log','trace.csv','maptps07_observations.json','consumer10_observations.json','producer11_observations.json') if (t/name).is_file()}
        files['runner.py']=Path(__file__).read_bytes()
        with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
            for name,data in files.items():z.writestr(name,data)
            z.writestr('SHA256SUMS.txt',''.join(sha(data)+'  '+name+'\n' for name,data in sorted(files.items())))
        with zipfile.ZipFile(archive) as z:check(z.testzip() is None,'archive CRC')
        print(result['status'],archive,'SHA256',sha(archive.read_bytes()),flush=True)
        return int(result['status']!='NATIVE_PRODUCER11_SCOPED_PASS')
if __name__=='__main__':sys.exit(main())
