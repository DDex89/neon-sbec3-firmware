from hashlib import sha256
from pathlib import Path
import re
import sys
root=Path("work/sbec3")
sys.path.insert(0,str(root/"tools"))
from cpu16 import decode
roms=Path("C:/Users/HellF/Documents/Codex/2026-11-27/referenced-chatgpt-conversation-this-is-an/work/original/roms")
manifest=dict(re.findall(r"`([0-9A-Z]+)\.bin`.*?`([0-9a-f]{64})`",(root/"roms/README.md").read_text(encoding="utf-8")))
spec={"05269833AH":(0x88f8,0x30bba,0x30cd6),
      "05269833AI":(0x89ee,0x30c22,0x30d52),
      "05293190AC":(0x8a18,0x30c28,0x30d58)}
def instructions(data,start):
    while True:
        ins=decode(data,start)
        assert ins is not None
        yield ins
        start+=ins.size
        if ins.mn=="RTS":
            return
end_ai=None
ranges={4:set(),2:set()}
for rom,(wrapper,irq4,irq2) in spec.items():
    data=(roms/f"{rom}.bin").read_bytes()
    assert sha256(data).hexdigest()==manifest[rom]
    assert int.from_bytes(data[0x28:0x2a],"big")==wrapper
    assert decode(data,wrapper).mn=="ORP"
    assert decode(data,wrapper+4).target()==irq4
    directory=root/"src"/rom
    lines=(directory/"bank3.asm").read_text(encoding="utf-8").splitlines()
    eq={n:int(a,16) for n,a in re.findall(r"^\s*(\w+)\s+equ\s+\$([0-9A-F]+)",(directory/"00_equates.asm").read_text(encoding="utf-8"),re.M)}
    for label,start in {"Irq4BusHandler":irq4,"Irq2BusHandler":irq2}.items():
        instructions_here=list(instructions(data,start))
        end=instructions_here[-1].addr+instructions_here[-1].size
        if rom=="05269833AI" and label=="Irq2BusHandler":
            end_ai=end
        first=lines.index(label+":")+1
        last=next(i for i in range(first,len(lines)) if lines[i].strip()=="RTS")
        fixed=[]; indexed=[]; calls=[]
        for line in lines[first:last]:
            code=line.split(";",1)[0].strip()
            m=re.match(r"^(ST[A-Z]+|CLR[A-Z]*|BSET[A-Z]*|BCLR[A-Z]*|INC[A-Z]*|DEC[A-Z]*)\s+([^,]+),([XYZ])(?:,|$)",code)
            if m:
                op,operand,reg=m.groups()
                operand=operand.lstrip("<>")
                if reg!="Z":
                    indexed.append((op,operand,reg))
                    continue
                offset=int(operand[1:],16) if operand.startswith("$") else eq[operand]
                width=2 if op in {"STD","STE","STX","STY"} or op.endswith("W") else 1
                assert not any(0xf0<=offset+j<=0xf9 for j in range(width))
                fixed.append((operand,offset,width))
            if re.match(r"^JSR\s",code):
                calls.append(code.split()[1])
        assert indexed==([("STAA","$00","Y")] if label=="Irq4BusHandler" else [("CLRW",f"${offset:04X}","Y") for offset in (0,2,4)])
        assert calls==(["BusTxByte"] if label=="Irq4BusHandler" else ["BusTxStart"])
        if label=="Irq4BusHandler":
            guard=next(i for i,x in enumerate(instructions_here) if x.mn=="CMPB" and ("ii",6) in x.vals)
            assert instructions_here[guard+1].mn=="LBCC"
            for offset in range(256):
                if offset<6:
                    ranges[4].update(base+offset for base in (0xf89a2,0xf89a8))
        else:
            ranges[2].update(base+offset for base in (0xf89a2,0xf89a8) for offset in range(6))
        print(rom,label,f"${start:05X}–${end-1:05X}",len(fixed),len(indexed),calls)
        print("fixed", sorted(set(fixed)))
for level,values in ranges.items():
    assert values==set(range(0xf89a2,0xf89ae))
    print(level,"buffer bytes",len(values),hex(min(values)),hex(max(values)))
ai,aj=((roms/f"{n}.bin").read_bytes() for n in ("05269833AI","05269834AJ"))
assert sha256(aj).hexdigest()==manifest["05269834AJ"]
assert (ai[0x32e]|aj[0x32e])&4==0
for lo,hi in ((0x899a,0x8a14),(0x30c22,end_ai)):
    assert ai[lo:hi]==aj[lo:hi]
    print(f"AJ exact AI ${lo:05X}–${hi-1:05X}")
