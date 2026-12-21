"""Controlled initialization, SCI receive, Mode 02 dispatch and transmit tests."""
import argparse,json,zipfile
from pathlib import Path
from run_group03_freeze_frame import (ROOT,SUMMARY,PIN,RAM_BASE,MAX_CLK,PINS,family,
    find_images,catalogue,load_profile,new_profile_session,git_blob,require,sha256)
from run_group03_profile_loader import defaults
from run_group03_profile_reset_entry import EXPECTED

HEAD='f9b1eb7605f64e519f9ff7b340bb0e0d9f190b28'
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
    def exchange(data):
        before=frame()
        require(byte(timer)==13,'not ready for receive')
        pcs=[];states=[];sent=[];current=None
        step,wb=cpu.step,cpu.wb
        def trace(pc):
            nonlocal current
            current=pc
            pcs.append(pc)
            return step(pc)
        def write(a,v):
            if a&0xfffff==DATA:sent.append([current,v&255])
            return wb(a,v)
        cpu.step,cpu.wb=trace,write
        def invoke(pc):
            start=len(pcs)
            call(pc)
            states.append([pc,start,len(pcs),byte(timer),byte(timer+1),mem[CTRL]])
        try:
            invoke(service)
            require(byte(timer)==14 and mem[CTRL]&32,f'entry {pn} {setup} {states} {list(map(hex,pcs))}')
            for value in data:
                mem[STATUS]=0x40
                mem[DATA]=value
                invoke(irq)
            mem[STATUS]=0x80
            rx=list(mem[RAM_BASE+tx-9:RAM_BASE+tx-9+len(data)])
            for _ in range(30):
                invoke(service)
                if sent or byte(timer)==13:break
            if sent:
                for _ in range(15):
                    invoke(irq)
                    if not byte(timer+1)&128:break
                invoke(service)
            out=[v for _,v in sent]
            require(byte(timer)==13 and frame()==before,f'completion {pn} {states[-3:]}')
            return dict(request=data,rx=rx,frame=before,request_row=byte(family(pn)['ff']),out=out,
                buffer=list(mem[RAM_BASE+tx:RAM_BASE+tx+len(out)]),sent=sent,states=states,pcs=pcs)
        finally:
            del cpu.step,cpu.wb
    cases={'empty':exchange(packet())}
    for row in ([183,18] if b else [18])+[139 if pn in ('04887050','05293014AC') else 92]:
        for _ in range(profile.fault_table[10*row+1]):
            cpu.iy=profile.fault_start+row*10
            cpu.yk=0
            call(profile.rf_addr)
    for pid in range(256):
        cases[f'pid_{pid:02X}']=exchange(packet(pid))
    bad=packet()
    bad[-1]^=1
    for key,data in dict(checksum=bad,frame1=packet(frame=1),source=packet(source=0xef),header=packet(header=0x69),
        short=packet()[:5]+[sum(packet()[:5])&255],pid_high=packet(0x80),recovery=packet()).items():
        cases[key]=exchange(data)
    return dict(setup=setup,handshake=history,sha256=profile.digest,cases=cases)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--rom-dir',action='append',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args()
    require(sha256(SUMMARY.read_bytes())==PIN and all(git_blob((ROOT/k).read_bytes())==v for k,v in PINS.items()),'pins')
    images,_=find_images(args.rom_dir,catalogue())
    results={}
    for pn in json.loads(SUMMARY.read_bytes())['profiles']:
        results[pn]=q=run(pn,images[pn][0])
        print(pn,len(q['handshake']),[x for x in q['handshake'] if x[0]!=x[3]],bytes(q['cases']['pid_02']['out']).hex())
    raw=json.dumps(dict(scope=__doc__,head=HEAD,profiles=results,script_sha256=sha256(Path(__file__).read_bytes())),separators=(',',':'),sort_keys=True).encode()
    with zipfile.ZipFile(args.out,'x',zipfile.ZIP_DEFLATED) as z:
        z.writestr('trace.json',raw)
        z.writestr('SHA256SUMS.txt',sha256(raw)+'  trace.json\n')
