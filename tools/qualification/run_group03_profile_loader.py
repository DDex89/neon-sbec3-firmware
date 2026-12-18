#!/usr/bin/env python3
"""Constructor-only qualification of exact-ROM profiles; produce a redacted ZIP receipt."""
import argparse
from datetime import datetime, timezone
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import traceback
import zipfile

from group03_profile_loader import (ROOT, CATALOGUE, catalogue, load_profile, new_profile_session,
                                    sha256, git_blob)
import crank_cam_fixture as fixture
from group03_session_factory_current import probe
from cpu16sim import RAM_BASE

CORE_PINS = {
    'tools/cpu16.py': '9da4a5068bda97cd35f7b0f7556c166edeee2085',
    'tools/cpu16_isa.json': '7cc7427ae08bd042e4ec007aab8f3458257d5742',
    'tools/cpu16sim.py': '6d3b53e241085d4f686af59a06cb5a3c05315d37',
    'tools/cpu16frames.py': '2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7',
    'tools/crank_cam_fixture.py': 'e116d33500ac4a1e0f95b43d99cc029bea532bcf',
    'tools/qualification/group03_session_factory_current.py': '40fe6d2ee4a6b7051734a3dd6c77e3265d7897f5',
    'tools/qualification/group03_input_ownership.py': 'd641f967cddb26d912c28b6d04240a31994b241a'
}
PARENTS = {'04887051': '04887050', '05293014AC': '05293013AC'}
ROWS = (96, 114, 137, 139, 152)


def defaults(image):
    return dict(image=image, init_pins={'crank':0,'cam':0}, edges=[],
                timeline_points=[[0,800],[720,800]], start_deg=0, adc={'MapRaw':77}, fsys=16777216)


def rejected(fn, contains=None):
    try:
        fn()
    except ValueError as e:
        return contains is None or contains in str(e)
    return False


def run_one(image, pn, spec):
    p = load_profile(image, pn)
    data = defaults(bytearray(image))
    a = new_profile_session(data, pn)
    b = new_profile_session(data)  # digest-based auto-selection
    checks = {
        'identity': p.part_number == pn and p.digest == spec['sha256'],
        'auto_selection': b.rom_profile == p,
        'real_bench': isinstance(a, fixture.Bench) and isinstance(b, fixture.Bench),
        'same_initial_ram': a.mem == b.mem,
        'exact_flash': bytes(a.mem[:len(image)]) == image,
        'separate_memory': a.mem is not b.mem,
        'exact_symbol_map': a.eq == b.eq == p.equates(),
        'separate_symbols': a.eq is not b.eq,
        'exact_mux': a.adc_mux == b.adc_mux == dict(p.adc_mux),
        'separate_mux': a.adc_mux is not b.adc_mux,
        'exact_thermistor': a.therm == b.therm == {k:list(v) for k,v in p.therm},
        'separate_thermistor': a.therm is not b.therm and all(a.therm[k] is not b.therm[k] for k in a.therm),
        'fault_own_bytes': p.fault_table == image[p.fault_start:p.fault_start+2080],
        'fault_own_digest': sha256(p.fault_table) == spec['spans']['fault_table']['sha256'],
        'fault_names': a.fault_names == b.fault_names == dict(p.fault_names) and len(a.fault_names)==208,
        'separate_fault_names': a.fault_names is not b.fault_names,
        'report_fault_entry': a.rf_addr == b.rf_addr == spec['report_fault'],
        'cam_count': a.cce_addr == b.cce_addr == RAM_BASE + a.eq['CamCrankCount689'],
        'separate_timeline': a.timeline is not b.timeline and a.timeline.seg is not b.timeline.seg,
        'separate_edges': a.edges is not b.edges and a.edges is not data['edges'],
        'raw_unknown_preserved': all(n == f'${dict(p.raw_mux)[k]:04X}' for k,n in p.adc_mux if n.startswith('$')),
        'zero_steps': a.steps == b.steps == 0,
    }
    if pn not in PARENTS:
        eq = fixture.labels(pn)
        fixture.apply_image_profile(image, eq)
        old = fixture.Bench(image, eq, {'crank':0,'cam':0}, [], fixture.Timeline([[0,800],[720,800]],16777216), 0, {'MapRaw':77},16777216)
        checks['legacy_analog_equivalence'] = old.adc_mux == a.adc_mux and old.therm == a.therm
        checks['legacy_constructor_state_equivalence'] = all(getattr(old,k) == getattr(a,k) for k in
            ('eq','cce_addr','rf_addr','mem','pin','edges','adc_in','clk','steps','tflg1','tflg2','tic','pacnt'))
        if pn == '05269854':
            checks['854_explicit_fault_extension'] = old.fault_names == {} and len(a.fault_names)==208
        else:
            checks['legacy_fault_equivalence'] = old.fault_names == a.fault_names
        checks['legacy_zero_steps'] = old.steps == 0
    else:
        checks['expected_symbol_count'] = len(p.equates()) == {'04887051':878,'05293014AC':956}[pn]
        checks['expected_raw_unknown_count'] = sum(n.startswith('$') for _,n in p.adc_mux) == 5

    a.eq['probe'] = 1
    a.adc_mux.clear()
    a.therm['ThermistorHot'].clear()
    a.fault_names.clear()
    a.mem[RAM_BASE] = 99
    a.timeline.seg.clear()
    a.edges.append('probe')
    data['image'][0] ^= 1
    data['adc']['MapRaw'] = 1
    checks['mutations_isolated'] = ('probe' not in b.eq and len(b.adc_mux)==10 and
        len(b.therm['ThermistorHot'])==4 and len(b.fault_names)==208 and a.mem is not b.mem and
        b.mem[RAM_BASE] != 99 and b.timeline.seg and not b.edges and
        b.mem[0]==image[0] and a.mem[0]==image[0] and b.adc_in['MapRaw']==77)
    fresh = new_profile_session(defaults(image), pn)
    checks['fresh_session'] = fresh.rom_profile == p and fresh.fault_names == b.fault_names and fresh.mem == b.mem
    checks['fresh_zero_steps'] = a.steps == b.steps == fresh.steps == 0
    checks['wrong_pn_rejected'] = rejected(lambda:new_profile_session(defaults(image),'NOT-THIS-ROM'),'mismatch')
    checks['wrong_size_rejected'] = rejected(lambda:new_profile_session(defaults(image[:-1])),'size')
    corrupt = bytes([image[0]^1]) + image[1:]
    checks['single_byte_corruption_rejected'] = rejected(lambda:new_profile_session(defaults(corrupt)),'identity')
    checks['caller_equates_rejected'] = rejected(lambda:new_profile_session(dict(defaults(image),eq={'__pn__':pn})),'equates')
    checks['invalid_timeline_rejected'] = rejected(lambda:new_profile_session(dict(defaults(image),timeline_points=[[0,800],[0,800]])),'timeline')
    checks = {k:bool(v) for k,v in checks.items()}
    return dict(status='PASS' if all(checks.values()) else 'FAIL', checks=checks,
        passed=sum(checks.values()), total=len(checks), sha256=p.digest, source_kind=p.source_kind,
        symbols=len(p.equates()), fault_rows=len(p.fault_names), fault_table_sha256=sha256(p.fault_table),
        fault_start=p.fault_start, unknown_mux=[{'channel':k[0],'select':k[1],'raw':n} for k,n in p.adc_mux if n.startswith('$')],
        cpu_steps=0)


def find_images(roots, profiles):
    """Exact-size candidates only; no extraction to disk; bounded nested ZIP traversal."""
    by_hash = {s['sha256']:p for p,s in profiles.items()}
    found = {}
    stats = dict(exact_size_candidates=0, archives_opened=0, unreadable=0, archive_limits=0)
    def candidate(raw, origin):
        stats['exact_size_candidates'] += 1
        pn = by_hash.get(sha256(raw))
        if pn is not None:
            found.setdefault(pn,(raw,origin))
    def scan_zip(z, depth):
        stats['archives_opened'] += 1
        for entry in z.infolist():
            if entry.is_dir() or entry.flag_bits & 1:
                continue
            if entry.file_size == 131072:
                try: candidate(z.read(entry),'provided_zip')
                except (OSError, RuntimeError, zipfile.BadZipFile, NotImplementedError): stats['unreadable']+=1
            if entry.filename.lower().endswith('.zip'):
                if depth >= 3 or entry.file_size > 64*1024*1024:
                    stats['archive_limits'] += 1
                    continue
                try:
                    with zipfile.ZipFile(io.BytesIO(z.read(entry))) as inner:
                        scan_zip(inner,depth+1)
                except (OSError, RuntimeError, zipfile.BadZipFile, NotImplementedError): stats['unreadable']+=1
    seen=set()
    for root in roots:
        if not root.is_dir():
            continue
        for path, dirs, files in os.walk(root, followlinks=False):
            dirs[:] = [d for d in dirs if d not in ('.git','node_modules','__pycache__','.venv')]
            for name in files:
                if len(found)==len(profiles): return found,stats
                f=Path(path)/name
                try:
                    if f.is_symlink(): continue
                    canonical=f.resolve()
                    if canonical in seen: continue
                    seen.add(canonical)
                    length=f.stat().st_size
                    if length==131072: candidate(f.read_bytes(),'provided_file')
                    if f.suffix.lower()=='.zip':
                        if length > 512*1024*1024:
                            stats['archive_limits']+=1; continue
                        with zipfile.ZipFile(f) as z: scan_zip(z,0)
                except (OSError, RuntimeError, zipfile.BadZipFile, NotImplementedError): stats['unreadable']+=1
    return found,stats


def owner_roots():
    home=Path.home()
    dirs=[home/'Downloads',home/'Desktop'/'repo',home/'Desktop']
    if os.name=='nt':
        import winreg
        key=r'Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders'
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,key) as k:
            for name in ('{374DE290-123F-4565-9164-39C4925E467B}','Desktop'):
                try:
                    v=Path(os.path.expandvars(winreg.QueryValueEx(k,name)[0]))
                    if name=='Desktop': dirs.extend([v/'repo',v])
                    else: dirs.append(v)
                except OSError: pass
    return list(dict.fromkeys(dirs))


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--rom-dir',type=Path,action='append',default=[])
    ap.add_argument('--owner-search',action='store_true')
    ap.add_argument('--rebuild',action='store_true',help='assemble missing base ROMs and verify full SHA-256')
    ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args()
    report={'scope':'constructor qualification only, no reset or native execution','profiles':{},'new_native_executions':0,
            'runtime_profiles_qualified':0,'additive_coverage':0,'historical_native_coverage_unchanged':417}
    try:
        report['core_blobs'] = {p:git_blob((ROOT/p).read_bytes()) for p in CORE_PINS}
        if report['core_blobs'] != CORE_PINS: raise ValueError('core blob mismatch')
        profiles=catalogue()
        helpers=(fixture.adc_mux,fixture.thermistor_tables,fixture.fault_rows)
        found,stats=find_images(args.rom_dir+(owner_roots() if args.owner_search else []),profiles)
        report['search']=stats
        if args.rebuild:
            missing=[p for p in profiles if p not in PARENTS and p not in found]
            if missing:
                build=subprocess.run([sys.executable,str(ROOT/'tools/build.py'),*missing],cwd=ROOT,capture_output=True,text=True,check=True)
                report['build_stdout']=build.stdout
                for pn in missing:
                    image=(ROOT/'build'/f'{pn}.bin').read_bytes()
                    if sha256(image)!=profiles[pn]['sha256']: raise ValueError('rebuilt ROM digest mismatch')
                    found[pn]=(image,'reconstructed_hash_verified')
        for pn,spec in profiles.items():
            if pn not in found:
                report['profiles'][pn]={'status':'BLOCKED_EXACT_ROM_MISSING'}
                continue
            image,origin=found[pn]
            try: result=run_one(image,pn,spec)
            except Exception as exc: result={'status':'FAIL','error':str(exc),'traceback':traceback.format_exc()}
            report['profiles'][pn]=dict(result,provenance=origin)
        global_checks={'helpers_not_replaced':helpers==(fixture.adc_mux,fixture.thermistor_tables,fixture.fault_rows)}
        legacy=probe(fixture.Bench,fixture.Timeline)
        report['legacy_factory_probe']=legacy
        global_checks['legacy_empty_eq_factory']=legacy['passed']==legacy['total']
        for child,parent in PARENTS.items():
            if parent not in found: continue
            image=found[parent][0]
            spec=profiles[child]
            s=spec['spans']['fault_table']
            modified=bytearray(image)
            for i in ROWS: modified[s['start']+10*i+3]^=0xC0
            global_checks[child+'_fault_delta_reconstructed']=sha256(modified[s['start']:s['start']+s['length']])==s['sha256']
            global_checks[child+'_patched_parent_rejected']=rejected(lambda:load_profile(modified,child),'identity')
            if child in found:
                parsed=load_profile(found[child][0])
                global_checks[child+'_own_fault_attributes']=parsed.fault_table==modified[s['start']:s['start']+s['length']]
                global_checks[child+'_distinct_full_flash']=sha256(modified)!=parsed.digest
        if len(found) >= 2:
            first,second=list(found)[:2]
            a=new_profile_session(defaults(found[first][0]),first)
            b=new_profile_session(defaults(found[second][0]),second)
            global_checks['cross_rom_wrong_pn_rejected']=rejected(lambda:load_profile(found[first][0],second),'mismatch')
            global_checks['cross_rom_distinct_fault_metadata']=a.rom_profile.fault_table!=b.rom_profile.fault_table
            original=dict(b.fault_names)
            a.fault_names.clear()
            global_checks['cross_rom_fault_mutation_isolated']=b.fault_names==original and a.steps==b.steps==0
        if found:
            image=next(iter(found.values()))[0]
            with tempfile.TemporaryDirectory(prefix='g03_zip_probe_') as tmp:
                inner=io.BytesIO()
                with zipfile.ZipFile(inner,'w',zipfile.ZIP_DEFLATED) as z:
                    z.writestr('arbitrary-name.dat',image)
                with zipfile.ZipFile(Path(tmp)/'outer.zip','w',zipfile.ZIP_DEFLATED) as z:
                    z.writestr('nested.zip',inner.getvalue())
                recovered,stat=find_images([Path(tmp)],profiles)
                pn=next(p for p,s in profiles.items() if s['sha256']==sha256(image))
                global_checks['nested_archive_identity_search']=recovered.get(pn)==(image,'provided_zip') and stat['archives_opened']==2
            with tempfile.TemporaryDirectory(prefix='g03_tamper_') as tmp:
                p=Path(tmp)/CATALOGUE
                p.parent.mkdir(parents=True)
                p.write_bytes((ROOT/CATALOGUE).read_bytes()+b' ')
                global_checks['catalogue_tamper_rejected']=rejected(lambda:load_profile(image,root=Path(tmp)),'catalogue digest')
                p.write_bytes((ROOT/CATALOGUE).read_bytes())
                spec=next(s for s in profiles.values() if s['sha256']==sha256(image))
                source=Path(tmp)/next(iter(spec['sources']))
                source.parent.mkdir(parents=True)
                source.write_text('tampered')
                global_checks['source_tamper_rejected']=rejected(lambda:load_profile(image,root=Path(tmp)),'source blob')
        report['global_checks']=global_checks
        statuses=[r['status'] for r in report['profiles'].values()]
        report['passed_checks']=sum(r.get('passed',0) for r in report['profiles'].values())+sum(global_checks.values())
        report['total_checks']=sum(r.get('total',0) for r in report['profiles'].values())+len(global_checks)
        report['status']='FAIL' if 'FAIL' in statuses or not all(global_checks.values()) else ('PASS' if all(s=='PASS' for s in statuses) else 'PARTIAL')
    except Exception as exc:
        report.update(status='FAIL',error=str(exc),traceback=traceback.format_exc())
    for path in ('tools/qualification/group03_profile_loader.py','tools/qualification/group03_rom_catalogue.json','tools/qualification/run_group03_profile_loader.py'):
        report.setdefault('artifact_sha256',{})[path]=sha256((ROOT/path).read_bytes())
    report['python']=sys.version
    args.out.mkdir(parents=True,exist_ok=True)
    stamp=datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%fZ')
    target=args.out/f'GROUP03_PROFILE_LOADER_{stamp}.zip'
    raw=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode()
    with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED) as z:
        z.writestr('result.json',raw)
        z.writestr('SHA256SUMS.txt',sha256(raw)+'  result.json\n')
    print(json.dumps(report,indent=2,sort_keys=True))
    print(f'{target}  SHA256={sha256(target.read_bytes())}')
    return {'PASS':0,'FAIL':1,'PARTIAL':2}[report['status']]


if __name__=='__main__':
    raise SystemExit(main())
