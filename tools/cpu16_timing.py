#!/usr/bin/env python3
"""CPU16 instruction timing after the CPU16 Reference Manual (CPU16RM/AD Rev. 1), section 8.

Clock periods of one executed instruction:

    CLT = cycles from Table 6-36 (tools/cpu16_cycles.json): every bus cycle aligned, 16-bit, two clocks
    total = CLT + wait clocks, where every bus cycle to a slower region adds that region's wait states
    (section 8.4: CLI stays constant, only CLP and CLO grow)

Bus cycles (section 8.2):
- program accesses: one prefetch per instruction word; change-of-flow instructions take the
  program-access count of Table 8-2 (taken / not taken);
- operand accesses: counted from the accesses the instruction actually made, one bus cycle per
  aligned 16-bit word touched for reading and one per word touched for writing (Table 8-1: a
  misaligned word is two bus cycles, a read-modify-write reads and writes).

Wait states of the SBEC3 regions come from the chip selects the stock Reset programs (all A/B/C
images, docs/en/architecture.md): CSBOOT/CS0 over the program flash $00000-$3FFFF with
CSORBT $6870 (DSACK field 1 = one wait state), CS2 at $F9000-$F97FF with one wait state. Internal
RAM and the module registers have none. The program runs from flash, so every program access
has one wait state.

Interrupt exception processing is not an instruction. The model charges it as SWI (Table 6-36,
16 clocks: two stacking writes, the vector fetch and the pipeline refill) plus one bus cycle for
the interrupt acknowledge, with the waits of the vector fetch and the three refill prefetches
from flash: 16 + 2 + 4 = 22 clocks. That is an estimate, not a figure of the manual.

    from cpu16_timing import Timing
    t = Timing()
    clocks = t.clocks(ins, taken, reads, writes)
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
_TABLE = json.load(open(os.path.join(HERE, "cpu16_cycles.json")))["cycles"]

# Table 8-2: program accesses of change-of-flow instructions (taken, not taken)
_FLOW = {"BRA": (3, 3), "BRN": (1, 1), "LBRA": (3, 3), "LBRN": (2, 2), "JMP": (3, 3),
         "JSR": (3, 3), "BSR": (3, 3), "LBSR": (3, 3), "RTS": (3, 3), "SWI": (3, 3), "RTI": (3, 3)}
_SHORT = {"BCC", "BCS", "BEQ", "BGE", "BGT", "BHI", "BLE", "BLS", "BLT", "BMI", "BNE", "BPL", "BVC", "BVS"}
_LONG = {"L" + m for m in _SHORT} | {"LBEV", "LBMV"}
EXCEPTION_CLOCKS = 22        # interrupt entry, see the module text
FLASH_END = 0x40000
CS2 = (0xF9000, 0xF9800)


def region_waits(addr, flash_ws=1, cs2_ws=1):
    if addr < FLASH_END:
        return flash_ws
    if CS2[0] <= addr < CS2[1]:
        return cs2_ws
    return 0


class Timing:
    def __init__(self, flash_ws=1, cs2_ws=1):
        self.flash_ws, self.cs2_ws = flash_ws, cs2_ws

    def base(self, ins, taken=True):
        """CLT of Table 6-36 for this instruction (clock periods, zero wait states)."""
        v = _TABLE[ins.key]
        if ins.mn in ("PSHM", "PULM"):
            n = bin(dict(ins.vals)["ii"] & 0x7F).count("1")
            return 4 + 2 * n if ins.mn == "PSHM" else 4 + 2 * (n + 1)
        if not re.fullmatch(r"\d+(,\s*\d+)?", v):
            raise ValueError("no cycle count for %s at $%05X" % (ins.mn, ins.addr))
        parts = [int(x) for x in v.split(",")]
        return parts[0] if taken or len(parts) == 1 else parts[1]

    def program_accesses(self, ins, taken=True):
        if ins.mn in _FLOW:
            return _FLOW[ins.mn][0 if taken else 1]
        if ins.mn in _SHORT:
            return 3 if taken else 1
        if ins.mn in _LONG:
            return 3 if taken else 2
        if ins.mn in ("BRCLR", "BRSET"):
            ind8 = ins.mode.startswith("IND8")
            return (4 if ind8 else 5) if taken else 3
        return ins.size // 2

    def operand_cycles(self, reads, writes):
        """Bus cycles per region of the operand accesses: {wait states: count}."""
        out = {}
        for group in (reads, writes):
            for w in {a >> 1 for a in group}:
                ws = region_waits(w << 1, self.flash_ws, self.cs2_ws)
                out[ws] = out.get(ws, 0) + 1
        return out

    def clocks(self, ins, taken=True, reads=(), writes=()):
        """Clock periods of one executed instruction with the SBEC3 wait states."""
        clt = self.base(ins, taken)
        waits = self.program_accesses(ins, taken) * region_waits(ins.addr, self.flash_ws, self.cs2_ws)
        for ws, n in self.operand_cycles(reads, writes).items():
            waits += ws * n
        return clt + waits


def selftest():
    """Spot values of Table 6-36 and the section 8.5 example."""
    from cpu16 import decode
    t = Timing()
    def ins(hexbytes, addr=0x10000):
        mem = bytearray(0x20000)
        b = bytes.fromhex(hexbytes)
        mem[addr:addr + len(b)] = b
        return decode(mem, addr)
    cases = [("85 10", "LDD", 6), ("FA 01 23 44", "JSR", 10), ("27 F7", "RTS", 12), ("27 77", "RTI", 12),
             ("B0 10", "BRA", 6), ("37 25", "EMUL", 10), ("37 28", "EDIV", 24), ("37 24", "MUL", 10),
             ("37 20", "SWI", 16), ("34 03", "PSHM", 8), ("35 7F", "PULM", 20)]
    for hx, mn, clt in cases:
        i = ins(hx)
        assert i.mn == mn and t.base(i) == clt, (hx, i.mn, t.base(i), clt)
    bne = ins("B6 04")
    assert bne.mn == "BNE" and t.base(bne, True) == 6 and t.base(bne, False) == 2
    # Section 8.5.1.1: LDD IND8,X from RAM, 16-bit buses, 2 clocks per bus cycle: CLT 6 (CLO 2, CLP 2, CLI 2).
    ldd = ins("85 10")
    assert ldd.mn == "LDD" and Timing(0, 0).clocks(ldd, True, {0xF8010, 0xF8011}, ()) == 6
    # The same instruction fetched from the SBEC3 flash (one wait state): one program access more clock.
    assert t.clocks(ldd, True, {0xF8010, 0xF8011}, ()) == 7
    # A word read from flash (calibration constant): one more wait clock; misaligned word: two.
    assert t.clocks(ldd, True, {0x02000, 0x02001}, ()) == 8
    assert t.clocks(ldd, True, {0x02001, 0x02002}, ()) == 9
    print("cpu16_timing: %d table spot values, branch taken/not taken, PSHM/PULM, section 8.5 example and wait states OK"
          % len(cases))


if __name__ == "__main__":
    selftest()
