"""Fixed-clock SCI fixture for stock Mode 02. No firmware state drives input timing."""
from run_group03_obd_mode02 import (new_profile_session,defaults,MAX_CLK,EXPECTED,RAM_BASE,
    require,packet,STATUS,DATA,CTRL,sha256,load_profile,argparse,Path,find_images,catalogue,json)
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
SLOT=16000
def schedule():
    data=packet()
    bad=data[:]
    bad[-1]^=1
    result=[(36245000,247)]
    for start,values in [(37000000,data),(38500000,bad),(40000000,data),
                         (41500000,data[:3]),(42100000,data[3:]),(43000000,data)]:
        result.extend((start+i*SLOT,v) for i,v in enumerate(values))
    return result

def run(task):
    pn,image=task
    cpu=new_profile_session(defaults(image),pn)
    require(cpu.boot(MAX_CLK)==EXPECTED[pn][1],'boot')
    b=pn.startswith('052930')
    m=cpu.mem
    base=RAM_BASE+(0xd7 if b else 0xcf)
    service,irq=(0x17794,0x186bc) if b else (0x1d904,0x1e464)
    timer=RAM_BASE+(0x268 if b else 0x24d)
    rb,wb,old,step=cpu.rb,cpu.wb,cpu.pending,cpu.step
    queue=schedule()
    index=0
    busy=0
    full=False
    history=[];sent=[];events=[];reads=[];errors=[];routes=Counter()
    def read(a):
        nonlocal full
        a &= 0xfffff
        if a==RAM_BASE+0x80b:
            t=cpu.clk
            i=(t-4000000)//3211264
            line=600000<=t<4000000 or (0<=i<8 and not (0x33>>i)&1)
            return (rb(a)&223)|(int(line)<<5)
        if a==STATUS:
            return (128 if cpu.clk>=busy else 0)|(64 if full else 0)
        if a==DATA and full:
            full=False
            reads.append([cpu.clk,m[DATA]])
        return rb(a)
    def write(a,v):
        nonlocal busy
        if a&0xfffff==DATA:
            if cpu.clk<busy:errors.append('busy')
            sent.append([cpu.clk,v&255])
            busy=cpu.clk+SLOT
        return wb(a,v)
    def pending(ip):
        nonlocal full,index
        if index<len(queue) and cpu.clk>=queue[index][0]:
            if full:errors.append('overrun')
            m[DATA]=queue[index][1]
            index+=1
            full=True
        p=old(ip)
        if p:return p
        level=m[0xffc04]&7
        if level>ip and ((full and m[CTRL]&32) or (cpu.clk>=busy and m[CTRL]&128)):
            events.append([cpu.clk,m[CTRL],full])
            return m[0xffc05]&254,level
    def trace(pc):
        if pc in (service,irq):
            routes[f'{pc:X}/{cpu.isr_stack[-1][0]:X}']+=1
            if pc==service and (not history or history[-1][1]!=m[timer]):
                history.append([cpu.clk,m[timer]])
        return step(pc)
    cpu.rb,cpu.wb,cpu.step,cpu.pending=read,write,trace,pending
    cpu.run(44500000)
    profile=load_profile(image,pn)
    owner=m[base+1]
    word=list(profile.fault_table[10*owner+6:10*owner+8]) if m[base]>=3 else [0,0]
    reply=[72,107,64,66,2,0]+word
    reply.append(sum(reply)&255)
    cuts=[0,37000000,38500000,40000000,41500000,43000000,44500000]
    groups=[[v for t,v in sent if lo<=t<hi] for lo,hi in zip(cuts,cuts[1:])]
    counts=Counter(v for v,_,_ in cpu.isr_log)
    checks=dict(handshake=groups[0]==[85,8,8,204],first=groups[1]==reply,bad_checksum=not groups[2],
        recovery=groups[3]==reply,split_rejected=not groups[4],final=groups[5]==reply,
        all_rx=len(reads)==len(queue) and all(v==w and 0<=t-u<SLOT for (t,v),(u,w) in zip(reads,queue)),
        no_errors=not errors,sci=routes[f'{irq:X}/FE']==counts[254]==len(events)==62,
        pit=routes[f'{service:X}/38']>0,ready=m[timer]==14)
    print(pn,checks,groups,counts,flush=True)
    return pn,dict(checks=checks,sha256=sha256(image),events=events,reads=reads,sent=sent,errors=errors,
        routes=routes,irq_counts=counts,history=history,owner=owner,groups=groups)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--rom-dir',type=Path,action='append',required=True)
    ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args()
    found,_=find_images(args.rom_dir,catalogue())
    with ProcessPoolExecutor(5) as pool:
        results=dict(pool.map(run,[(pn,found[pn][0]) for pn in sorted(EXPECTED)]))
    args.out.write_text(json.dumps(dict(schedule=schedule(),profiles=results,runner=sha256(Path(__file__).read_bytes())),separators=(',',':')))
    require(all(all(r['checks'].values()) for r in results.values()),'checks')
