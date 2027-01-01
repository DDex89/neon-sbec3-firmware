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
def execute(t, gitdir, log, result):
    def emit(*x): print(*x,file=log,flush=True)
    def git(*args): return subprocess.check_output(["git","-C",str(gitdir),*args],stderr=log,timeout=180)
    check(git("cat-file","-t",BASE).strip()==b"commit","source commit unavailable")
    root=t/"stock"
    for name,pin in PINS.items():
        b=git("show",BASE+":"+name)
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
    cycles=64
    timeline=Timeline([(0,800),(cycles*720,800)],FSYS)
    pins,edges=edges_from_profile(profile,1,1,0,timeline,500,cycles)
    cap=Capture();rows=[]
    def snapshot(c,event,pc):
        rows.append(dict(clock=c.clk,event=event,pc=pc,stage=c.stage,requested_map=c.adc_in['MapRaw'],requested_tps=c.adc_in['ThrottleRaw'],requested_ect=c.adc_in['CoolantC'],map_word=word(c,0x329),map_target=c.ram_byte(0x32b),map_coeff=c.ram_byte(0x32c),tps_history_word=word(c,0x32d),tps_working=c.ram_byte(0x32f),tps_coeff=c.ram_byte(0x330),tps_raw=c.ram_byte(0x31a),tps_baseline=c.ram_byte(0x009),tps_relative=c.ram_byte(0x31b),ect_ref=word(c,0x331),ect_working=c.ram_byte(0x333)))
    class Trace(Bench):
        active=False
        stage=0
        def step(self,pc):
            if self.active:
                stage=max(i for i,(t,_,_,_) in enumerate(SCHEDULE) if (self.clk-self.t0)/FSYS>=t)
                if stage!=self.stage:
                    self.stage=stage;_,ect,mp,tp=SCHEDULE[stage];self.adc_in.update(CoolantC=ect,MapRaw=mp,ThrottleRaw=tp);snapshot(self,'INPUT_CHANGE',pc);emit('STAGE',stage,ect,mp,tp)
                if pc in (0x7e60,0x0a200,0x1675c):snapshot(self,'BOUNDARY_IN',pc)
                cap.before(self,pc)
            super().step(pc)
            if self.active:
                cap.after(self,pc)
                if pc==0x7f3e:snapshot(self,'FILTER_ROUTINE_OUT',pc)
    cpu=Trace(image,eq,pins,edges,timeline,500,{'CoolantC':25,'AirC':25,'MapRaw':77,'ThrottleRaw':40},FSYS);cpu.div_policy='halt'
    try:
        result['nativeAttempted']=True
        check(cpu.boot(FSYS//2)==0x0d0ae,'unexpected MAIN entry');cpu.active=True;snapshot(cpu,'BOOT',-1)
        result['boot_clock']=cpu.t0
        check(cpu.run(cpu.t0+round(DURATION*FSYS)) is False,'unexpected stop');snapshot(cpu,'END',-1);result['run_ok']=True
    finally:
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
    result.update(status='NATIVE_MAPTPS_FILTER_OBSERVATION_PASS',schedule=SCHEDULE,comparable=len(complete),noncomparable=len(cap.rows)-len(complete),matches=sum(r['match'] for r in complete),by_pointer={WORDS[p]:dict(count=sum(r['ptr']==p for r in complete),coefficients=sorted({r['coefficient'] for r in complete if r['ptr']==p}),temperature_references=sorted({r['temperature_reference'] for r in complete if r['ptr']==p})) for p in WORDS},lookup_calls=dict(Counter(str(r['call_pc']) for r in cap.coeffs)),lookup_reference_codes={hex(p):sorted({r['input_a'] for r in cap.coeffs if r['offset']==p}) for p in (0x32c,0x330)},lookup_coefficients={hex(p):sorted({r['stored'] for r in cap.coeffs if r['offset']==p}) for p in (0x32c,0x330)},unattributed=len(cap.unattributed),physical='DEFERRED',acquisition_identity='UNKNOWN',additive_global_coverage=0)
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
    if sys.argv[1:]==['--self-test']:self_test();return 0
    check(__debug__,'do not use -O')
    desk=desktop()
    check(desk.is_dir(),'Desktop unavailable')
    roots=[desk/'repo',Path.home()/'Downloads',desk]
    with tempfile.TemporaryDirectory(prefix='07_maptps07_') as td:
        t=Path(td); old=Path.cwd()
        result=dict(status='BLOCKED_OR_FAIL',source_commit=BASE,rom_sha256=ROM_SHA,
                    runner_sha256=sha(Path(__file__).read_bytes()),pins=PINS,
                    scope='Offline passive FilterWord and coefficient observations; no hardware or calibration changes',
                    physical='DEFERRED',nativeAttempted=False,newNativeExecutions=0,additive_global_coverage=0)
        with (t/'full.log').open('w',encoding='utf-8') as log:
            print(platform.platform(),sys.version,'BASE',BASE,file=log,flush=True)
            try:
                source=find_source(t,roots,log)
                b=find_rom(roots)
                if b is not None:(t/(PN+'.bin')).write_bytes(b)
                os.chdir(t)
                execute(t,source,log,result)
                result['newNativeExecutions']=1
            except Exception:traceback.print_exc(file=log)
            finally:os.chdir(old)
            print('SUMMARY',result,file=log,flush=True)
        (t/'summary.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
        archive=desk/('07_MAPTPS07_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.zip')
        files={name:(t/name).read_bytes() for name in ('summary.json','full.log','trace.csv','maptps07_observations.json') if (t/name).is_file()}
        files['runner.py']=Path(__file__).read_bytes()
        with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
            for name,data in files.items():z.writestr(name,data)
            z.writestr('SHA256SUMS.txt',''.join(sha(data)+'  '+name+'\n' for name,data in sorted(files.items())))
        with zipfile.ZipFile(archive) as z:check(z.testzip() is None,'archive CRC')
        print(result['status'],archive,'SHA256',sha(archive.read_bytes()),flush=True)
        return int(result['status']!='NATIVE_MAPTPS_FILTER_OBSERVATION_PASS')
if __name__=='__main__':sys.exit(main())
