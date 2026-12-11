from collections import defaultdict
from pathlib import Path
import sys

repo = Path("work/sbec3")
sys.path.insert(0, str(repo / "tools"))
from analyse import Analysis

rom_dir = Path("C:/Users/HellF/Documents/Codex/2026-11-27/referenced-chatgpt-conversation-this-is-an/work/original/roms")
spans = {"SRI return": (0x13580, 0x135E2, {0x135E0}),
         "RING tail": (0xA764, 0xA7DE, {0xA7AE, 0xA7BC, 0xA7BE, 0xA7CC, 0xA7DC}),
         "IC3 tail": (0xE578, 0xE7E6, {0xE7CC, 0xE7D8})}
for rom in ("05007038", "05293148AA"):
    image = (rom_dir / f"{rom}.bin").read_bytes()
    analysis = Analysis(image).run()
    hits = defaultdict(list)
    for addr, inst in analysis.insn.items():
        target = inst.target()
        if target is not None:
            hits[target].append(addr)
    for label, (start, end, tails) in spans.items():
        assert start in analysis.insn
        for target in sorted(tails):
            sites = hits[target]
            assert sites and all(start <= addr < end for addr in sites), (rom, label, target, sites)
            print(f"{rom} {label} ${target:05X}: " + ", ".join(f"${addr:05X}" for addr in sorted(sites)))
    print(f"{rom}: {len(analysis.insn)} decoded instructions screened for static targets")
