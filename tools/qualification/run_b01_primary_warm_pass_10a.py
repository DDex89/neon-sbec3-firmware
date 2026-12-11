#!/usr/bin/env python3
"""B01 primary-ROM warm retention and first complete foreground pass; unchanged ROMs."""
import argparse, hashlib, json, platform, subprocess, sys, tempfile, traceback, zipfile
from datetime import datetime, timezone
from pathlib import Path

TASK='B01-AB-PRIMARY-WARM-PASS-10A'
PARENT_TASK='B01-AB-PRIMARY-WARM-PASS-10'
PINS=('804af3afbc053940aba680dd3c234df2c558ce55',)
BRANCH='ecu/03-sbec3-stock-b01-b02'
FIXTURE='tools/crank_cam_fixture.py'
FIXTURE_BLOB='d7a0543a9dc427ccf768d5a93d2e177f3edce901'
CORE_BLOB='6d3b53e241085d4f686af59a06cb5a3c05315d37'
FRAMES_BLOB='2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7'
ROMS={
 '05293013AC':('05293013AC','e2cd98527a32d0618d0c3f0bc0b637440d3a10e3447f93a51ae2fff49e539f23'),
}
# Source-derived family landmarks, primary ROM identity independently guarded.
# reset, entry, qualified, hold, ADC poll, first key wait, rekey poll, NV end
LAYOUT={ '04887050':(0x0C760,0x0D328,0x0D358,0x0E722,0x0D40C,0x0D508,0x0D518,0x010A),
         '05293013AC':(0x0C860,0x0D46C,0x0D49C,0x0E822,0x0D55A,0x0D656,0x0D666,0x013A)}
# Verified from each family's MainLoop tail after CheckPowerDown, before JMP MainLoop.
MAIN_TAIL={'04887050':(0x0D0AE,0x0D312), '05293013AC':(0x0D1EE,0x0D456)}
# Code landmarks are family-specific; option bytes are ROM-specific.
FLEX_GATE={'04887050':(0x0CF48,0x0CF7C), '05293013AC':(0x0D088,0x0D0BC)}
STOCK_OPTIONS0324={'04887050':0x72, '05293013AC':0x32}
SEEDS=(0x032F,0x0390)
CASES=tuple((scenario,seed) for scenario in ('early','held') for seed in SEEDS)
PLANNED=len(ROMS)*len(CASES)
FSYS=16_777_216
WIN=Path('/mnt/c/Users/HellF')

def sha(b):return hashlib.sha256(b).hexdigest()
def git_bytes(root,*args):
    p=subprocess.run(['git','-C',str(root),*args],capture_output=True)
    if p.returncode:
        raise RuntimeError(f'git {args!r} in {root}: exit {p.returncode}; stderr={p.stderr.decode(errors="replace").strip()}')
    return p.stdout

def git(root,*args):return git_bytes(root,*args).decode().strip()

def export_snapshot(repo,pin,dest,emit):
    # Read immutable blobs directly. No clone, checkout, branch changes or filters.
    # This is a disposable execution snapshot, not a Git worktree for edits.
    assert git(repo,'rev-parse',pin+'^{commit}')==pin
    dest.mkdir(parents=True,exist_ok=False)
    verified={}
    paths=('tools','src/04887050','src/05293013AC')
    tree=git_bytes(repo,'ls-tree','-r','-z',pin,'--',*paths)
    for item in tree.split(b'\0'):
        if not item:continue
        meta,name=item.split(b'\t',1);mode,kind,oid=meta.decode().split();name=name.decode('utf-8')
        if not name.endswith(('.py','.json','.asm')):continue
        p=Path(name)
        if kind!='blob' or mode not in ('100644','100755') or p.is_absolute() or '..' in p.parts:
            raise RuntimeError(f'Unexpected tree entry: {name} {meta!r}')
        blob=git_bytes(repo,'cat-file','blob',oid)
        actual=hashlib.sha1(b'blob '+str(len(blob)).encode()+b'\0'+blob).hexdigest()
        if actual!=oid:raise RuntimeError(f'Git blob mismatch: {name}')
        target=dest/p;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(blob)
        assert target.read_bytes()==blob,name
        verified[name]=oid
    required={FIXTURE:FIXTURE_BLOB,'tools/cpu16sim.py':CORE_BLOB,'tools/cpu16frames.py':FRAMES_BLOB,'tools/build.py':'76ca08951e21a5f2e41dad7a9702cff89e97dde3','tools/asm16.py':'3e03aec374e4712e1f29f5df9ce8cb1c725a037f','tools/variants.json':'e5cead655c90cdac57c6ca1ba98438218b63825d'}
    for parent in ('04887050','05293013AC'):
        for name in ('00_equates.asm','bank0.asm','bank1.asm'):
            path=f'src/{parent}/{name}'
            if path not in verified:raise FileNotFoundError(path)
    for name in ('tools/cpu16.py','tools/cpu16_isa.json'):
        if name not in verified:raise FileNotFoundError(name)
    for name,oid in required.items():assert verified.get(name)==oid,(name,verified.get(name),oid)
    emit(f'Verified immutable snapshot {pin}: {len(verified)} Git blobs')
    return verified
def candidates(a):
    rs=[a.stock,*a.rom_dir,Path.cwd(),WIN/'Desktop/Repo',WIN/'Downloads',WIN/'Desktop',Path.home()/'neon-sbec3-firmware',Path('/tmp/b02_trim_warm_cm6e80r4/stock'),Path('/tmp/b01_roms__vh48cjx')]
    rs+=sorted(Path('/tmp').glob('b02_trim_warm_*/stock'))+sorted(Path('/tmp').glob('b01_roms_*'))
    return list(dict.fromkeys(x.resolve() for x in rs if x is not None and x.is_dir()))
def find_stock(rs):
    for r in rs:
        for p in (r,r/'stock',r/'neon-sbec3-firmware',*sorted(r.glob('*sbec3*'))):
            if not p.is_dir():continue
            try:
                if git(p,'rev-parse','--show-toplevel')!=str(p.resolve()):continue
            except (OSError,RuntimeError):continue
            for pin in PINS:
                try:
                    if git(p,'rev-parse',pin+':'+FIXTURE)==FIXTURE_BLOB and git(p,'rev-parse',pin+':tools/cpu16sim.py')==CORE_BLOB:return p,pin
                except (OSError,RuntimeError):continue
    raise FileNotFoundError('pinned Stock checkout missing; supply --stock PATH; no network used')
def locate(pn,expected,rs):
    for r in rs:
        for p in (r/(pn+'.bin'),r/'roms'/(pn+'.bin'),r/'references'/pn/'original/flash.bin',*r.glob('*/roms/'+pn+'.bin')):
            if p.is_file() and p.stat().st_size==131072:
                b=p.read_bytes()
                if sha(b)==expected:return b,str(p)
    # Search named binary candidates in the owner's known project directories.
    # No network, extraction or modification of the originals. A filename is
    # only a discovery hint; the exact size and digest are mandatory.
    roots=[r for r in rs if r not in (Path('/'),Path('/tmp'),Path.home(),WIN,WIN/'Desktop',WIN/'Downloads')]
    roots.extend(r for r in (WIN/'Desktop/Repo',WIN/'Downloads') if r.is_dir())
    seen=set()
    for root in dict.fromkeys(roots):
        for pattern in (f'**/*{pn}*',f'**/*{pn.lstrip("0")}*'):
            for p in root.glob(pattern):
                try:
                    if p in seen or not p.is_file():continue
                    seen.add(p)
                    if p.stat().st_size==131072:
                        b=p.read_bytes()
                        if sha(b)==expected:return b,str(p)
                    if p.suffix.lower()=='.zip':
                        with zipfile.ZipFile(p) as z:
                            for entry in z.infolist():
                                if entry.file_size==131072:
                                    b=z.read(entry)
                                    if sha(b)==expected:return b,str(p)+'!'+entry.filename
                except (OSError,RuntimeError,zipfile.BadZipFile):continue
    raise FileNotFoundError(f'{pn} exact ROM {expected}; supply --rom-dir PATH containing original 131072-byte image')

def locate_or_rebuild(pn,expected,rs,repo,copy,emit):
    # Use the pinned, read-only exported stock source. Only a verified exact
    # image may enter the unchanged offline qualification routine.
    try:
        return locate(pn,expected,[*rs,repo])
    except FileNotFoundError as exc:
        emit(str(exc))
    spec=json.loads((copy/'tools/variants.json').read_text(encoding='utf-8'))
    if spec[pn]['size']!=131072 or spec[pn]['sha256']!=expected:
        raise RuntimeError('Pinned build metadata differs from expected ROM identity')
    proc=subprocess.run([sys.executable,str(copy/'tools/build.py'),pn],
                        cwd=copy,capture_output=True,text=True,timeout=180)
    emit('Stock reconstruction exit '+str(proc.returncode))
    if proc.stdout:emit(proc.stdout.rstrip())
    if proc.stderr:emit(proc.stderr.rstrip())
    if proc.returncode:
        raise RuntimeError('Stock reconstruction did not verify')
    path=copy/'build'/(pn+'.bin')
    image=path.read_bytes()
    if len(image)!=131072 or sha(image)!=expected:
        raise RuntimeError('Rebuilt image failed independent size/SHA-256 check')
    emit('Reconstructed byte-identical stock ROM: '+pn+' '+sha(image))
    return image,'verified stock reconstruction from '+PINS[0]

def validate_retention(expected, observed, stage):
    assert observed==expected, (stage, 'SRI', hex(expected), hex(observed))

def validate_vss_word(word, counter, stage):
    assert 0 <= counter <= 255 and word==((counter<<8)|(counter^255)), (stage,'VSS publication',hex(word),hex(counter))

def validate_stock_flex_gate(image,pn,parent):
    assert ROMS[pn][0]==parent, ('ROM/family mismatch',pn,parent)
    gate,skip=FLEX_GATE[parent]
    actual=image[0x0324]
    expected=STOCK_OPTIONS0324[pn]
    assert actual==expected and not (actual&1), ('stock Flex Fuel gate',pn,hex(actual),hex(expected))
    return gate,skip,actual

def execute(image,pn,parent,scenario,seed,emit):
    from crank_cam_fixture import Bench,Timeline,labels
    reset,entry,qualified,hold,adc_poll,keywait,rekey,nv_end=LAYOUT[parent]
    eq=labels(parent)
    expected_main,tail=MAIN_TAIL[parent]
    gate,skip,stock_option=validate_stock_flex_gate(image,pn,parent)
    emit(f'ROM {pn}: Options0324={stock_option:02X}; bit0=0; family gate {gate:05X} -> {skip:05X}')
    assert eq['ResetF09']>=nv_end and eq['ResetF09']+1<=({'04887050':0x06FF,'05293013AC':0x0725}[parent])
    class Observer(Bench):
        def __init__(self):
            super().__init__(image,eq,{'crank':0,'cam':0},[],Timeline([(0,800),(720,800)],FSYS),0,{},FSYS)
            self.div_policy='halt';self.off=False;self.active=False;self.current_pc=None
            self.counts={'entry':0,'qualified':0,'hold':0,'adc':0,'keywait':0,'rekey':0};self.first_checksum=None;self.warm_gate=False;self.gate_trace=[]
        def rb(self,a):
            v=super().rb(a)
            if a==0xF8800:return (v&~8)|(8 if self.off else 0)
            if self.active and self.current_pc==adc_poll+6 and a==0xFF711:return 0xFF
            return v
        def check_sum(self):
            actual=self.ram_word(6);expected=sum(self.mem[0xF8008:0xF8000+nv_end])&0xFFFF
            assert actual==expected,(hex(actual),hex(expected))
            return actual
        def step(self,pc):
            self.current_pc=pc
            if self.active:
                for k,site in (('entry',entry),('qualified',qualified),('hold',hold),('adc',adc_poll),('keywait',keywait),('rekey',rekey)):
                    if pc==site:self.counts[k]+=1
                if pc==hold and scenario=='early' and self.counts['hold']==3:self.off=False
                if pc==keywait:
                    if self.counts['keywait']==1:
                        self.first_checksum=self.check_sum()
                        assert all(self.rw(0xF8000+eq[f'IoInjector{i}'])==0 for i in range(6))
                    if scenario=='held' and self.counts['keywait']==4:self.off=False
            if self.warm_gate and pc==gate:
                cleared=self.ram_word(eq['ResetF09'])
                assert cleared==0, ('ResetF09 before disabled flex branch',hex(cleared))
                super().step(pc)
                target=(self.pk<<16)|self.pc
                assert target==skip, ('disabled flex branch target',hex(target),hex(skip))
                self.gate_trace.append({'pc':gate,'next_pc':target,'reset_f09':cleared})
                return
            super().step(pc)
    cpu=Observer();cpu.ram_word(6,1)
    main=cpu.boot(FSYS//2)
    assert main==expected_main,(hex(main),hex(expected_main))
    assert cpu.ram_word(6)==0x4AB6,('cold marker',hex(cpu.ram_word(6)))
    emit(f'cold MainLoop ${main:05X}; marker 4AB6')
    # Directed RAM-only seed; no EEPROM writes or mileage events are synthesized.
    # Match the existing reset baseline to avoid introducing a fictitious mileage delta.
    cpu.ram_word(eq['SriMileage'],seed)
    cpu.ram_word(eq['ResetF09'],seed)
    validate_retention(seed,cpu.ram_word(eq['SriMileage']),'cold seed')
    emit(f'synthetic retained SRI seed {seed:04X}; ResetF09 set to same baseline')
    cpu.active=True;cpu.off=True
    assert cpu.run(cpu.clk+10*FSYS,stop_pc=reset),('reset not reached',cpu.counts,hex(cpu.pk<<16|cpu.pc))
    second=cpu.check_sum();assert cpu.first_checksum is not None
    assert cpu.counts['qualified']==1 and cpu.counts['rekey']==64,cpu.counts
    assert cpu.counts['entry']>0 and cpu.counts['hold']>0,cpu.counts
    assert cpu.rb(0xFFA41)&0x10
    if scenario=='early':assert cpu.counts['hold']==3 and cpu.counts['adc']==0,cpu.counts
    else:assert cpu.counts['keywait']>=4 and cpu.counts['adc']>0,cpu.counts
    before=cpu.ram_word(eq['SriMileage'])
    validate_retention(seed,before,'shutdown Reset entry')
    emit(f'reset boundary: {cpu.counts}; checksums {cpu.first_checksum:04X}/{second:04X}')
    cpu.active=False;cpu.warm_gate=True
    assert cpu.run(cpu.clk+FSYS,stop_pc=main),('warm MainLoop not reached',hex(cpu.pk<<16|cpu.pc))
    assert cpu.ram_word(6)==0x4AB5,('warm marker',hex(cpu.ram_word(6)))
    assert not cpu.div_overflows
    at_main=cpu.ram_word(eq['SriMileage'])
    baseline=cpu.ram_word(eq['ResetF09'])
    validate_retention(seed,at_main,'warm Main entry')
    assert baseline==0, ('stock flex-disabled ResetF09',hex(baseline))
    assert len(cpu.gate_trace)==1, ('warm flex gate observation',cpu.gate_trace)
    cpu.warm_gate=False
    assert not cpu.off and not cpu.isr_stack,('warm boundary context',cpu.off,cpu.isr_stack)
    start_clk=cpu.clk
    counter_before=cpu.ram_byte(eq['MainLoopCounter'])
    flags_before=cpu.ram_byte(eq['EepromFlags'])
    emit(f'warm entry {main:05X}; SRI {at_main:04X}; ResetF09 {baseline:04X}; counter {counter_before:02X}; queue flags {flags_before:02X}')
    # Distinct intermediate stop avoids a zero-instruction run to the same PC.
    # This is the actual foreground continuation, not a forced PC or marker.
    assert cpu.run(cpu.clk+FSYS,stop_pc=tail),('first MainLoop tail not reached',hex(cpu.pk<<16|cpu.pc))
    assert not cpu.isr_stack,('tail inside ISR',cpu.isr_stack)
    tail_word=cpu.ram_word(6)
    tail_vss=cpu.ram_byte(eq['VssQualifiedEventCounterLow'])
    validate_vss_word(tail_word,tail_vss,'first MainLoop tail')
    assert tail_word!=0x4AB5,('quiet VSS word still equals warm marker',hex(tail_word))
    at_tail=cpu.ram_word(eq['SriMileage'])
    validate_retention(seed,at_tail,'first MainLoop tail')
    emit(f'foreground tail {tail:05X}; VSS word {tail_word:04X}; SRI {at_tail:04X}')
    assert cpu.run(cpu.clk+FSYS,stop_pc=main),('second MainLoop entry not reached',hex(cpu.pk<<16|cpu.pc))
    assert cpu.clk>start_clk and not cpu.isr_stack and not cpu.div_overflows
    final_sri=cpu.ram_word(eq['SriMileage'])
    validate_retention(seed,final_sri,'second MainLoop entry')
    final_word=cpu.ram_word(6)
    final_vss=cpu.ram_byte(eq['VssQualifiedEventCounterLow'])
    validate_vss_word(final_word,final_vss,'second MainLoop entry')
    return {'main_pc':f'{main:05X}','tail_pc':f'{tail:05X}','cold_marker':'4AB6','warm_marker':'4AB5','counts':cpu.counts,'checksums':[cpu.first_checksum,second],'synthetic_sri_seed':seed,'sri_at_reset':before,'sri_at_main':at_main,'reset_f09_at_main':baseline,'options0324':stock_option,'warm_flex_gate_trace':cpu.gate_trace,'sri_at_tail':at_tail,'sri_at_second_main':final_sri,'vss_low_at_tail':tail_vss,'vss_low_at_second_main':final_vss,'vss_word_at_tail':tail_word,'vss_word_at_second_main':final_word,'counter_before':counter_before,'counter_after':cpu.ram_byte(eq['MainLoopCounter']),'queue_flags_before':flags_before,'queue_flags_after':cpu.ram_byte(eq['EepromFlags']),'foreground_model_clocks':cpu.clk-start_clk,'faults':cpu.faults,'boundary':'second MainLoop entry after one complete foreground pass; synthetic RAM seed; ideal QSPI, no physical EEPROM persistence assertion'}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--stock',type=Path);p.add_argument('--rom-dir',type=Path,action='append',default=[]);p.add_argument('--output',type=Path,default=WIN/'Desktop' if (WIN/'Desktop').is_dir() else Path.home()/'Desktop');a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
    work=Path(tempfile.mkdtemp(prefix='b01_warm_main_'));log=work/'full.log'
    result={'id':TASK,'planned':PLANNED,'passed':0,'status':'BLOCKED','python':platform.python_version(),'platform':platform.platform(),'runner_sha256':sha(Path(__file__).read_bytes()),'cases':[]}
    with log.open('w',encoding='utf-8',buffering=1) as f:
        def emit(s):print(s,flush=True);f.write(str(s)+'\n')
        try:
            assert __debug__,'assertions disabled';rs=candidates(a);repo,pin=find_stock(rs);result.update(stock_pin=pin,parent_task=PARENT_TASK,execution_mode='read_only_git_blob_snapshot',branch_created=False);emit(f'Stock {repo} {pin}')
            copy=work/'stock';result['verified_files']=export_snapshot(repo,pin,copy,emit)
            sys.dont_write_bytecode=True;sys.path.insert(0,str(copy/'tools'))
            for pn,(parent,expected) in ROMS.items():
                try:im,source=locate_or_rebuild(pn,expected,rs,repo,copy,emit);emit(f'ROM {pn} {source} {sha(im)}')
                except Exception as exc:
                    emit(repr(exc));result['cases'].extend({'rom':pn,'scenario':s,'synthetic_sri_seed':seed,'status':'BLOCKED','error':repr(exc)} for s,seed in CASES);continue
                for scenario,seed in CASES:
                    row={'rom':pn,'source':source,'rom_sha256':sha(im),'family_source':parent,'scenario':scenario,'synthetic_sri_seed':seed,'status':'FAIL'};emit(f'BEGIN {pn} {scenario} seed={seed:04X}')
                    try:row.update(execute(im,pn,parent,scenario,seed,emit));row['status']='PASS'
                    except Exception as exc:row['error']=repr(exc);emit(traceback.format_exc())
                    result['cases'].append(row);emit(json.dumps(row,sort_keys=True))
            result['passed']=sum(r['status']=='PASS' for r in result['cases']);result['status']='PASS' if result['passed']==PLANNED else 'PARTIAL' if result['passed'] else 'BLOCKED_OR_FAIL'
        except Exception as exc:
            result['error']=repr(exc);emit(traceback.format_exc())
            if not result['cases']:
                result['cases']=[{'rom':pn,'scenario':sc,'synthetic_sri_seed':seed,'status':'BLOCKED','error':repr(exc)} for pn in ROMS for sc,seed in CASES]
        emit(f"SUMMARY {result['status']} {result['passed']}/{PLANNED}")
    result['log_sha256']=sha(log.read_bytes());(work/'result.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    z=a.output/('B01_PRIMARY_WARM_PASS_10A_NATIVE_'+datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%f')+'.zip')
    with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as f:
        for path,name in ((log,'full.log'),(work/'result.json','result.json'),(Path(__file__),'runner.py')):f.write(path,name)
    print('RESULT ZIP:',z,flush=True);return int(result['status']!='PASS')
if __name__=='__main__':sys.exit(main())
