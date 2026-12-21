"""Isolated Mode 02 DTC response block after controlled stock ReportFault calls."""
import argparse,json
from pathlib import Path
from run_group03_freeze_frame import (HEAD, ROOT, SUMMARY, PIN, RAM_BASE, MAX_CLK, PINS, family,
    find_images, catalogue, load_profile, new_profile_session, git_blob, require, sha256)
from run_group03_profile_loader import defaults
from run_group03_profile_reset_entry import EXPECTED
from cpu16 import decode

def probe(pn,image):
    b=pn.startswith('052930')
    p=load_profile(image,pn)
    cpu=new_profile_session(defaults(image),pn)
    require(cpu.boot(MAX_CLK)==EXPECTED[pn][1],'boot')
    base=RAM_BASE+(0xd7 if b else 0xcf)
    req=RAM_BASE+family(pn)['ff']
    reports=[]
    for row in ([183,18] if b else [18])+[139 if pn in ('04887050','05293014AC') else 92]:
        n=p.fault_table[10*row+1]
        for _ in range(n):
            cpu.iy=p.fault_start+row*10
            cpu.yk=0
            cpu.call(p.rf_addr,max_steps=10000)
            require((cpu.pk<<16|cpu.pc)==0xffffe,'ReportFault return')
        reports.append(dict(row=row,calls=n,request=cpu.mem[req],owner=cpu.mem[base+1]))
    before=list(cpu.mem[base:base+14])
    start=0x17e68 if b else 0x1df24
    store=0x17f66 if b else 0x1e002
    cpu.jump(start)
    cpu.ek=0
    cpu.reads=set()
    cpu.writes=set()
    pcs=[]
    for _ in range(40):
        pc=cpu.pk<<16|cpu.pc
        pcs.append(pc)
        cpu.step(pc)
        if pc==store:
            break
    require(pcs[-1]==store,'response store not reached')
    op=decode(image,store)
    require(op.mn=='STD','response store')
    addr=RAM_BASE+dict(op.vals)['gggg']
    response=int.from_bytes(cpu.mem[addr:addr+2],'big')
    owner=before[1]
    expected=0x1495 if b else (0 if pn=='05269854' else 0x0443)
    require(response==expected and req not in cpu.reads and before==list(cpu.mem[base:base+14]),'response mismatch')
    require({addr,addr+1}<=cpu.writes,'response bytes')
    if owner:
        a=p.fault_start+10*owner+6
        require({base+1,a,a+1}<=cpu.reads,'owner lookup')
    return dict(sha256=p.digest,reports=reports,frame=before,request=cpu.mem[req],owner=owner,
        response_word=f'{response:04X}',response_address=addr,pcs=pcs,reads=sorted(cpu.reads),writes=sorted(cpu.writes))

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--rom-dir',action='append',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args()
    require(sha256(SUMMARY.read_bytes())==PIN and all(git_blob((ROOT/k).read_bytes())==v for k,v in PINS.items()),'pins')
    images,_=find_images(args.rom_dir,catalogue())
    results={}
    for pn in json.loads(SUMMARY.read_bytes())['profiles']:
        results[pn]=q=probe(pn,images[pn][0])
        print(pn,q['request'],q['owner'],q['response_word'],flush=True)
    args.out.write_text(json.dumps(dict(scope=__doc__,source_head=HEAD,profiles=results,
        script_sha256=sha256(Path(__file__).read_bytes())),indent=2,sort_keys=True)+'\n')
