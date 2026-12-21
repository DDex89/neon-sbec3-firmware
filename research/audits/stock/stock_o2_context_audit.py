#!/usr/bin/env python3
"""Follow the five bank-0 O2SwitchState reads on the stock A/B family images."""

from dataclasses import dataclass
import hashlib
from itertools import product
import json

from stock_obd_reset_retention_audit import CPU, RAM_BASE, ROOT, decode


@dataclass(frozen=True)
class Layout:
    save: int
    bank_switch: int
    restored: int
    ram_bases: tuple[int, int]
    rom_tables: tuple[int, int]


FAMILIES = {
    ("04887050", "04887051"): Layout(
        0x097B6, 0x097C0, 0x097F6, (0x8500, 0x8521), (0x8714, 0x878C),
    ),
    ("05293013AC", "05293014AC"): Layout(
        0x098B2, 0x098BC, 0x098F2, (0x850F, 0x8530), (0x8802, 0x887A),
    ),
}
ROW_OFFSETS = (0x28, 0x3C, 0x50, 0x64)
DESTINATIONS = (0x16, 0x17, 0x18, 0x19, 0x14)
ROW_SCRATCH = 0x00FE  # Temp4FE


def collect_reads(image, layout):
    reads = set()
    address = layout.bank_switch
    assert decode(image, address).mn == "TBZK"
    before = decode(image, layout.save)
    assert before.mn == "PSHM" and dict(before.vals)["ii"] == 0x38
    while address < layout.restored:
        instruction = decode(image, address)
        if instruction.mode == "IND8, Z":
            assert instruction.mn in ("LDAA", "LDAB") and dict(instruction.vals)["ff"] == 0
            reads.add(address)
        address += instruction.size
    restore = decode(image, layout.restored - 2)
    assert restore.mn == "PULM" and dict(restore.vals)["ii"] == 0x0E
    assert address == layout.restored and len(reads) == 5
    return reads


def trace_row(image, layout, ram_base, rom_table, row, flag_set, read_sites):
    cpu = CPU(image, ram_size=0x800)
    cpu.xk, cpu.ix = 0xF, ram_base
    cpu.iy = rom_table
    cpu.ram_word(ROW_SCRATCH, row)
    cpu.ram_byte(0, 0x7C)
    cpu.ram_byte(ram_base - 0x8000 + 0x1D, 8 if flag_set else 0)
    saved = cpu.sp, cpu.k(), cpu.iy, cpu.iz
    cpu.jump(layout.save)
    observed = []
    for _ in range(30):
        if cpu.pc == layout.restored:
            break
        if cpu.pc in read_sites:
            observed.append(cpu.reg20("Z"))
        cpu.step(cpu.pc)
    else:
        raise AssertionError(("Z was not restored", cpu.pc))

    def word(address):
        return int.from_bytes(image[address:address + 2], "big")

    group = rom_table + row + (4 if flag_set else 12)
    expected = [word(rom_table + row + 2), *(word(group + offset) for offset in (0, 2, 4, 6))]
    assert observed == expected and set(expected) <= cpu.reads
    assert RAM_BASE not in cpu.reads and RAM_BASE not in cpu.writes
    assert saved == (cpu.sp, cpu.k(), cpu.iy, cpu.iz)
    assert [cpu.mem[0xF0000 + ram_base + offset] for offset in DESTINATIONS] == [
        image[address] for address in expected
    ]


def main():
    for numbers, layout in FAMILIES.items():
        for pn in numbers:
            directory = ROOT / "annotations" / "ports" / pn
            image = (ROOT / "roms" / f"{pn}.bin").read_bytes()
            metadata = json.loads((directory / "stats.json").read_text(encoding="utf-8"))
            assert len(image) == 0x20000 and hashlib.sha256(image).hexdigest() == metadata["sha256"]
            context = json.loads((directory / "analysis.json").read_text(encoding="utf-8"))
            assert [f"{layout.bank_switch:05X}", f"{layout.restored:05X}"] in [
                region[:2] for region in context["z_not_base"]
            ]
            read_sites = collect_reads(image, layout)
            cases = product(zip(layout.ram_bases, layout.rom_tables, strict=True),
                            ROW_OFFSETS, (False, True))
            count = 0
            for (ram_base, rom_table), row, flag_set in cases:
                trace_row(image, layout, ram_base, rom_table, row, flag_set, read_sites)
                count += 1
            print(f"{pn}: {count} O2SwitchState context cases, five bank-0 reads per case")


if __name__ == "__main__":
    main()
