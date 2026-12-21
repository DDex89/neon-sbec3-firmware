#!/usr/bin/env python3
"""Trace isolated stock freeze-frame and misfire writes on four exact 128 KiB ROMs."""

from dataclasses import dataclass
import hashlib
from itertools import product
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from cpu16sim import CPU, RAM_BASE


@dataclass(frozen=True)
class Layout:
    capture: int
    clear: int
    misfire: int
    frame: int
    fault: int
    age: int
    diag: int
    trans: int
    trans_mask: int
    coolant: int
    start_coolant: int
    coolant_raw: int
    lookup_result: int
    primary: int
    shared_secondary: int
    history: range
    current: range
    clear_extra: tuple
    watched: tuple


A = Layout(
    0x1F85A, 0x1F42E, 0x1F3AA, 0x00CF, 0x00BA, 0x00E0, 0x00DF,
    0x0110, 0x10, 0x0333, 0x0313, 0x0314, 0x03B0, 0xF000, 0xF12C,
    range(0x0077, 0x009C), range(0x0133, 0x0151),
    (0x017B, 0x0110, *range(0x00E9, 0x00F0), 0x026A),
    tuple(range(0x05F2, 0x0600)),
)
B = Layout(
    0x1F904, 0x1F4A8, 0x1F420, 0x00D7, 0x00C2, 0x00E8, 0x00E7,
    0x0140, 0x10, 0x034D, 0x032A, 0x032B, 0x02FE, 0xF006, 0xF132,
    range(0x0078, 0x00A3), range(0x0163, 0x0187),
    (0x01B4, 0x0140, 0x0103, *range(0x06F0, 0x06F6), 0x0284, 0x012F),
    (*range(0x0092, 0x0098), *range(0x05F2, 0x0600)),
)
C = Layout(
    0x1F882, 0x1F726, 0x1F2DC, 0x0100, 0x00C7, 0x0111, 0x0110,
    0x030F, 0x08, 0x000C, 0x000F, 0x000E, 0x0627, 0xEE60, 0xEF8C,
    range(0x014D, 0x0174), range(0x021C, 0x023C),
    (0x0110, 0x030F, 0x0610, 0x0120, 0x0112, 0x0113, 0x06C6, 0x00E8,
     0x00B5, 0x00B6, 0x02CE, 0x02CF, 0x02D0),
    (0x00B6, 0x02CF),
)

ROMS = {
    "04887050": (A, "4d564f3b3a49b4e3eba838562c7001fe5fa10b82756cf4e57aae0019ed3138ef"),
    "05293013AC": (B, "e2cd98527a32d0618d0c3f0bc0b637440d3a10e3447f93a51ae2fff49e539f23"),
    "05007038": (C, "82581758ea9cfbe3f45e01e27b425a1569caa99b6170c1f88fd6cdab9694f651"),
    "05293148AA": (C, "1c39aaef1f4702d2c4aeb1c35612083495a25a243705c62e99df11ba4ecb3951"),
}
SENTINEL = 0xA5


def new_cpu(rom, layout):
    cpu = CPU(rom, ram_size=0x800)
    for offset in (*layout.watched, *range(layout.frame, layout.frame + 14)):
        cpu.ram_byte(offset, SENTINEL)
    return cpu


def run(cpu, entry, expected, layout, clears=()):
    """Verify the exact footprint outside the isolated call stack and watched values."""
    sp = cpu.sp
    cpu.call(entry, max_steps=2000)
    writes = {addr for addr in cpu.writes if not 0xF8700 <= addr < 0xF8800}
    expected_addresses = {RAM_BASE + offset for offset in expected}
    assert writes == expected_addresses, (hex(entry), writes ^ expected_addresses)
    assert cpu.sp == sp and cpu.zk == 0xF and cpu.iz == 0x8000
    for offset in layout.watched:
        assert cpu.ram_byte(offset) == (0 if offset in clears else SENTINEL), hex(offset)


def word(rom, addr):
    return int.from_bytes(rom[addr:addr + 2], "big")


def thermistor_value(rom, table, raw):
    count, flags = rom[table:table + 2]
    assert count >= 2 and flags == 0x80
    points = [tuple(rom[i:i + 2]) for i in range(table + 2, table + 2 + count * 2, 2)]
    if raw <= points[0][0]:
        return points[0][1]
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        assert x1 > x0 and y0 >= y1
        if raw <= x1:
            return y0 - (raw - x0) * (y0 - y1) // (x1 - x0)
    return points[-1][1]


def check_freeze_frame(rom, layout):
    frame = set(range(layout.frame, layout.frame + 14))
    cpu = new_cpu(rom, layout)
    run(cpu, layout.clear, frame, layout)
    assert all(cpu.ram_byte(off) == 0 for off in frame)

    for new, old, same_id, expected in ((5, 1, False, set()),
                                         (2, 2, False, set()),
                                         (1, 2, False, set()),
                                         (3, 1, True, {layout.frame})):
        cpu = new_cpu(rom, layout)
        cpu.a, cpu.b = new, 1
        cpu.ram_byte(layout.frame, old)
        cpu.ram_byte(layout.frame + 1, 1 if same_id else SENTINEL)
        run(cpu, layout.capture, expected, layout)
        assert cpu.ram_byte(layout.frame) == (new if expected else old)

    rows = range(layout.primary, layout.primary + 13 * 20, 20)
    # The 1996 path does not inspect the primary row. Family C chooses
    # between live and saved inputs with bit 3 of the stock fault attributes.
    if layout is A:
        rows = (layout.primary,)
    ids = (1,)
    if layout is C:
        table = 0x385F
        assert rom[table + 1 * 10 + 3] & 8 == 0
        saved_id = next(i for i in range(224) if rom[table + i * 10 + 3] & 8)
        ids = (1, saved_id)

    cases = list(product(rows, ids, (False, True), (0,)))
    cases.extend(product((layout.primary,), (1,), (False, True), range(1, 256)))
    for row, fault_id, cold, raw in cases:
        cpu = new_cpu(rom, layout)
        cpu.a, cpu.b = 3, fault_id
        cpu.ix, cpu.xk = row, 1
        cpu.ram_byte(layout.frame, 1)
        cpu.ram_byte(0x0812, 8 if cold else 0)
        cpu.ram_byte(layout.coolant_raw, raw)
        hot, cool = (0x4257, 0x4247) if layout is C else (0x4034, 0x4024)
        run(cpu, layout.capture, frame | {layout.lookup_result}, layout)
        assert cpu.ram_byte(layout.frame) == 3 and cpu.ram_byte(layout.frame + 1) == fault_id
        assert (cool if cold else hot) in cpu.reads
        assert (hot if cold else cool) not in cpu.reads
        expected_temp = thermistor_value(rom, cool if cold else hot, raw)
        assert cpu.ram_byte(layout.frame + 5) == cpu.ram_byte(layout.lookup_result) == expected_temp
        assert (cpu.ix, cpu.xk) == (row, 1)
        if layout is not A:
            secondary = word(rom, 0x10000 + row + 16)
            saved = secondary != layout.shared_secondary and (layout is B or fault_id != 1)
            if saved:
                for descriptor_field in (2, 4):
                    address = RAM_BASE + word(rom, 0x10000 + secondary + descriptor_field)
                    assert address in cpu.reads
            else:
                live_rpm, live_map = (0x0012, 0x0324) if layout is C else (0x031D, 0x0283)
                assert {RAM_BASE + live_rpm, RAM_BASE + live_map} <= cpu.reads

    if layout is C:
        for matches in (False, True):
            cpu = new_cpu(rom, layout)
            cpu.a = SENTINEL if matches else 1
            run(cpu, 0x1F71A, frame if matches else set(), layout)
            assert all(cpu.ram_byte(off) == (0 if matches else SENTINEL) for off in frame)

    capture = 4 + len(cases)
    return capture, 1, 2 if layout is C else 0


def check_misfire(rom, layout):
    # Isolated ordinary guards, coolant boundaries, and the two threshold values
    # with/without the high flag. These calls do not run a monitor scheduler.
    cases = (
        # pending, diagnostic MIL, transmission MIL, age, current, start, result
        (0, 0, 0, 0x28, 0xFF, 0xA0, None),
        (1, 1, 0, 0x04, 0xFF, 0xA0, 0x80),
        (1, 0, 1, 0x04, 0xFF, 0xA0, 0x80),
        (1, 0, 0, 0x84, 0xFF, 0xA0, None),
        (1, 0, 0, 0x04, 0xC7, 0xA0, None),
        (1, 0, 0, 0x04, 0xD6, 0xC0, None),
        (1, 0, 0, 0x04, 0xD7, 0xC0, 0x85),
        (1, 0, 0, 0x04, 0xFF, 0xEA, None),
        (1, 0, 0, 0x27, 0xD7, 0xC0, 0xA8),
        (1, 0, 0, 0x28, 0xD7, 0xC0, "clear"),
        (1, 0, 0, 0xA8, 0xD7, 0xC0, "clear"),
    )
    rows = range(layout.primary, layout.primary + 13 * 20, 20)
    primary = {word(rom, 0x10000 + row + 2) for row in rows}
    secondary = {word(rom, 0x10000 + word(rom, 0x10000 + row + 16) + 6)
                 for row in rows}
    assert len(primary) == 13 and len(secondary) == 6

    for pending, diag, trans, age, temp, start, result in cases:
        cpu = new_cpu(rom, layout)
        cpu.ram_byte(layout.fault, pending)
        cpu.ram_byte(layout.diag, 0x80 if diag else 0)
        cpu.ram_byte(layout.trans, layout.trans_mask if trans else 0)
        cpu.ram_byte(layout.age, age)
        cpu.ram_byte(layout.coolant, temp)
        cpu.ram_byte(layout.start_coolant, start)
        if result != "clear":
            run(cpu, layout.misfire, {layout.age} if result is not None else set(), layout)
            assert cpu.ram_byte(layout.age) == (age if result is None else result)
            continue

        for offset in primary | secondary:
            cpu.ram_byte(offset, 0x7F)
        frame = set(range(layout.frame, layout.frame + 14))
        zeros = {layout.fault} | frame | set(layout.history) | set(layout.current)
        expected = zeros | primary | secondary | set(layout.clear_extra)
        # Family C also calls MonitorFlagsClear on the threshold branch.
        if layout is C:
            zeros.update(layout.watched)
        run(cpu, layout.misfire, expected, layout, clears=zeros)
        assert all(cpu.ram_byte(off) == 0 for off in zeros)
        assert all(cpu.ram_byte(off) == 0x5F for off in primary)
        assert all(cpu.ram_byte(off) == 0x77 for off in secondary)
    return len(cases)


def main():
    for pn, (layout, sha256) in ROMS.items():
        rom = (ROOT / "roms" / f"{pn}.bin").read_bytes()
        assert len(rom) == 0x20000 and hashlib.sha256(rom).hexdigest() == sha256, pn
        capture, clear, store = check_freeze_frame(rom, layout)
        misfire = check_misfire(rom, layout)
        print(f"{pn}: {capture} capture, {clear} clear, {store} store, {misfire} misfire cases")


if __name__ == "__main__":
    main()
