#!/usr/bin/env python3
"""Bounded synthetic conditional-outcome checks; reference CLT, not measured clocks."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
CORE=ROOT/"core"
PINS={"cpu16.py":"9da4a5068bda97cd35f7b0f7556c166edeee2085",
      "cpu16sim.py":"f5c4cfb51094d65720a95ce361888025dac3b65c",
      "cpu16frames.py":"eb61ab99665496de6c06d94efd42b32c1cb49e58",
      "cpu16_isa.json":"63f0b9ba88564ec65ea8768e58d8545180a14047"}
def fingerprint(p):
    b=p.read_bytes()
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),
                gitBlob=hashlib.sha1(b"blob %d\0"%len(b)+b).hexdigest())
def need(ok,label):
    if not ok: raise AssertionError(label)
def predicate(i,flags):
    n,z,v,c=(bool(flags & x) for x in (8,4,2,1))
    return (not c and not z,c or z,not c,c,not z,z,not v,v,
            not n,n,n==v,n!=v,not z and n==v,z or n!=v)[i-2]
def main():
    need(__debug__,"assertions disabled")
    pins={k:fingerprint(CORE/k) for k in PINS}
    need({k:v["gitBlob"] for k,v in pins.items()}==PINS,"core pins")
    sys.path.insert(0,str(CORE))
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    for name in ("cpu16","cpu16sim","cpu16frames"):
        need(Path(sys.modules[name].__file__).resolve().parent==CORE,"import")
    isa=json.loads((CORE/"cpu16_isa.json").read_bytes())
    suffixes=("HI","LS","CC","CS","NE","EQ","VC","VS","PL","MI","GE","LT","GT","LE")
    forms=[(f"{base+i:0{width*2}X}",prefix+suffix,i,width)
           for i,suffix in enumerate(suffixes,2)
           for base,prefix,width in ((0xB0,"B",1),(0x3780,"LB",2))]
    forms += [("3790","LBMV",16,2),("3791","LBEV",17,2)]
    rows=[]
    registers=("d","e","ix","iy","iz","sp","xk","yk","zk","sk","ek","am","sl")
    for key,mn,i,width in forms:
        size=2*width
        need((isa[key]["mn"],isa[key]["mode"],isa[key]["size"])==
             (mn,"REL8" if width==1 else "REL16",size),"ISA identity "+key)
        counts={}
        for cls in (CPU,RawFrameCPU):
            cpu=cls(b"")
            original_jump=cpu.jump
            jumps=[]
            def observe(address):
                jumps.append(address & 0xfffff)
                return original_jump(address)
            cpu.jump=observe
            c=dict(taken=0,notTaken=0,distinctPc=0,coincidentPc=0,coincidentTaken=0,coincidentNotTaken=0)
            for entry in (0x24000,0x2fffc):
                for offset in (-8,-2,2):
                    raw=bytes.fromhex(key)+offset.to_bytes(width,"big",signed=True)
                    cpu.mem[entry:entry+size]=raw
                    fall=(entry+size)&0xfffff
                    target=(entry+6+offset)&0xfffff
                    for flags in range(16):
                        for aux in (0,0x1000,0x4000,0x5000):
                            cpu.reset_regs()
                            status=(flags<<8)|aux|(entry>>16)
                            cpu.set_ccr(status)
                            cpu.reads.clear();cpu.writes.clear()
                            before=tuple(getattr(cpu,k) for k in registers)
                            steps_before=cpu.steps
                            expected=predicate(i,flags) if i<16 else bool(aux & (0x4000 if i==16 else 0x1000))
                            jumps.clear()
                            cpu.step(entry)
                            ctx=(key,cls.__name__,entry,offset,flags,aux)
                            need(cpu.steps==steps_before+1 and cpu.ins.key==key,ctx)
                            need(jumps==([fall,target] if expected else [fall]),(ctx,"jump trace",jumps))
                            taken=len(jumps)==2
                            actual=(cpu.pk<<16)|cpu.pc
                            need(actual==(target if taken else fall),(ctx,"PC"))
                            need(cpu.ccr()==((status&0xfff0)|(actual>>16)),(ctx,"CCR"))
                            need(tuple(getattr(cpu,k) for k in registers)==before,(ctx,"registers"))
                            need(not cpu.reads and not cpu.writes and bytes(cpu.mem[entry:entry+size])==raw,(ctx,"memory"))
                            if fall!=target:
                                need((actual==target)==taken,(ctx,"independent PC outcome"))
                                c["distinctPc"]+=1
                            else:
                                c["coincidentPc"]+=1
                                c["coincidentTaken" if taken else "coincidentNotTaken"]+=1
                            c["taken" if taken else "notTaken"]+=1
            cpu.jump=original_jump
            need(c["taken"]+c["notTaken"]==384 and min(c["taken"],c["notTaken"])>0,key)
            need(c["coincidentPc"]==(128 if width==2 else 0),key)
            need(c["distinctPc"]+c["coincidentPc"]==384,key)
            counts[cls.__name__]=c
        need(counts["CPU"]==counts["RawFrameCPU"],key+" variant mismatch")
        total={k:sum(v[k] for v in counts.values()) for k in counts["CPU"]}
        not_clt=2 if width==1 else 4
        rows.append(dict(formId=key,mnemonic=mn,mode=isa[key]["mode"],variants=counts,**total,
                         completed=total["taken"]+total["notTaken"],
                         referenceDerivedClt=6*total["taken"]+not_clt*total["notTaken"]))
    totals={k:sum(r[k] for r in rows) for k in ("taken","notTaken","distinctPc","coincidentPc",
                 "coincidentTaken","coincidentNotTaken","completed","referenceDerivedClt")}
    need(len(rows)==30 and totals["completed"]==23040 and totals["coincidentPc"]==4096,"domain")
    report=dict(id="CPU16-CONDITIONAL30-NATIVE-20261214",status="PASS",
                firmwareRevision="afa7bdb4043e2b3341a329a5c1bcca48dba3304e",
                referenceBlob="5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14",
                documentarySelectionBlob="d7829c8ae72eb6b77f220595d53c54b86a6dab52",
                python=sys.version,inputs=pins,runner=fingerprint(Path(__file__)),
                forms=30,rows=rows,totals=totals,observedClt=None,physicalClt=None,
                fixedFormCredit=0,newUniqueSemanticCoverage=0,
                scope="Synthetic model branch-outcome observations: jump trace plus distinct-PC check; coincident PC only distinguished by internal model trace. Both variants share interpreter. Reference-derived CLT only.")
    out=ROOT/"report/conditional30.json"
    need(not out.exists(),"refuse overwrite")
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print("CONDITIONAL30 PASS",json.dumps(totals,sort_keys=True))
if __name__=="__main__": main()
