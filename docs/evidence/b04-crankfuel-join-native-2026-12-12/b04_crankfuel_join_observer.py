"""Read-only checkpoints over original CrankFuel reached from the existing late join.

This observer never chooses a controller path or changes RAM, registers, ROM, or
I/O. Early return selection is observed; its complete semantics remain open.
"""
from collections import Counter
from hashlib import sha256
from cpu16 import decode
from b04_crankfuel_preflight import ROMS
from b04_crankfuel_producer_oracle import prelude, producer, composed_tail, l2
from b04_crankfuel_lookup2d_native import TABLES as T2, LOOKUP_HASH
from b04_lookup3d_native import TABLES as T3
from b04_crankfuel_tail_native import SITES

B, END = 0xf8000, 0xf9000
L2, L2END = 0xc08e, 0xc1a8
L3, L3END = 0xc214, 0xc36a
L3HASH = "dea1b11775e7e75eda62cd99620cdb5504820858c55a79da413d869a2b3a52fc"
PRODUCER = {"AI":0x12262,"AJ":0x12262,"F":0x12506,"G":0x1232c}
OUTPUTS = (0x766, 0x76b, 0x780, 0x782)
UNMODELED = {0x76e,0x76f,0x7ca,0x7cb}
OUTPUT_BYTES = {i for p in OUTPUTS for i in (p,p+1)}
WRITES = set(range(0xf0,0xfc)) | {0xfc,0xfe,0x765,0x768,0xc5d} | OUTPUT_BYTES | UNMODELED


def need(ok, detail):
    if not ok:
        raise AssertionError(detail)


def word(buf, off, value):
    buf[off:off+2] = value.to_bytes(2,"big")


def readword(buf, off):
    return int.from_bytes(buf[off:off+2],"big")


def address2(n, name):
    return next(a for label,a,_ in T2[n] if label == name)


def admit(n, r):
    ident,h,site,entry,end,_ = ROMS[n]
    tail,tail_end,_ = SITES[n]
    need(len(r)==262144 and sha256(r).hexdigest()==h,("ROM",n,ident))
    need(sha256(r[L2:L2END]).hexdigest()==LOOKUP_HASH,("2D pin",n))
    need(sha256(r[L3:L3END]).hexdigest()==L3HASH,("3D pin",n))
    for name,a,raw in T2[n]:
        need(r[a:a+len(raw)]==raw,("2D table",n,name))
    for a,(axis,row) in T3[n]:
        raw=bytes([len(axis),len(axis),0])+bytes(axis)+bytes(row)*len(axis)
        need(r[a:a+len(raw)]==raw,("3D table",n,hex(a)))
    call=decode(r,site)
    need(call.mn=="JSR" and call.size==4 and call.target()==entry,("original call",n))
    need(tail_end==end and decode(r,end-2).mn=="RTS",("return",n))
    first=decode(r,entry)
    limit=decode(r,entry+first.size)
    need(limit.mn=="CMPB" and limit.mode=="EXT",("limit instruction",n,limit))
    need(r[dict(limit.vals)["hhll"]]==(128 if n=="G" else 160),("limit byte",n))
    pc=PRODUCER[n];constants=[]
    while pc<tail:
        x=decode(r,pc)
        need(x is not None and x.size>0 and pc+x.size<=tail,("producer decode",n,hex(pc)))
        if x.mode=="EXT" and x.mn in ("CMPA","CMPB"):
            constants.append((x.mn,r[dict(x.vals)["hhll"]]))
        pc+=x.size
    need(constants==[("CMPB",99),("CMPA",88)],("producer constants",n,constants))
    need(decode(r,tail).mn=="STD",("tail checkpoint",n))


def observe(n, r, c, key):
    _,_,site,entry,end,_=ROMS[n]
    tail,_,final_table=SITES[n]
    need((c.pk<<16)|c.pc==site,("caller boundary",n,key))
    old=bytes(c.mem[B:END]);expected=bytearray(old)
    old_io=c.mem[0xf9012];sp=c.sp;start=c.steps
    g=n=="G"
    coolant=old[0xa6e if g else 0xa6a]
    events,ethanol=old[0xc44],old[0x198]
    adjusted,factor=prelude(n,coolant,events,ethanol)
    expected[0x768]=adjusted;expected[0x765]=factor;expected[0xc5d]=factor
    wanted=[]
    def l2call(name,x):
        wanted.append((L2,address2(n,name),x,None))
    if coolant<=(128 if g else 160) and events:
        l2call("CrankCoolantAdder",events)
    l2call("CrankEthanolScale",ethanol)
    wanted.append((L3,T3[n][1][0],l2(n,"CrankEthanolScale",ethanol),coolant))
    seen=[];trace=[];p=None
    # Clear instrumentation only. Original machine state is left untouched.
    c.reads.clear();c.writes.clear()
    while (pc:=(c.pk<<16)|c.pc)!=site+4:
        need(c.steps-start<2400,("step limit",n,key,hex(pc)))
        need(pc==site or entry<=pc<end or L2<=pc<L2END or L3<=pc<L3END,
             ("PC guard",n,key,hex(pc)))
        trace.append(pc)
        if pc in (L2,L3):
            seen.append((pc,c.reg20("X"),c.a,c.b if pc==L3 else None))
        if pc==tail:
            need(p is None and trace.count(PRODUCER[n])==1,("producer entry",n,key))
            monitor=bool(old[0x642]&128);data=bool(old[0x64f]&32)
            segment=bool(old[0xea]&64) if n=="F" else False
            opened=bool(old[0xc30]&128)
            row=old[0xa95 if g else 0xa91];rpm=old[0xc4c]
            decay=old[0x769];baro=old[0xc]
            vacuum=old[0xa89 if g else 0xa85];batt=old[0xa5f if g else 0xa5a]
            p=producer(n,coolant,adjusted,old[0x5fe],monitor,data,segment,
                       opened,row,rpm,decay,baro,vacuum,batt)
            sc=p["scratch_c"]
            wanted.append((L3,T3[n][0][0],row,p["column"]))
            l2call("CrankRpmDecayClosed" if opened else "CrankRpmDecay",rpm)
            l2call("CrankRpmDecayWeight",sc)
            l2call("CrankV0769Decay",decay)
            l2call("CrankV0769DecayWeight",sc)
            l2call("CrankBaroDecay",baro)
            l2call("CrankBaroDecayWeight",sc)
            l2call("CrankVacuumFactor",vacuum)
            if p["extra_lookup"]:
                l2call("CrankCoolantAdder2",sc)
            need(seen==wanted,("producer lookup sequence",n,key,seen,wanted))
            for off,k in ((0xf0,"scratch0"),(0xf2,"scratch2"),(0xf4,"scratch4"),
                          (0xf6,"scratch6"),(0xf8,"scratch8")):
                need(c.ram_word(off)==p[k],("producer word",n,key,k,c.ram_word(off),p[k]))
                word(expected,off,p[k])
            for off,k in ((0xfc,"scratch_c"),(0xfe,"scratch_e"),(0xc5d,"lookup_result")):
                need(c.ram_byte(off)==p[k],("producer byte",n,key,k,c.ram_byte(off),p[k]))
                expected[off]=p[k]
            need(c.d==p["scratch_a"],("producer D",n,key,c.d,p["scratch_a"]))
            word(expected,0xfa,p["scratch_a"])
            s8,pulse,bank,cool,y=composed_tail(n,p)
            for off,val in ((0xf8,s8),(0x766,pulse),(0x76b,cool),(0x780,bank),(0x782,bank)):
                word(expected,off,val)
            expected[0xc5d]=y
            wanted.append((L2,final_table,sc,None))
        c.step(pc)
    need(trace.count(site)==1 and trace.count(entry)==1 and trace.count(end-2)==1,
         ("original call/return count",n,key))
    need(seen==wanted,("lookup sequence",n,key,seen,wanted))
    need(c.sp==sp and c.reg20("Z")==B and c.ccr()&0xe0==0xe0,("return state",n,key))
    need(c.mem[:len(r)]==r and c.mem[0xf9012]==old_io,("unchanged ROM/IO",n,key))
    need(all(a<len(r) or B<=a<END for a in c.reads),("read guard",n,key))
    need(all(END-64<=a<END or B<=a<END-64 and a-B in WRITES for a in c.writes),
         ("write guard",n,key,sorted(hex(a) for a in c.writes)))
    touched={a-B for a in c.writes if B<=a<END-64}
    if p is None:
        need(PRODUCER[n] not in trace,("partial producer",n,key))
        if touched & OUTPUT_BYTES:
            need(OUTPUT_BYTES<=touched,("early partial output write",n,key))
            for off in OUTPUTS:
                word(expected,off,0)
            kind="EARLY_ZERO"
        else:
            kind="EARLY_RETAIN"
    else:
        need(OUTPUT_BYTES<=touched,("computed output writes",n,key))
        kind="CALC"
    # Known event/metadata side effects are explicitly excluded, not claimed modeled.
    for off in UNMODELED:
        expected[off]=c.mem[B+off]
    got=c.mem[B:END-64]
    need(got==expected[:-64],("RAM mismatch",n,key,
        [(hex(i),a,b) for i,(a,b) in enumerate(zip(got,expected)) if a!=b][:12]))
    steps=c.steps-start
    n2=sum(x[0]==L2 for x in seen);n3=len(seen)-n2
    print("CF_JOIN",n,key,kind,steps,n2,n3,sha256(old).hexdigest(),
          sha256(c.mem[B:END]).hexdigest(),flush=True)
    return Counter(crankfuel_cases=1,crankfuel_steps=steps,crankfuel_2d=n2,
                   crankfuel_3d=n3,crankfuel_calc=int(kind=="CALC"),
                   crankfuel_early_zero=int(kind=="EARLY_ZERO"),
                   crankfuel_early_retain=int(kind=="EARLY_RETAIN"))
