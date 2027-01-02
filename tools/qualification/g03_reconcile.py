"""Replay the G03 SCI archive against the rebased fixture. Python 3.12 + Git."""
import argparse, collections, hashlib, json, subprocess, sys, tempfile, zipfile
from pathlib import Path
from io import BytesIO

OLD = '108c0fd66af047b93c0bd5ab746d3b4ea6b84fb4'
NEW = '3e4f3219173077ec8ed27772c277d8aa25616b8b'
EVIDENCE = 'docs/evidence/b01-warm-pass-history-2026-12-11/originals/'

def read(ref, path):
    return subprocess.check_output(['git','show',ref+':'+path])

def stage(root):
    files = ['tools/'+n for n in ('cpu16.py','cpu16sim.py','cpu16frames.py','cpu16_isa.json',
        'cpu16_timing.py','cpu16_cycles.json','crank_cam_fixture.py')] + ['emulator/peripherals.py']
    def put(ref, path):
        dest = root/path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(read(ref,path))
    for path in files:
        put(NEW,path)
    q = 'tools/qualification/'
    for name in ('group03_profile_loader','group03_input_ownership','group03_session_factory_current',
                 'run_group03_gap20','run_group03_irq19','run_group03_obd_mode02','run_group03_freeze_frame',
                 *('run_group03_profile_'+s for s in ('loader','reset_entry','mainloop','adc_cadence',
                   'crank_running','fault_consumer','qspi_latch'))):
        put(OLD,q+name+'.py')
    cat = q+'group03_rom_catalogue.json'
    put(OLD,cat)
    catalog = json.loads((root/cat).read_bytes())
    for profile in catalog['profiles'].values():
        for path in profile['sources']:
            put(catalog['source_commit'],path)

def replay(root, images, output, gap, irq, fsys=16777216):
    sys.path.insert(0,str(root/'tools/qualification'))
    import run_group03_gap20 as g, run_group03_irq19 as h
    # Hold stimulus clocks fixed. This checks model configuration sensitivity only.
    if fsys not in (16000000,16777216):
        raise ValueError(fsys)
    original = g.defaults
    g.defaults = h.defaults = lambda image: dict(original(image),fsys=fsys)
    g.Counter = collections.Counter
    refs = json.loads(zipfile.ZipFile(BytesIO(gap)).read('gap20.json'))
    prior = json.loads(irq)
    if prior['schedule'] != [list(v) for v in h.schedule()]:
        raise ValueError('schedule changed')
    wanted = {v['sha256']:k for k,v in g.catalogue().items()}
    found = {}
    for p in images.rglob('*'):
        if p.is_file() and p.stat().st_size == 131072:
            data = p.read_bytes()
            pn = wanted.get(hashlib.sha256(data).hexdigest())
            if pn:
                found[pn] = data
    if set(found) != set(g.EXPECTED):
        raise ValueError(sorted(set(g.EXPECTED)-set(found)))
    output.mkdir(exist_ok=False,parents=True)
    for pn,image in sorted(found.items()):
        rows = g.run(pn,image)
        if rows != refs[pn]:
            raise ValueError('GAP20 '+pn)
        result = json.loads(json.dumps(h.run((pn,image))[1]))
        baseline = prior['profiles'][pn]
        diff = sorted(k for k in result.keys() | baseline.keys() if result.get(k)!=baseline.get(k))
        (output/(pn+'.json')).write_text(json.dumps(dict(fsys=fsys,gap20_equal=True,irq19_diff=diff,irq19=result)))
        print(pn,'IRQ19 differences',diff,flush=True)

if __name__=='__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('images',type=Path)
    ap.add_argument('output',type=Path)
    ap.add_argument("--fsys",type=int,choices=(16000000,16777216),default=16777216)
    args = ap.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        stage(Path(tmp))
        replay(Path(tmp),args.images,args.output,read(OLD,EVIDENCE+'G03_GAP20.zip'),
               read(OLD,EVIDENCE+'G03_IRQ19.json'),args.fsys)
