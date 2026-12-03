#!/usr/bin/env python3
"""Check both rev limiter branches on the pinned stock ROMs."""

import argparse
from itertools import product
from pathlib import Path

from cpu16sim import CPU, RAM_BASE
from gen_source import ROOT, annotation_set


RESUME_ADDRESSES = {
    "04887050": 0x10F8, "04887051": 0x10F8, "05269854": 0x10F8,
    "05293013AC": 0x110B, "05293014AC": 0x110B,
    "05007038": 0x161E, "05293148AA": 0x161E,
    "05269833AH": 0x1950, "05269833AI": 0x1950, "05269834AJ": 0x1950,
    "05293190AC": 0x19DC, "05032017AA": 0x1E7B,
}
LIMIT_BIT = 0x40


def check(pn):
    image = (Path(ROOT) / "roms" / f"{pn}.bin").read_bytes()
    own, reference = annotation_set(image, pn)
    assert reference if pn == "05293190AC" else getattr(own, "part_number", None) == pn
    ram = {name: int(offset, 16) for offset, name in own("ram.json").items()}
    (entry,) = (int(address, 16) for address, name in own("labels.json").items()
                if name == "FuelCutControl")
    base = RESUME_ADDRESSES[pn]
    thresholds = set(range(base, base + 4))
    ram_size = 0x800 if len(image) == 0x20000 else 0x1000
    cpu = CPU(image, ram_size=ram_size)
    blank = bytes(ram_size)
    count = 0
    for drive_set, was_active, rpm_upper, rpm_lower in product(
            (True, False), (False, True), range(256), (0, 0xFF)):
        selected = base + 2 * (not drive_set) + (not was_active)
        rpm_threshold = image[selected]
        cpu.reset_regs()
        cpu.mem[RAM_BASE:RAM_BASE + ram_size] = blank
        # Running reference, throttle open and zero road speed isolate the rev limiter.
        cpu.ram_word(ram["RefPeriod"], 0x0020)
        cpu.ram_byte(ram["ThrottleState"], 0x80)
        cpu.ram_word(ram["EngineRpm"], rpm_upper << 8 | rpm_lower)
        cpu.ram_byte(ram["DriveFlags"], 0x20 if drive_set else 0)
        cpu.ram_byte(ram["FuelModeFlags2"], LIMIT_BIT if was_active else 0)
        cpu.ram_byte(ram["RevLimitFlags"], LIMIT_BIT if was_active else 0)
        initial_sp = cpu.sp
        cpu.call(entry, max_steps=600)

        active = rpm_upper >= rpm_threshold if was_active else rpm_upper > rpm_threshold
        context = (pn, drive_set, was_active, rpm_upper, rpm_lower)
        assert cpu.reads & thresholds == {selected}, context
        assert cpu.ram_byte(ram["FuelModeFlags2"]) & LIMIT_BIT == LIMIT_BIT * active, context
        assert cpu.ram_byte(ram["RevLimitFlags"]) & 0xC0 == LIMIT_BIT * active, context
        assert cpu.sp == initial_sp and thresholds.isdisjoint(cpu.writes), context
        count += 1
    values = " ".join(f"${image[address]:02X}" for address in sorted(thresholds))
    print(f"{pn}: {count} cases; ${base:04X}–${base + 3:04X}: {values}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part_numbers", choices=tuple(RESUME_ADDRESSES), nargs="*")
    args = parser.parse_args()
    for pn in args.part_numbers or RESUME_ADDRESSES:
        check(pn)


if __name__ == "__main__":
    main()
