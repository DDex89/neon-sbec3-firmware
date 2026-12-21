"""Controlled CPU16 calls. Clear and populate using stock routines, without RAM seeding."""
import argparse,json
from pathlib import Path
from collections import Counter
from run_group03_freeze_frame import (HEAD, RAM_BASE, family, new_profile_session, sha256,
    find_images, catalogue, require, MAX_CLK, SUMMARY, PIN, PINS, ROOT, git_blob)
from run_group03_profile_loader import defaults
from group03_profile_loader import load_profile
from run_group03_profile_reset_entry import EXPECTED

def matrix(image,pn):
    b=pn.startswith('052930')
    base=RAM_BASE+(0xd7 if b else 0xcf)
    clear=0x1f4a8 if b else 0x1f42e
    capture=family(pn)['freeze']
    cpu=new_profile_session(defaults(image),pn)
    require(cpu.boot(MAX_CLK)==EXPECTED[pn][1],'boot')
    def frame():
        return list(cpu.mem[base:base+14])
    clock=cpu.clk
    records=[]
    def call(entry,priority=0,row=0):
        cpu.a,cpu.b,cpu.ix,cpu.xk=priority,row,(0xf006 if b else 0xf000),0
        before=frame()
        sp=cpu.sp
        steps=cpu.call(entry,max_steps=2000)
        addresses=sorted(a-base for a in cpu.writes if base<=a<base+14)
        require(cpu.clk==clock and cpu.sp==sp and (cpu.pk<<16|cpu.pc)==0xffffe,'return')
        result=dict(entry=entry,priority=priority,row=row,before=before,after=frame(),writes=addresses,steps=steps)
        records.append(result)
        return result
    def reset():
        r=call(clear)
        require(r['writes']==list(range(14)) and r['after']==[0]*14,'clear')
    counts=Counter()
    for stored in range(5):
        for incoming in range(8):
            for row in ([139,18] if stored else [139]):
                reset()
                if stored:
                    seed=call(capture,stored,18)
                    require(seed['after'][:2]==[stored,18] and seed['writes']==list(range(14)),'initial capture')
                q=call(capture,incoming,row)
                if incoming>=5 or incoming<=stored:
                    action='unchanged'
                    ok=q['writes']==[] and q['after']==q['before']
                elif row==18:
                    action='priority_only'
                    ok=q['writes']==[0] and q['after']==[incoming]+q['before'][1:]
                else:
                    action='replace'
                    ok=q['writes']==list(range(14)) and q['after'][:2]==[incoming,row]
                q['outcome']=action
                require(ok,f'{pn} {stored} {incoming} {row} {q}')
                counts[action]+=1
    reset()
    # Separate controlled lifecycle after the final clear.
    profile=load_profile(image,pn)
    fl=family(pn)
    lifecycle=[]
    def state():
        return dict(frame=frame(),request=cpu.mem[RAM_BASE+fl['ff']],
            count=cpu.mem[RAM_BASE+fl['ff']-1],flags=cpu.mem[RAM_BASE+fl['diag']])
    def invoke(entry,label):
        old=state()
        sp=cpu.sp
        steps=cpu.call(entry,max_steps=20000)
        require(cpu.sp==sp and cpu.clk==clock and (cpu.pk<<16|cpu.pc)==0xffffe,'lifecycle return')
        lifecycle.append(dict(label=label,entry=entry,before=old,after=state(),steps=steps,
            frame_writes=sorted(a-base for a in cpu.writes if base<=a<base+14)))
    for ix in (18,139):
        for _ in range(profile.fault_table[ix*10+1]):
            cpu.iy=profile.fault_start+ix*10
            cpu.yk=0
            invoke(profile.rf_addr,'report_'+str(ix))
    invoke(0x1fc68 if b else 0x1fb28,'ObdResetInit')
    invoke(0x1fd26 if b else 0x1fbe6,'MonitorFlagsClear')
    print(pn,lifecycle[-2],lifecycle[-1],flush=True)
    require(not lifecycle[-2]['after']['flags']&4,'reset update bit')
    require(state()['frame']==[0]*14 and state()['request']==state()['count']==0,'monitor clear')
    return dict(lifecycle=lifecycle,image_sha256=sha256(image),counts=counts,cases=sum(counts.values()),calls=len(records),records=records)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--rom-dir',type=Path,action='append',required=True)
    ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args()
    require(sha256(SUMMARY.read_bytes())==PIN and all(git_blob((ROOT/k).read_bytes())==v for k,v in PINS.items()),'pins')
    images,_=find_images(args.rom_dir,catalogue())
    results={}
    for pn in json.loads(SUMMARY.read_bytes())['profiles']:
        results[pn]=r=matrix(images[pn][0],pn)
        print(pn,r['counts'],r['cases'],r['calls'],flush=True)
    import zipfile
    raw=json.dumps(dict(scope=__doc__,source_head=HEAD,script_sha256=sha256(Path(__file__).read_bytes()),
        profiles=results),sort_keys=True,separators=(',',':')).encode()
    with zipfile.ZipFile(args.out,'x',zipfile.ZIP_DEFLATED) as z:
        z.writestr('matrix.json',raw)
        z.writestr('SHA256SUMS.txt',sha256(raw)+'  matrix.json\n')
