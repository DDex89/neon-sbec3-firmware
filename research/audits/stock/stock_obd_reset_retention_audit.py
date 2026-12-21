#!/usr/bin/env python3
"""Exercise reset retention and repeated OBD failures on stock 256 KiB images."""

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))

from cpu16 import decode
from cpu16sim import CPU, RAM_BASE


@dataclass(frozen=True)
class Layout:
    main: int
    publish_checksum: int
    fault_table: int
    two_trip: int
    row_count: int
    prior: int
    qualification: int
    report: int
    freeze: int
    obd_clear: int
    monitor_clear: int
    history_clear: int
    obd_reset: int
    eeprom_init: int
    vss_phase: int
    vss: int
    trans_mil: int


LAYOUTS = {
    "05293190AC": Layout(
        0x0DC36, 0x0E0AC, 0x4052, 0x75FA, 0x7746, 0x009D, 0x244E2, 0x245CC,
        0x20A4A, 0x20900, 0x2457A, 0x241E4, 0x20D4A, 0x38674, 0x231D6, 0x23970, 0x22CF0,
    ),
    "05269833AH": Layout(
        0x0DCA6, 0x0E102, 0x3F88, 0x75FA, 0x7746, 0x009D, 0x244EA, 0x245A8,
        0x20A20, 0x208D6, 0x24582, 0x241E4, 0x20D20, 0x3865A, 0x23010, 0x237A6, 0x22B30,
    ),
    "05269833AI": Layout(
        0x0DC18, 0x0E08A, 0x3F88, 0x75FA, 0x7746, 0x009D, 0x244EA, 0x245D4,
        0x20A20, 0x208D6, 0x24582, 0x241E4, 0x20D20, 0x38668, 0x231C4, 0x2395E, 0x22CDE,
    ),
    "05269834AJ": Layout(
        0x0DC18, 0x0E08A, 0x3F88, 0x75FA, 0x7746, 0x009D, 0x244EA, 0x245D4,
        0x20A20, 0x208D6, 0x24582, 0x241E4, 0x20D20, 0x38668, 0x231C4, 0x2395E, 0x22CDE,
    ),
    "05032017AA": Layout(
        0x0DC50, 0x0E0F6, 0x45F9, 0x7629, 0x7775, 0x009E, 0x244EC, 0x245D6,
        0x20A20, 0x208D6, 0x24584, 0x241E6, 0x20D22, 0x38674, 0x231DC, 0x23976, 0x22CFC,
    ),
}

RESULT = 0x0658
CHECKSUM = 0x0C3F0
HISTORY = 0x0122
CURRENT = 0x0500
READY = {
    0xFF70E: 0x80,  # ADC sequence complete
    0xFF90B: 0x01,  # nonzero GPT counter
    0xFFC1F: 0x80,  # QSPI transfer complete, default zero receive words
}


class Probe(CPU):
    def __init__(self, image, layout):
        super().__init__(image, ram_size=0x1000)
        self.entries = dict.fromkeys(
            (layout.qualification, layout.report, layout.freeze, layout.obd_clear,
             layout.obd_reset, layout.monitor_clear), 0
        )

    def rb(self, address):
        value = super().rb(address)
        if address == 0xFFA05:  # clock synthesizer locked
            return value | 0x08
        return READY.get(address, value)

    def step(self, pc):
        if pc in self.entries:
            self.entries[pc] += 1
        if self.mem[pc] == 0x27 and self.mem[pc + 1] == 0x71:
            # CPU16RM 5.2.1: LDED loads two words, E then D, with CCR unchanged.
            # This is used by the cold segment-constant copy.
            ins = decode(self.mem, pc)
            address = self.ea(ins)
            self.e, self.d = self.rw(address), self.rw(address + 2)
            self.jump(pc + ins.size)
            return
        super().step(pc)


@dataclass(frozen=True)
class Fault:
    index: int
    pcode: str
    attrs: int
    prior: int
    prior_mask: int
    result: int
    result_mask: int
    bitmap: int
    bitmap_mask: int


def fault_rows(image, layout):
    def word(address):
        return int.from_bytes(image[address:address + 2], "big")

    rows = []
    assert image[layout.row_count] == 22
    for row in range(layout.two_trip, layout.two_trip + 220, 10):
        ptr = word(row)
        index, remainder = divmod(ptr - layout.fault_table, 10)
        assert remainder == 0 and 0 <= index < 256
        assert image[ptr] == index and image[ptr + 1] == 1
        prior, result = word(row + 2), word(row + 6)
        assert result - RESULT == prior - layout.prior in range(3)
        assert image[row + 5] == image[row + 9]
        rows.append(Fault(index, "P" + image[ptr + 6:ptr + 8].hex().upper(),
                          image[ptr + 3], prior, image[row + 5], result, image[row + 9],
                          image[ptr + 5], image[ptr + 4]))
    assert len({f.index for f in rows}) == len({(f.prior, f.prior_mask) for f in rows}) == 22
    return rows


def ram(cpu):
    return cpu.mem[RAM_BASE:RAM_BASE + 0x1000]


def new_probe(image, layout, snapshot=None):
    cpu = Probe(image, layout)
    if snapshot is not None:
        cpu.mem[RAM_BASE:RAM_BASE + 0x1000] = snapshot
    return cpu


def qualify(cpu, layout, row, fails, report, freeze=False):
    if fails:
        cpu.ram_byte(row.result, cpu.ram_byte(row.result) | row.result_mask)
    else:
        cpu.ram_byte(row.result, cpu.ram_byte(row.result) & ~row.result_mask)
    calls = cpu.entries[layout.report], cpu.entries[layout.freeze]
    cpu.a = row.index
    cpu.call(layout.qualification, max_steps=1500)
    assert cpu.sp == 0x8FFE
    assert cpu.entries[layout.report] - calls[0] == int(report), row
    if not report:
        assert cpu.entries[layout.freeze] - calls[1] == int(freeze), row


def bit(cpu, offset, mask):
    return bool(cpu.ram_byte(offset) & mask)


def check_rows(image, layout, rows):
    """Use the real first-failure producers to seed the retained prior bits."""
    first_snapshot = bytearray(0x1000)
    for row in rows:
        enabled = bool(row.attrs & 0x80)
        cpu = new_probe(image, layout)
        qualify(cpu, layout, row, fails=True, report=False, freeze=(row.attrs & 0xC0) == 0xC0)
        assert bit(cpu, row.prior, row.prior_mask) == enabled, row
        assert bit(cpu, row.result, row.result_mask) == enabled, row
        assert not bit(cpu, HISTORY + row.bitmap, row.bitmap_mask), row
        first_snapshot[row.prior] |= cpu.ram_byte(row.prior)

        if not enabled:
            cpu.ram_byte(row.prior, row.prior_mask)
        qualify(cpu, layout, row, fails=True, report=enabled)
        assert bit(cpu, row.prior, row.prior_mask) == enabled, row
        assert bit(cpu, HISTORY + row.bitmap, row.bitmap_mask) == enabled, row
        assert bit(cpu, CURRENT + row.bitmap, row.bitmap_mask) == enabled, row

        qualify(cpu, layout, row, fails=False, report=False)
        assert not bit(cpu, row.prior, row.prior_mask), row
        assert not bit(cpu, row.result, row.result_mask), row
    return first_snapshot


def boot(image, layout, snapshot, retained):
    cpu = new_probe(image, layout, snapshot)
    reset = int.from_bytes(image[:4], "big") & 0xFFFFF
    publish = layout.publish_checksum
    for address in (publish - 0x30, publish):
        call, store = decode(image, address), decode(image, address + 4)
        assert call.mn == "JSR" and call.target() == CHECKSUM
        assert store.mn == "STD" and store.mode == "IND8, Z" and dict(store.vals)["ff"] == 6
    jump = decode(image, publish + 6)
    assert jump.mn == "JMP" and jump.target() == reset
    # Execute the actual key-return tail from CheckPowerDown up to Reset.
    cpu.jump(publish)
    for _ in range(8000):
        pc = (cpu.pk << 16) | cpu.pc
        if pc == reset:
            break
        cpu.step(pc)
    else:
        raise AssertionError(hex(pc))
    assert cpu.d == sum(ram(cpu)[0x000A:0x02EE]) & 0xFFFF
    assert cpu.ram_word(0x06) == cpu.d
    assert set(range(RAM_BASE + layout.prior, RAM_BASE + layout.prior + 3)) <= cpu.reads
    assert not cpu.reads & set(range(RAM_BASE + RESULT, RAM_BASE + RESULT + 3))
    if not retained:
        cpu.ram_word(0x06, (cpu.d + 1) & 0xFFFF)

    cpu.reads.clear()
    cpu.writes.clear()
    for _ in range(225000):
        pc = (cpu.pk << 16) | cpu.pc
        if pc == layout.main:
            break
        cpu.step(pc)
    else:
        raise AssertionError(hex(pc))
    assert cpu.sp == 0x8FFE and cpu.reg20("Z") == RAM_BASE
    assert cpu.ram_word(0x06) == (0x4AB5 if retained else 0x4AB6)
    assert cpu.entries[layout.obd_clear] == int(not retained)
    assert cpu.entries[layout.obd_reset] == 1
    assert cpu.entries[layout.monitor_clear] == 0
    assert cpu.mem[RAM_BASE + RESULT:RAM_BASE + RESULT + 3] == bytes(3)
    prior = set(range(RAM_BASE + layout.prior, RAM_BASE + layout.prior + 3))
    assert cpu.writes & prior == (set() if retained else prior)
    assert ram(cpu)[layout.prior:layout.prior + 3] == (
        snapshot[layout.prior:layout.prior + 3] if retained else bytes(3)
    )
    return ram(cpu)


def check_after_boot(image, layout, rows, snapshot, retained):
    for row in rows:
        cpu = new_probe(image, layout, snapshot)
        assert not bit(cpu, HISTORY + row.bitmap, row.bitmap_mask), row
        enabled = bool(row.attrs & 0x80)
        assert bit(cpu, row.prior, row.prior_mask) == (enabled and retained), row
        reports = enabled and retained
        qualify(cpu, layout, row, fails=True, report=reports,
                freeze=not retained and (row.attrs & 0xC0) == 0xC0)
        assert bit(cpu, HISTORY + row.bitmap, row.bitmap_mask) == reports, row
        assert bit(cpu, row.prior, row.prior_mask) == enabled, row


def check_clears(image, layout):
    for entry in (layout.obd_clear, layout.history_clear, layout.monitor_clear):
        cpu = new_probe(image, layout)
        watched = (*range(layout.prior, layout.prior + 3), *range(RESULT, RESULT + 3))
        for offset in watched:
            cpu.ram_byte(offset, 0xA5)
        cpu.call(entry, max_steps=3000)
        expected = 0 if entry == layout.monitor_clear else 0xA5
        assert all(cpu.ram_byte(offset) == expected for offset in watched), hex(entry)


def check_eeprom_table(image, layout):
    entry = layout.eeprom_init
    fixed, bank, start, offset, write, step, stop, loop = (
        decode(image, entry + i) for i in (2, 6, 10, 20, 24, 26, 28, 32)
    )
    assert (fixed.mn, fixed.mode) == ("STAB", "IND16, Z")
    assert bank.mn == "LDAB" and dict(bank.vals)["ii"] == 3
    assert (start.mn, stop.mn) == ("LDX", "CPX")
    assert offset.mn == "LDE" and dict(offset.vals)["gggg"] == 2
    assert (write.mn, write.mode) == ("STAA", "E, Z")
    assert step.mn == "AIX" and dict(step.vals)["ii"] == 4
    assert loop.mn == "BCS" and loop.target() == entry + 14
    table_start = 0x30000 + dict(start.vals)["jjkk"]
    table_end = 0x30000 + dict(stop.vals)["jjkk"]
    assert 0x30000 <= table_start < table_end < 0x40000
    assert (table_end - table_start) % 4 == 0
    destinations = {int.from_bytes(image[i + 2:i + 4], "big")
                    for i in range(table_start, table_end, 4)}
    assert len(destinations) == (table_end - table_start) // 4
    watched = set(range(layout.prior, layout.prior + 3)) | set(range(RESULT, RESULT + 3))
    assert not watched & (destinations | {dict(fixed.vals)["gggg"]})
    return len(destinations)


def check_vss(image, layout, rows, snapshots):
    row, = (fault for fault in rows if fault.pcode == "P0500")
    assert row.prior == layout.prior and row.prior_mask == 0x10
    assert row.result == RESULT and row.result_mask == 0x10
    enabled = bool(row.attrs & 0x80)
    sensor_shift = 4 if layout.prior == 0x009E else 0
    for snapshot, retained in snapshots:
        cpu = new_probe(image, layout, snapshot)
        seeds = {
            layout.prior - 1: 0,  # MonitorDisableFlags
            0x06B4: 0,  # SensorFaultFlags
            0x0774: 0x80,  # EngineStateFlags
            0x0A46 + sensor_shift: 0,  # SwitchInputs
            0x0A6A + sensor_shift: 0xC8,  # CoolantTemp
            0x0A85 + sensor_shift: 0,  # ManifoldVacuum
            0x0A9A + sensor_shift: 0,  # VehicleSpeed
            0x0C30: 0x80,  # ThrottleState
            0x0C31: 0x20,  # DriveFlags
            0x0C3C: 10,  # Count3s
            0x0C4C: 0x80,  # EngineRpm
            0x065D: 0xFE,  # Vss65D, one input below saturation
        }
        for offset, value in seeds.items():
            cpu.ram_byte(offset, value)
        cpu.call(layout.vss, max_steps=2000)
        assert cpu.entries[layout.qualification] == 1
        assert cpu.entries[layout.report] == int(enabled and retained)
        assert bit(cpu, row.prior, row.prior_mask) == enabled
        assert bit(cpu, row.result, row.result_mask) == enabled
        cpu.call(layout.vss, max_steps=2000)
        assert cpu.entries[layout.qualification] == (1 if enabled else 2)
        assert cpu.entries[layout.report] == int(enabled and retained)
        assert bit(cpu, HISTORY + row.bitmap, row.bitmap_mask) == (enabled and retained)

        # A qualifying nonzero-speed sample clears both bits.
        cpu.ram_byte(0x0A9A + sensor_shift, 5)
        cpu.ram_byte(0x065E, 0xFE)
        cpu.call(layout.vss, max_steps=2000)
        assert cpu.entries[layout.qualification] == (2 if enabled else 3)
        assert cpu.entries[layout.report] == int(enabled and retained)
        assert not bit(cpu, row.prior, row.prior_mask)
        assert not bit(cpu, row.result, row.result_mask)


def check_vss_phases(image, layout):
    gate = decode(image, layout.vss_phase)
    call = decode(image, gate.addr + gate.size)
    assert (gate.mn, gate.mode) == ("BRCLR", "IND16, Z")
    assert (dict(gate.vals)["gggg"], dict(gate.vals)["mm"]) == (0x0C3B, 0x10)
    assert call.mn == "JSR" and call.target() == layout.vss
    cpu = new_probe(image, layout)
    selected = []
    for phase in range(256):
        cpu.ram_byte(0x0C3D, (phase - 1) & 0xFF)
        cpu.call(0x0C000, max_steps=200)  # MainLoopCounters
        assert cpu.ram_byte(0x0C3D) == phase
        cpu.jump(gate.addr)
        cpu.step(gate.addr)
        pc = (cpu.pk << 16) | cpu.pc
        assert pc in (call.addr, gate.target())
        if pc == call.addr:
            selected.append(phase)
    assert selected == list(range(0x1F, 256, 0x20))


def check_transmission(image, layout, rows):
    row, = (fault for fault in rows if fault.pcode == "P0700")
    assert row.prior == layout.prior + 2 and row.prior_mask == 0x10
    enabled = bool(row.attrs & 0x80)
    equipment = 0x56 if layout.prior == 0x009E else 0x55
    status = 0x9C6 if layout.prior == 0x009E else 0x9C4
    cases = (
        # Equipment, new status, received flags, qualification and direct report.
        (0x20, 0x40, 0x13, False, True),
        (0x20, 0x40, 0x03, False, False),
        (0x20, 0x40, 0x0A, True, False),
        (0x00, 0x40, 0x13, False, False),
        (0x20, 0x00, 0x13, False, False),
    )
    for installed, received, state, qualifies, reports in cases:
        cpu = new_probe(image, layout)
        cpu.ram_byte(equipment, installed)
        cpu.ram_byte(0x06BE, received)
        cpu.ram_byte(status, state)
        cpu.call(layout.trans_mil, max_steps=2000)
        assert cpu.entries[layout.qualification] == int(qualifies)
        assert cpu.entries[layout.report] == int(reports)
        assert bit(cpu, row.prior, row.prior_mask) == (qualifies and enabled)
        assert bit(cpu, HISTORY + row.bitmap, row.bitmap_mask) == (reports and enabled)


def stock_images():
    variants = json.loads((ROOT / "tools" / "variants.json").read_text(encoding="utf-8"))
    for pn, layout in LAYOUTS.items():
        spec = variants.get(pn)
        if spec is None:
            stats = ROOT / "annotations" / "ports" / pn / "stats.json"
            spec = json.loads(stats.read_text(encoding="utf-8"))
        image = (ROOT / "roms" / f"{pn}.bin").read_bytes()
        assert len(image) == 0x40000 and hashlib.sha256(image).hexdigest() == spec["sha256"], pn
        yield pn, layout, image


def main():
    all_rows = {}
    for pn, layout, image in stock_images():
        rows = fault_rows(image, layout)
        all_rows[pn] = {row.pcode: row.attrs for row in rows}
        first = check_rows(image, layout, rows)
        first[RESULT:RESULT + 3] = bytes.fromhex("3A A3 5A")
        snapshots = []
        for retained in (False, True):
            snapshot = boot(image, layout, first, retained)
            check_after_boot(image, layout, rows, snapshot, retained)
            snapshots.append((snapshot, retained))
        check_clears(image, layout)
        eeprom_destinations = check_eeprom_table(image, layout)
        check_vss(image, layout, rows, snapshots)
        check_vss_phases(image, layout)
        check_transmission(image, layout, rows)
        enabled = sum(bool(row.attrs & 0x80) for row in rows)
        print(f"{pn}: {enabled}/22 enabled, two modeled reset paths with checksum publication, "
              f"110 direct qualification, 3 explicit-clear, 6 VSS and 5 transmission calls, "
              "256 VSS phases, "
              f"{eeprom_destinations} EEPROM restore destinations disjoint")

    ai, aj = all_rows["05269833AI"], all_rows["05269834AJ"]
    assert {p: (ai[p], aj[p]) for p in ai if ai[p] != aj[p]} == {
        "P0700": (0x03, 0xC3), "P0703": (0x03, 0xC3),
        "P1698": (0x03, 0xC3), "P1899": (0x03, 0xC3),
    }


if __name__ == "__main__":
    main()
