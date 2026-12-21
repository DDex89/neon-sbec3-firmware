"""Trace stock freeze-frame requests and storage through 54 imposed cycles."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json, zipfile
from run_group03_profile_qspi_latch import (ROOT, SOURCE13, PINS, PATTERN, FSYS, MAX_CLK,
    RAM_BASE, layout, load_profile, new_profile_session, family, Timeline,
    edges_from_profile, run_pass, boot, sha256, git_blob, catalogue, find_images, require)

HEAD='77333e6c171730d8830ee4ddff116d49349963b4'
SUMMARY=SOURCE13/'GROUP03_PROFILE_QSPI_LATCH_20261221_005249_658800Z_SUMMARY.json'
PIN='46c295de796d82058b80995084daa0e7c4d319e7612b8323155c0719390d466b'
CYCLES=54

def run(task):
    pn,image,spec,out=task
    p=load_profile(image,pn)
    lay=layout(image,pn,spec,p)
    fl=family(pn)
    b=pn.startswith('052930')
    base=0xd7 if b else 0xcf
    offsets=list(range(base,base+14))+[fl['ff']-1,fl['ff'],fl['diag'],fl['mil']]
    watch={RAM_BASE+v for v in offsets}
    points=[(0,150),(720,1500),(720*CYCLES,1500)]
    tl=Timeline(points,FSYS)
    init,edges=edges_from_profile(json.loads((ROOT/PATTERN).read_text()),1,1,0,tl,0,CYCLES)
    cpu=new_profile_session(dict(image=image,init_pins=init,edges=edges,timeline_points=points,
        start_deg=0,adc={'MapRaw':77},fsys=FSYS),pn)
    def snap():
        return [cpu.mem[RAM_BASE+v] for v in offsets]
    sites={fl['freeze']:'capture',fl['freeze']+10:'priority_branch',
        0x1f99c if b else 0x1f8d2:'capture_rts',
        0x1f4a8 if b else 0x1f42e:'clear',0x1f25e if b else 0x1f240:'select',
        0x1fa50 if b else 0x1f982:'obd'}
    raw_step,raw_wb,raw_rb=cpu.step,cpu.wb,cpu.rb
    pc=None
    writes=[];events=[];passes=[];reads={};iteration=0
    def step(a):
        nonlocal pc
        pc=a
        if a in sites:
            e=dict(event=sites[a],pc=a,step=cpu.steps,clock=cpu.clk,iteration=iteration,
                a=cpu.a,b=cpu.b,state=snap(),write_index=len(writes),sp=(cpu.sk<<16)|cpu.sp)
            events.append(e)
            result=raw_step(a)
            e['next']=(cpu.pk<<16)|cpu.pc
        else:
            result=raw_step(a)
        pc=None
        return result
    def wb(a,v):
        a &= 0xfffff
        if a not in watch:
            return raw_wb(a,v)
        before=cpu.mem[a]
        result=raw_wb(a,v)
        writes.append([cpu.steps,cpu.clk,iteration,pc,a-RAM_BASE,before,cpu.mem[a],v&255])
        return result
    def rb(a):
        v=raw_rb(a)
        a &= 0xfffff
        if a in watch:
            key=(pc,a-RAM_BASE,v)
            if key not in reads:
                reads[key]=[0,cpu.steps,cpu.steps]
            reads[key][0]+=1
            reads[key][2]=cpu.steps
        return v
    initial=snap()
    cpu.step,cpu.wb,cpu.rb=step,wb,rb
    _,t0=boot(cpu,lay)
    boot_state=snap()
    end=t0+int(tl.clk(CYCLES*720))
    while cpu.clk<end:
        iteration+=1
        require(iteration<=420,'pass bound')
        run_pass(cpu,lay['entry'],cpu.clk+MAX_CLK)
        passes.append(dict(index=iteration-1,clock=cpu.clk,steps=cpu.steps,state=snap(),write_index=len(writes)))
        if iteration%100==0:print(pn,iteration,flush=True)
    ref=json.loads(SUMMARY.read_bytes())['profiles'][pn]['archive']
    path=SOURCE13/ref['filename']
    require(sha256(path.read_bytes())==ref['sha256'],'baseline hash')
    with zipfile.ZipFile(path) as z:
        old=json.loads(z.read('result.json'))
    data=dict(pn=pn,sha256=p.digest,source_head=HEAD,runner_sha256=sha256(Path(__file__).read_bytes()),
        baseline=ref,points=points,base=base,offsets=offsets,sites=sites,initial=initial,boot=boot_state,
        boot_clock=t0,end_clock=cpu.clk,deadline=end,passes=passes,writes=writes,events=events,final=snap(),
        reads=[list(k)+v for k,v in reads.items()],edges=[cpu.ei,len(edges)],
        same_prefix=all(all(passes[i][k]==v for k,v in prev.items()) for i,prev in enumerate(old['passes'])))
    raw=json.dumps(data,separators=(',',':'),sort_keys=True).encode()
    dest=out/f'G03_FREEZE_54_{pn}.zip'
    with zipfile.ZipFile(dest,'x',zipfile.ZIP_DEFLATED) as z:
        z.writestr('trace.json',raw)
        z.writestr('SHA256SUMS.txt',sha256(raw)+'  trace.json\n')
    print(pn,iteration,len(events),len(writes),data['same_prefix'],data['final'],flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--rom-dir',action='append',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    pins=dict(PINS)
    pins['tools/qualification/run_group03_profile_qspi_latch.py']='886ef61650411e85700badacff77bd5f996bfbde'
    require(all(git_blob((ROOT/k).read_bytes())==v for k,v in pins.items()),'source pin mismatch')
    require(sha256(SUMMARY.read_bytes())==PIN,'summary hash')
    specs=catalogue()
    found,_=find_images(args.rom_dir,specs)
    tasks=[(pn,found[pn][0],specs[pn],args.out) for pn in json.loads(SUMMARY.read_bytes())['profiles']]
    with ProcessPoolExecutor(max_workers=5) as pool:
        list(pool.map(run,tasks))
