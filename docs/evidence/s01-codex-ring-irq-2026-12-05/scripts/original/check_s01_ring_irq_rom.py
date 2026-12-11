from hashlib import sha256
from pathlib import Path
import re
import sys

repo = Path("work/sbec3")
sys.path.insert(0, str(repo / "tools"))
from asm16 import assemble

rom_dir = Path("C:/Users/HellF/Documents/Codex/2026-11-27/referenced-chatgpt-conversation-this-is-an/work/original/roms")
manifest = dict(re.findall(r"`([0-9A-Z]+)\.bin`.*?`([0-9a-f]{64})`", (repo / "roms/README.md").read_text(encoding="utf-8")))
ids = ("05007038", "05293148AA", "05269833AH", "05269833AI", "05269834AJ", "05293190AC", "05032017AA")
data = {}
for rom in ids:
    data[rom] = (rom_dir / f"{rom}.bin").read_bytes()
    digest = sha256(data[rom]).hexdigest()
    assert digest == manifest[rom], (rom, digest)
    src = repo / "src" / rom
    if src.is_dir():
        files = sorted(src.glob("*.asm"))
        rebuilt = assemble([str(file) for file in files], len(data[rom]))
        assert rebuilt == data[rom], (rom, sha256(rebuilt).hexdigest())
        print(f"{rom}: manifest SHA256 and in-memory source identity verified", flush=True)
    else:
        print(f"{rom}: manifest SHA256 verified", flush=True)

for left, right, ranges in (
    ("05007038", "05293148AA", ((0xA764, 0xA7DE), (0x13580, 0x135E2), (0xE578, 0xE892), (0x1FB1C, 0x1FB68))),
    ("05269833AI", "05269834AJ", ((0xCB76, 0xCBF2), (0x2CC42, 0x2CCA8))),
):
    for start, end in ranges:
        assert data[left][start:end] == data[right][start:end], (left, right, hex(start), hex(end - 1))
        print(f"{left}/{right}: identical ROM bytes ${start:05X}–${end - 1:05X}")
