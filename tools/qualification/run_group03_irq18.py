"""Group 03 scheduler with a test-only SCI source. No direct firmware calls."""
from run_group03_obd_mode02 import (new_profile_session,defaults,MAX_CLK,EXPECTED,RAM_BASE,
    require,packet,STATUS,DATA,CTRL,sha256,load_profile,argparse,Path,find_images,catalogue,json)
from collections import Counter
def test(pn,image,adapt):
    cpu=new_profile_session(defaults(image),pn)
    require(cpu.boot(MAX_CLK)==EXPECTED[pn][1],'boot')
    b=pn.startswith('052930')
    timer=RAM_BASE+(0x268 if b else 0x24d)
    tx=RAM_BASE+(0x277 if b else 0x25d)
    service,irq=(0x17794,0x186bc) if b else (0x1d904,0x1e464)
    m=cpu.mem
    orig=cpu.step
    old=cpu.pending
    history=[];sent=[];rx=packet();calls=[];states=Counter()
    frame=RAM_BASE+(0xd7 if b else 0xcf)
    events=[]
    captures=[]
    def step(pc):
        if pc==(0x1f904 if b else 0x1f85a):captures.append([cpu.clk,cpu.a,cpu.b])
        if pc==service:
            s=m[timer];states[s]+=1
            if not history or s!=history[-1][0]:history.append([s,cpu.clk])
            if adapt:
                bit=m[tx+4]
                line=(s==1 and m[tx+1]==0) or s==2 or (s==3 and bit<8 and not (0x33>>bit)&1)
                m[RAM_BASE+0x80b]=(m[RAM_BASE+0x80b]&223)|(int(line)<<5)
                if s==7:m[STATUS]=192;m[DATA]=247
                elif s<13:m[STATUS]=128
        if pc in (service,irq):calls.append([pc,cpu.isr_stack[-1][0]])
        return orig(pc)
    def pending(ip):
        event=old(ip)
        if event:return event
        level=m[0xffc04]&7
        if level>ip and m[timer]>=14 and (not events or cpu.clk-events[-1][0]>=16000):
            if m[CTRL]&32 and rx and m[timer]==14:
                m[DATA]=rx.pop(0);m[STATUS]=64
            elif m[CTRL]&128:m[STATUS]=128
            else:return None
            events.append([cpu.clk,m[CTRL],m[STATUS],m[DATA],m[frame],m[frame+1]])
            return m[0xffc05]&254,level
    wb=cpu.wb
    def write(a,v):
        if a&0xfffff==DATA:sent.append(v&255)
        return wb(a,v)
    cpu.step,cpu.wb=step,write
    if adapt:cpu.pending=pending
    start=cpu.clk
    for i in range(220 if adapt else 2):
        cpu.run(cpu.clk+200000)

        if len(sent)>=13 and m[timer]==14:break
    counts=Counter(x[0] for x in cpu.isr_log)
    pit=m[0xffa23]
    sci=m[0xffc05]&254
    profile=load_profile(image,pn)
    owner=m[frame+1]
    word=list(profile.fault_table[10*owner+6:10*owner+8]) if m[frame]>=3 else [0,0]
    reply=[72,107,64,66,2,0]+word
    reply.append(sum(reply)&255)
    checks=dict(vector=pit==56 and sci==254 and m[0xffc04]&7==3,
        inputs=([e[3] for e in events if e[2]==64]==packet() and all(e[4:]==[m[frame],owner] for e in events)) if adapt else not events,
        pit_route=any(x==service for x,v in calls) and all(v==pit for x,v in calls if x==service),
        sci_route=all(v==sci for x,v in calls if x==irq) and sum(x==irq for x,v in calls)==counts[sci]==(16 if adapt else 0),
        transmit=sent==([85,8,8,204]+reply if adapt else []),
        receive=(not rx and m[timer]==14) if adapt else rx==packet())
    result=dict(events=events,captures=captures,owner=owner,priority=m[frame],word=word,sha256=sha256(image),adapt=adapt,start=start,end=cpu.clk,history=history,states=dict(states),
        irq_counts=dict(counts),pit=pit,sci=sci,level=m[0xffc04]&7,sent=sent,checks=checks)
    print(pn,adapt,states,sent,checks,flush=True)
    return result

def worker(task):
    pn,image=task
    return pn,[test(pn,image,a) for a in (False,True)]

if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    ap=argparse.ArgumentParser()
    ap.add_argument('--rom-dir',type=Path,action='append',required=True)
    ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args()
    found,_=find_images(args.rom_dir,catalogue())
    with ProcessPoolExecutor(5) as pool:
        results=dict(pool.map(worker,[(pn,found[pn][0]) for pn in sorted(EXPECTED)]))
    args.out.write_text(json.dumps(results,indent=2,sort_keys=True))
    require(all(all(r['checks'].values()) for pair in results.values() for r in pair),'checks')
