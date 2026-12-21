#!/usr/bin/env python3
"""Check named stock CPU16 exception handlers with an already supplied frame.

The routine decodes and runs only the stock vector targets through the first
shared startup store. It models neither the exception trigger nor MMIO effects.
CPU16RM §9.4, Fig. 9-1 defines the two saved words. Here their values are
supplied as data, independently of any particular fault PC or vector timing.
"""

from hashlib import sha256
from itertools import product
import json
from stock_ic1_knock_audit import ROOT, RAM_BASE, Trace, decode, equates


FAMILY = {
    "04887050": ("04887051", 0x0C6CE, 0x0C7C0, 0x8774),
    "05293013AC": ("05293014AC", 0x0C7CE, 0x0C8C0, 0x8772),
}
VECTORS = {4: (0, 0x20), 5: (6, 0x10), 8: (12, 0x08), 0x18: (18, 0x04),
           7: (24, 0x02), 6: (30, 0x01)}
BUS_ERROR_VECTOR = 5


def get_rom(pn, variants):
    info = variants.get(pn)
    if info is None:
        path = ROOT / "annotations" / "ports" / pn / "stats.json"
        info = json.loads(path.read_text(encoding="utf-8"))
    image = (ROOT / "roms" / f"{pn}.bin").read_bytes()
    assert len(image) == 0x20000 and sha256(image).hexdigest() == info["sha256"], pn
    return image


def check_bus_error_prefix(image, entry, anchor):
    """Locate the stock SP write relative to the first BERR instruction."""
    pc = entry
    prefix = []
    while pc != anchor:
        assert len(prefix) < 31 and entry <= pc < anchor, (entry, anchor, pc)
        ins = decode(image, pc)
        prefix.append(ins.mn)
        pc = ins.target() if ins.mn == "BRA" else pc + ins.size
    assert prefix == [
        "LDE", "BRA", "ORP", "LDAB", "TBZK", "LDZ", "CLRB", "TBEK",
        "LDD", "STD", "LDD", "STD", "LDAA", "STAA", "LDD", "STD",
        "LDAA", "STAA", "STE", "ORE", "STE", "TSX", "LDD", "STD",
        "STD", "LDD", "STD", "STD", "LDAB", "TBSK",
    ]
    ins = decode(image, anchor)
    assert ins.mn == "LDS" and ins.mode == "IMM16" and dict(ins.vals)["jjkk"] == 0x87FE
    return len(prefix)


def check(image, eq, pc, continuation, mask, previous_sp, reset_word, mode):
    c = Trace(image)
    c.set20("S", 0xF0000 | previous_sp)
    c.set20("Z", 0x99D7B)
    c.set20("X", 0xC42E6)
    c.ek = 8
    c.set_ccr(0x1140 if mode else 0x68E0)
    saved_status = 0xA5E1 if mode else 0x5110
    saved_address = 0x5004 if mode else 0xFFFE
    old_flags = 0x55D5 if mode else 0xAA2A
    for name, value in (("UnexpectedIrqFlags", old_flags), ("ResetCheckWord", reset_word)):
        c.ram_word(eq[name], value)
    c.mem[0xF85F2:0xF8600] = sentinel = bytes(range(14))

    # CPU16RM Fig. 9-1: low PC at old SP, then CCR/PK at old SP minus two.
    c.push(saved_address)
    c.push(saved_status)
    stacked_sp = (0xF0000 | previous_sp) - 4
    assert (c.sk << 16) | c.sp == stacked_sp
    c.reads.clear()
    c.writes.clear()
    c.jump(pc)
    sp_rebased = False
    for _ in range(40):
        c.step(c.pc)
        physical_sp = (c.sk << 16) | c.sp
        if physical_sp == 0xF87FE:
            sp_rebased = True
        assert physical_sp == (0xF87FE if sp_rebased else stacked_sp), (pc, physical_sp)
        if c.pc == continuation:
            break
    else:
        raise AssertionError((hex(pc), hex(c.pc)))

    saved_words = set(range(stacked_sp + 2, stacked_sp + 6))
    expected_reads = saved_words.copy()
    for name in ("UnexpectedIrqFlags", "ResetCheckWord"):
        expected_reads.update(range(RAM_BASE + eq[name], RAM_BASE + eq[name] + 2))
    assert c.reads == expected_reads, (pc, c.reads ^ expected_reads)

    stores = [("SYNCR", 2, 0x7F80), ("SIMCR", 2, 0x6148), ("RAMBAH_L", 1, 0xFF),
              ("RAMBAL", 2, 0x8000), ("RAMMCR", 1, 0x08), ("Scratch0", 2, mask),
              ("UnexpectedIrqFlags", 2, old_flags | mask), ("Scratch2", 2, saved_address),
              ("UnexpectedEventContextWord1", 2, saved_address), ("Scratch4", 2, saved_status),
              ("UnexpectedEventContextWord0", 2, saved_status), ("SystemFlags00A", 1, 0x80)]
    assert sp_rebased and c.ccr() & 0xE0 == 0xE0
    assert c.reg20("Z") == RAM_BASE and c.ek == 0
    assert c.stores == [(RAM_BASE + eq[name], width) for name, width, _ in stores], (pc, c.stores)
    complements = ((reset_word >> 8) ^ (reset_word & 0xFF)) == 0xFF
    marker = 0x4AB5 if complements else 0x4AB4
    assert c.iy == marker
    c.step(continuation)
    stores.append(("ResetCheckWord", 2, marker))
    assert c.stores == [(RAM_BASE + eq[name], width) for name, width, _ in stores], (pc, c.stores)
    for name, width, value in stores:
        address = RAM_BASE + eq[name]
        assert c.mem[address:address + width] == value.to_bytes(width, "big"), (pc, name)
    assert c.mem[0xF85F2:0xF8600] == sentinel
    assert c.writes.isdisjoint(saved_words)


def main():
    variants = json.loads((ROOT / "tools" / "variants.json").read_text(encoding="utf-8"))
    for primary, (sibling, first, continuation, conditional_sp) in FAMILY.items():
        eq = equates(primary)
        previous_sps = (0x87FE, 0x87A2, 0x8798, conditional_sp, conditional_sp - 10, 0x8704)
        reset_words = (0x00FF, 0xFF00, 0x55AA, 0x0000, 0xFFFF, 0x4AB5)
        primary_handlers = None
        for pn in (primary, sibling):
            image = get_rom(pn, variants)
            handlers = []
            for vector, (offset, mask) in VECTORS.items():
                handler = int.from_bytes(image[2 * vector:2 * vector + 2], "big")
                assert handler == first + offset, (pn, vector, handler)
                if vector == BUS_ERROR_VECTOR:
                    anchor = first + 0x78
                    prior_count = check_bus_error_prefix(image, handler, anchor)
                    print(f"{pn}: BERR entry ${handler:05X}; {prior_count} instructions "
                          f"before the SP write at ${anchor:05X}", flush=True)
                handlers.append(image[handler:continuation + 2])
                for sp, word, mode in product(previous_sps, reset_words, (False, True)):
                    check(image, eq, handler, continuation, mask, sp, word, mode)
            if primary_handlers is None:
                primary_handlers = handlers
            else:
                assert handlers == primary_handlers, (pn, "exception prefixes differ")
            print(f"{pn}: {6 * len(previous_sps) * len(reset_words) * 2} exact-ROM supplied-frame cases; "
                  f"six vectors, shared startup ${continuation:05X}, "
                  "zero additional firmware pushes, old SP abandoned for $F87FE", flush=True)


if __name__ == "__main__":
    main()
