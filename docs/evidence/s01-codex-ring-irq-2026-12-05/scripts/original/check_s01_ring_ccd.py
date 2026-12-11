from collections import Counter
from hashlib import sha256
from pathlib import Path
import re
import sys

root = Path("work/sbec3")
sys.path.insert(0, str(root/"tools"))
from cpu16 import decode
roms = Path("C:/Users/HellF/Documents/Codex/2026-11-27/referenced-chatgpt-conversation-this-is-an/work/original/roms")
manifest = dict(re.findall(r"`([0-9A-Z]+)\.bin`.*?`([0-9a-f]{64})`", (root/"roms/README.md").read_text(encoding="utf-8")))
for stock in ("05269833AH", "05269833AI", "05293190AC"):
    data = (roms/f"{stock}.bin").read_bytes()
    assert sha256(data).hexdigest() == manifest[stock]
    assert data[0x32e] == 0x40
    directory = root/"src"/stock
    lines = (directory/"bank3.asm").read_text(encoding="utf-8").splitlines()
    names = [l.strip().split()[-1] for l in lines[lines.index("CcdTxJumpTable:"):][:36] if l.strip().startswith("JMP")]
    slots = [int.from_bytes(data[a:a+2],"big") for a in range(0x30000,0x30100,2)]
    table = [decode(data,a) for a in range(0x30100,0x30148,4)]
    targets = [i.target() & 0xffff for i in table]
    assert len(set(targets)) == len(names) == 18
    assert all(i.mn=="JMP" and i.target()>>16 == 3 and i.size==4 for i in table)
    counts = Counter(names[targets.index(slot)] for slot in slots)
    assert sum(counts.values()) == 128
    for d in range(65536):
        after_asld = (d << 1) & 0xffff
        offset = ((after_asld & 255) + 2) & 255
        state = (((after_asld & 0xff00) | offset) >> 1) & 255
        assert offset == 2*((d+1)&0x7f) and state == (((d+1)&0x7f) | (d&0x80))
    print(stock, len(counts), counts)
    eq = {name: int(value,16) for name,value in re.findall(r"^\s*(\w+)\s+equ\s+\$([\da-fA-F]+)",(directory/"00_equates.asm").read_text(encoding="utf-8"),re.M)}
    fixed, indexed = [], []
    begin=lines.index("CcdTransmit:")
    end=lines.index("Irq4BusHandler:")
    current=""
    for line in lines[begin:end]:
        code=line.split(";",1)[0].strip()
        if re.match(r"^[A-Za-z_]\w*:$", code) and not re.match(r"^L[\da-fA-F]+:$",code):
            current=code[:-1]
        if current in {"BusRxAck", "BusTxSecurity", "BusTxTimer", "BusTxSparkEvent", "BusTxEvent"}:
            continue
        match=re.match(r"^(ST[A-Z]+|CLR[A-Z]*|BSET[A-Z]*|BCLR[A-Z]*|INC[A-Z]*|DEC[A-Z]*|LS[LR][A-Z]*|AS[LR][A-Z]*|RO[LR][A-Z]*)\s+(.+)$",code)
        if not match or "," not in match[2]:
            continue
        op,operands=match.groups()
        operand,reg,*_=operands.split(",")
        if reg=="Z" and operand!="E":
            operand=operand.lstrip("<>")
            addr=int(operand[1:],16) if operand.startswith("$") else eq[operand]
            width=2 if op in {"STD","STE","STX","STY","STZ","STK"} or op.endswith("W") else 1
            assert not set(range(addr,addr+width)) & set(range(0xf0,0xfa))
            fixed.append((current,addr,width))
        else:
            indexed.append((current,code))
    print("fixed",len(fixed),"indexed",len(indexed),indexed)
print("196608 D-state arithmetic checks passed")
