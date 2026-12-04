"""Check exact-ROM O2 special-cell transitions with stock calibration."""

from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

from cpu16sim import CPU

ROOT = Path(__file__).resolve().parents[1]
ENTRY = 0x08984
CELL = 0x0563


def expected_cell(special, rpm, pressure, calibration):
    low_rpm, high_rpm, rpm_margin, low_map, high_map, map_margin = calibration
    if pressure < low_map - map_margin:
        row = 0
    elif pressure < high_map - map_margin:
        row = 3
    else:
        row = 6
    # The native helper subtracts six from special indices 9 and 10.
    # Both resulting values take the default RPM branch.
    assert special in (9, 10)
    if rpm <= low_rpm + rpm_margin:
        return row
    if rpm <= high_rpm + rpm_margin:
        return row + 1
    return row + 2


def check(image):
    raw = image[0x12D8:0x12E1]
    calibration = tuple(int.from_bytes(raw[i:i+2], "big") for i in (0, 2, 4)) + tuple(raw[6:])
    low, high, margin, *_ = calibration
    points = sorted({bound + step for bound in (low-margin, low+margin, high-margin, high+margin)
                     for step in (-1, 0, 1)})
    total = 0
    for drive_set, rpm, pressure in product((False, True), points, range(256)):
        cpu = CPU(image, ram_size=0x800)
        cpu.ram_byte(0x0305, 0x20 if drive_set else 0)
        cpu.call(ENTRY)
        special = 10 if drive_set else 9
        assert cpu.ram_byte(CELL) == special
        cpu.ram_byte(0x031F, 0x80)
        cpu.ram_word(0x0306, rpm)
        cpu.ram_byte(0x032B, pressure)
        sp = cpu.sp
        cpu.call(ENTRY)
        observed = cpu.ram_byte(CELL)
        expected = expected_cell(special, rpm, pressure, calibration)
        assert observed == expected and cpu.sp == sp, (special, rpm, pressure, observed, expected)
        total += 1
    print(f"05269854: {total} stock idle-to-grid O2 transitions; calibration {raw.hex(' ')}")


if __name__ == "__main__":
    image = Path(sys.argv[1]).read_bytes()
    variant = json.loads((ROOT / "tools" / "variants.json").read_text(encoding="utf-8"))["05269854"]
    assert len(image) == variant["size"] and sha256(image).hexdigest() == variant["sha256"]
    check(image)
