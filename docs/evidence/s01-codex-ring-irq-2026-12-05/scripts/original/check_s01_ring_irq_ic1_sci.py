from hashlib import sha256
from pathlib import Path
import re
import sys

repo = Path("work/sbec3")
sys.path.insert(0, str(repo / "tools"))
from analyse import Analysis
from cpu16 import decode

rom_dir = Path("C:/Users/HellF/Documents/Codex/2026-11-27/referenced-chatgpt-conversation-this-is-an/work/original/roms")
manifest = dict(re.findall(r"`([0-9A-Z]+)\.bin`.*?`([0-9a-f]{64})`", (repo / "roms/README.md").read_text(encoding="utf-8")))
spans = ((0xEDE0,0xEDEA), (0x1CE20,0x1CE94), (0xA554,0xA596), (0xF220,0xFC76))
first = None
for rom in ("05007038", "05293148AA"):
    data = (rom_dir / f"{rom}.bin").read_bytes()
    assert sha256(data).hexdigest() == manifest[rom]
    if first is None:
        first = data
    else:
        for a, b in spans:
            assert first[a:b] == data[a:b], (hex(a), hex(b))
    assert [int.from_bytes(data[y+5:y+7], "big") for y in (0xF220, 0xF227, 0xF22E)] == [0x791A, 0x7918, 0x7916]
    assert [decode(data, a).target() for a in range(0xF236,0xF246,4)] == [0xF440,0xF658,0xF8B0,0xFA4E]
    graph = Analysis(data).run().insn
    for tail in (0xF43C,0xF644,0xF64A,0xF89E,0x1CE88,0x1CE90):
        sites = sorted(addr for addr, insn in graph.items() if insn.target() == tail)
        lo, hi = (0x1CE20, 0x1CE94) if tail >= 0x10000 else (0xF246, 0xFC76)
        assert sites and all(lo <= addr < hi for addr in sites), (rom, tail, sites)
        print(rom, f"tail ${tail:05X}", " ".join(f"${addr:05X}" for addr in sites))
    sci = sorted((i for a,i in graph.items() if 0x1CE20 <= a < 0x1CE94), key=lambda i: i.addr)
    assert all(i.mn not in {"JSR","BSR","LBSR","JMP","ANDP","ORP"} for i in sci)
    stores = [i for i in sci if i.mn.startswith(("ST","CLR","INC","BCLR"))]
    print(rom, "SCI writes:", *stores, sep="\n")
for start,end in spans:
    print(f"Exact match ${start:05X}–${end-1:05X}")
assert {0xF8000 + (0x31A + b if b < 7 else 0x320) for b in range(256)} == set(range(0xF831A,0xF8321))
print("256 SCI offset values checked arithmetically")
