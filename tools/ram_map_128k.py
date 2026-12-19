#!/usr/bin/env python3
"""Export byte-level RAM evidence for the four A/B stock SBEC3 images, or with --family-c for the
family C pair 05007038 / 05293148AA (same program)."""

import argparse
from collections import defaultdict
import csv
from pathlib import Path

from analyse import Analysis
from cpu16 import sext
from cpu16sim import CPU, RAM_BASE
from fault_helpers import FAULT_BITMAP_BYTES
from gen_source import Names, annotation_set
from revision import WORD


ROOT = Path(__file__).resolve().parents[1]
SIZE = 0x800
CANDIDATE = range(0x5F2, 0x600)
LAYOUTS = {
    # Image pair, warm/cold clear starts, exclusive end, EEPROM table/count, bitmap bases.
    ("04887050", "04887051"): (0x10A, 0x032, 0x700, 0x13F84, 51, (0x0077, 0x0133)),
    ("05293013AC", "05293014AC"): (0x13A, 0x034, 0x726, 0x171A6, 80, (0x0078, 0x0163)),
}
# Family C: Reset clears $F8174-$F877A (warm) or $F8055-$F877A (cold, failed RAM check) and
# $F800A-$F8029; EepromReadInit reads 88 four-byte entries (EEPROM address, RAM offset) at
# $1EA80-$1EBDF; FaultMem $F814D and FaultSet $F821C (labels FaultMem03 = $0150, FaultSet00).
FAMILY_C = {
    ("05007038", "05293148AA"): (0x174, 0x055, 0x77B, 0x1EA80, 88, (0x014D, 0x021C)),
}
DIRECT_Z = {"IND8, Z", "IND16, Z"}
# CLR/CLRW only write their operand (CPU16 Reference Manual 8.2.2.2), like the stores.
WRITE_ONLY = {"STAA", "STAB", "STD", "STE", "STX", "STY", "STZ", "STS", "CLR", "CLRW"}
MODIFY = {op + suffix for op in ("ASL", "ASR", "LSR", "LSL", "COM", "DEC", "INC", "NEG", "ROL", "ROR",
                                 "BCLR", "BSET") for suffix in ("", "W")}
READ_ONLY = WORD - WRITE_ONLY | {
    "ADCA", "ADCB", "ADDA", "ADDB", "ANDA", "ANDB", "BITA", "BITB", "BRCLR", "BRSET",
    "CMPA", "CMPB", "EORA", "EORB", "LDAA", "LDAB", "ORAA", "ORAB", "SBCA", "SBCB",
    "SUBA", "SUBB", "TST", "TSTW",
}
FIELDS = ("rom", "address", "z_offset", "symbol", "evidence", "direct_z_modeled_reads_rom_pc",
          "direct_z_writes_rom_pc", "eeprom_restore_source", "reset_clear", "region", "bit_notes")


def word(image, offset):
    return int.from_bytes(image[offset:offset + 2], "big")


def hex_values(values):
    return " ".join(f"${value:05X}" for value in values)


def direct_references(image, analysis, names):
    """Count both byte lanes and check the classification using the CPU16 model."""
    reads, writes = defaultdict(list), defaultdict(list)
    cpu = CPU(image, SIZE)
    count = 0
    for pc, op in sorted(analysis.insn.items()):
        if op.mode not in DIRECT_Z or any(lo <= pc < hi for lo, hi in names.z_not_base):
            continue
        values = dict(op.vals)
        offset = values["ff"] if "ff" in values else sext(values["gggg"], 16)
        lanes = 2 if op.mn in WORD or op.mn.endswith("W") else 1
        if not -1 <= offset < SIZE or offset + lanes <= 0:
            continue
        assert op.mn in READ_ONLY | WRITE_ONLY | MODIFY, op
        assert 0 <= offset and offset + lanes <= SIZE, op
        expected = set(range(RAM_BASE + offset, RAM_BASE + offset + lanes))
        cpu.reset_regs()
        cpu.reads.clear()
        cpu.writes.clear()
        cpu.jump(pc)
        cpu.step(pc)
        actual_read = {a for a in cpu.reads if RAM_BASE <= a < RAM_BASE + SIZE}
        actual_write = {a for a in cpu.writes if RAM_BASE <= a < RAM_BASE + SIZE}
        assert actual_read == (set() if op.mn in WRITE_ONLY else expected), op
        assert actual_write == (set() if op.mn in READ_ONLY else expected), op
        for address in actual_read:
            reads[address - RAM_BASE].append(pc)
        for address in actual_write:
            writes[address - RAM_BASE].append(pc)
        count += 1
    return reads, writes, count


def check_extended_references(analysis):
    """Exclude the candidate at any EK bank, including every byte lane."""
    candidate = {RAM_BASE + offset for offset in CANDIDATE}
    count = 0
    for ins in analysis.insn.values():
        if ins.mode != "EXT":
            continue
        assert ins.mn in READ_ONLY | WRITE_ONLY | MODIFY | {"LDED", "STED"}, ins
        width = 1
        if ins.mn in {"LDED", "STED"}:
            width = 4
        elif ins.mn in WORD or ins.mn.endswith("W"):
            width = 2
        displacement = dict(ins.vals)["hhll"]
        for bank in range(16):
            start = (bank << 16) | displacement
            assert candidate.isdisjoint((start + lane) & 0xFFFFF for lane in range(width)), ins
        count += 1
    return count


def image_rows(pn, layout, family_c=False):
    image = (ROOT / "roms" / f"{pn}.bin").read_bytes()
    own, reference = annotation_set(image, pn)
    if len(image) != 0x20000 or reference or getattr(own, "part_number", None) != pn:
        raise ValueError(f"{pn}: archived ROM hash or part number mismatch")
    analysis = Analysis(image).run()
    assert not analysis.problems and not analysis.indirect and len(analysis.ram_jumps) == 1
    assert (word(image, 0), word(image, 4), word(image, 6)) == (0x0FF0, 0x87FE, 0x8000)
    names = Names(analysis, image, own, reference)
    reads, writes, count = direct_references(image, analysis, names)
    extended = 0 if family_c else check_extended_references(analysis)
    warm, cold, end, table, entries, bitmap_bases = layout
    if family_c:
        # Four-byte entries: EEPROM address word, RAM offset word.
        eeprom = {word(image, table + i * 4 + 2): word(image, table + i * 4) for i in range(entries)}
    else:
        eeprom = {word(image, table + entries * 2 + i * 2): word(image, table + i * 2)
                  for i in range(entries)}
    assert len(eeprom) == entries and all(0 <= offset < SIZE for offset in eeprom)
    if not family_c:
        assert not (set(reads) | set(writes) | eeprom.keys() | names.ram.keys()).intersection(CANDIDATE)
    bitmap_names = {base + i: f"{prefix}{i:02X}"
                    for base, prefix in zip(bitmap_bases, ("FaultMem", "FaultSet"), strict=True)
                    for i in range(FAULT_BITMAP_BYTES)}
    rows = []
    for offset in range(SIZE):
        name = names.ram.get(offset, "")
        rd, wr = reads.get(offset, ()), writes.get(offset, ())
        reset = "warm+cold" if warm <= offset < end else "cold" if cold <= offset < warm else ""
        if family_c and 0x00A <= offset < 0x02A:
            reset = "warm+cold"
        tested = []
        if name:
            tested.append("symbol")
        if rd or wr:
            tested.append("direct Z")
        if offset in eeprom:
            tested.append("EEPROM restore")
        if offset in bitmap_names:
            tested.append("fault bitmap")
        if offset in CANDIDATE and not family_c:
            region = "Spark candidate; ownership open"
        elif offset >= 0x700:
            region = "upper page; stack, diagnostics and fixed data"
        else:
            region = "SRAM"
        bits = names.bits.get(name, {}) | names.bits.get(bitmap_names.get(offset), {})
        rows.append((pn, f"${RAM_BASE + offset:05X}", f"${offset:04X}", name,
                     " | ".join(tested) or "unclassified by this inventory", hex_values(rd), hex_values(wr),
                     f"${eeprom[offset]:03X}" if offset in eeprom else "", reset, region,
                     " | ".join(f"{bit}={text}" for bit, text in sorted(bits.items()))))
    named = sum(bool(row[3]) for row in rows)
    covered = sum(row[4] != "unclassified by this inventory" for row in rows)
    print(f"{pn}: {count} direct Z instructions checked, {len(reads.keys() | writes.keys())} direct bytes, "
          f"{named} labels, {len(eeprom)} EEPROM bytes, {covered} bytes with inventoried use. "
          f"{extended} EXT instructions excluded from the candidate.", flush=True)
    return image, analysis, rows


def free_runs(rows):
    """Print SRAM runs below $700 with no symbol, direct Z use, EEPROM restore or fault bitmap byte."""
    free = [int(row[2][1:], 16) for row in rows
            if row[4] == "unclassified by this inventory" and int(row[2][1:], 16) < 0x700]
    runs, start = [], None
    for offset in range(0x701):
        if offset in free and start is None:
            start = offset
        elif offset not in free and start is not None:
            runs.append((start, offset))
            start = None
    longer = [(a, b) for a, b in runs if b - a >= 5]
    print(f"{rows[0][0]}: {len(free)} SRAM bytes below $0700 without inventoried use; runs of 5 or more: "
          + ", ".join(f"${RAM_BASE + a:05X}-${RAM_BASE + b - 1:05X} ({b - a})" for a, b in longer), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="destination CSV")
    parser.add_argument("--family-c", action="store_true", help="map family C (05007038 / 05293148AA) instead of A/B")
    args = parser.parse_args()
    output, family_c = args.output, args.family_c
    all_rows = []
    for variants, layout in (FAMILY_C if family_c else LAYOUTS).items():
        original, primary, rows = image_rows(variants[0], layout, family_c)
        sibling, secondary, sibling_rows = image_rows(variants[1], layout, family_c)
        assert primary.insn.keys() == secondary.insn.keys()
        assert all(ins.raw == secondary.insn[pc].raw for pc, ins in primary.insn.items())
        assert original != sibling
        assert all(left[1:3] == right[1:3] and left[5:9] == right[5:9]
                   for left, right in zip(rows, sibling_rows, strict=True))
        all_rows.extend(rows + sibling_rows)
        if family_c:
            free_runs(rows)
    with output.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(FIELDS)
        writer.writerows(all_rows)


if __name__ == "__main__":
    main()
