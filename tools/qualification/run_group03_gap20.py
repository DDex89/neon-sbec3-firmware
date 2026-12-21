"""Stage 20 controlled SCI calls, post-boot handshake from stage 17."""
import argparse,json,zipfile
from pathlib import Path
from run_group03_freeze_frame import (ROOT,SUMMARY,PIN,RAM_BASE,MAX_CLK,PINS,family,
    find_images,catalogue,load_profile,new_profile_session,git_blob,require,sha256)
from run_group03_profile_loader import defaults
from run_group03_profile_reset_entry import EXPECTED

HEAD='c033038673bc1417417b231bb17f97caf2ea27a3'
STATUS=0xffc0d
DATA=0xffc0f
CTRL=0xffc0b

def packet(pid=2,frame=0,source=0xf1,header=0x68):
    data=[header,0x6a,source,2,pid,frame]
    return data+[sum(data)&255]

def run(pn,image):
    b=pn.startswith('052930')
    profile=load_profile(image,pn)
    cpu=new_profile_session(defaults(image),pn)
    require(cpu.boot(MAX_CLK)==EXPECTED[pn][1],'boot')
    service,irq,timer,vbat,crank,base,tx=(0x17794,0x186bc,0x268,0x32e,0x368,0xd7,0x277) if b else (0x1d904,0x1e464,0x24d,0x317,0x34e,0xcf,0x25d)
    mem=cpu.mem
    def byte(off):
        return mem[RAM_BASE+off]
    def frame():
        return list(mem[RAM_BASE+base:RAM_BASE+base+14])
    setup=dict(timer=byte(timer),battery=byte(vbat),crank=byte(crank),bus=byte(timer+1),option=mem[0x325])
    mem[STATUS]=0x80
    def call(pc):
        sp=cpu.sp
        cpu.call(pc,max_steps=4000)
        require(cpu.sp==sp and cpu.pk<<16|cpu.pc==0xffffe,'return')
    # Drive the input samples read by the stock slow address receiver.
    history=[]
    for tick in range(2000):
        state=byte(timer)
        if state==13:
            break
        bit=byte(tx+4)
        line=(state==1 and byte(tx+1)==0) or state==2 or (state==3 and bit<8 and not (0x33>>bit)&1)
        mem[RAM_BASE+0x80b]=(byte(0x80b)&0xdf)|(int(line)<<5)
        mem[STATUS]=0xc0 if state==7 else 0x80
        if state==7:
            mem[DATA]=0xf7
        call(service)
        history.append([state,bit,int(line),byte(timer),byte(tx),mem[DATA],cpu.steps])
    require(byte(timer)==13,f'handshake {pn} {setup} {history[-3:]}')
    data=packet()
    def trial(split=0,gap=0,pos=-1,error=0):
        sent=[]
        old=cpu.wb
        def write(a,v):
            if (a&0xfffff)==DATA:sent.append(v&255)
            return old(a,v)
        cpu.wb=write
        require(byte(timer)==13,'initial')
        call(service)
        require(byte(timer)==14 and mem[CTRL]&32,'rx')
        states=[];counts=[]
        for i,v in enumerate(data):
            if i==split:
                for _ in range(gap):
                    call(service)
                    states.append(byte(timer))
            mem[STATUS]=64|(error if i==pos else 0)
            mem[DATA]=v
            call(irq)
            counts.append(byte(tx-10))
        mem[STATUS]=128
        for _ in range(32):
            if byte(timer)==13:break
            call(service)
            if sent or byte(timer)==13:break
        if sent:
            for _ in range(14):
                call(irq)
                if not byte(timer+1)&128:break
            call(service)
        del cpu.wb
        require(byte(timer)==13,str((split,gap,pos,error,states,counts,byte(timer))))
        return dict(split=split,gap=gap,pos=pos,error=error,states=states,counts=counts,reply=sent)
    ref=trial()
    require(ref['reply']==[72,107,64,66,2,0,0,0,55],'empty')
    rows=[]
    for split in range(1,7):
        for gap in range(17):
            rows.append(trial(split,gap))
            rows[-1]["recovery"]=trial()["reply"]==ref["reply"]
    for mask in [2,4,8,14]:
        for pos in range(7):
            rows.append(trial(pos=pos,error=mask))
            row=rows[-1]
            row['recovery']=trial()['reply']==ref['reply']
    print(pn,Counter((r['gap'],bool(r['reply'])) for r in rows if r['split']),sum(bool(r['reply']) for r in rows if r['error']),sum(r['recovery'] for r in rows),flush=True)
    return dict(rows=rows,sha256=profile.digest)

if __name__=='__main__':
    from collections import Counter
    ap=argparse.ArgumentParser()
    ap.add_argument('--rom-dir',action='append',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args()
    images,_=find_images(args.rom_dir,catalogue())
    results={pn:run(pn,images[pn][0]) for pn in sorted(EXPECTED)}
    args.out.write_text(json.dumps(results,separators=(',',':')))
