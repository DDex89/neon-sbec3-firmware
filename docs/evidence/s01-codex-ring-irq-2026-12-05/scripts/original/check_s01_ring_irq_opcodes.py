from pathlib import Path
import sys
sys.path.insert(0, "work/sbec3/tools")
from cpu16 import decode
p = Path("C:/Users/HellF/Documents/Codex/2026-11-27/referenced-chatgpt-conversation-this-is-an/work/original/roms/05293148AA.bin")
data = p.read_bytes()
for start, end in ((0x13580,0x135C0),(0xE578,0xE5B2)):
    addr = start
    while addr < end:
        insn = decode(data, addr)
        print(insn)
        addr += insn.size
