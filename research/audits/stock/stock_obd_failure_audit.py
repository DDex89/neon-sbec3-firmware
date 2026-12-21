#!/usr/bin/env python3
"""Check stock OBD failure writes and pending faults with intact ROM descriptors."""

from collections import Counter, defaultdict
from dataclasses import dataclass
import hashlib
from itertools import product

from stock_freeze_frame_audit import A, B, C, CPU, RAM_BASE, ROMS, ROOT, SENTINEL, word
from cpu16 import decode


@dataclass(frozen=True)
class Layout:
    obd_process: int
    report: int
    table: int
    rows: int
    scratch: int
    charge_flags: int
    mil_count: int
    cam_flags: int
    trans_flags: int
    drive_valid: int | None
    selector_seed: tuple
    extra_writes: tuple
    age: int
    counters: int
    counter: int
    dispatch: int
    age_call: int


CONFIG = {
    A: Layout(
        0x1F982, 0x1BD48, 0x3505, 208, 0x01F0, 0x0414, 0x00E9,
        0x017B, 0x0110, None, ((0x00A3, 0x0F), (0x029B, 0xC8), (0x022D, 0x01)),
        (), 0x1BA1A, 0x0E66C, 0x010C, 0x0D13E, 0x0D170,
    ),
    B: Layout(
        0x1FA50, 0x1E68C, 0x3530, 208, 0x01F0, 0x042E, 0x0103,
        0x01B4, 0x0140, 0x0500,
        ((0x00A6, 0x20), (0x00AB, 0x0F), (0x02B5, 0x88), (0x0251, 0x81)),
        (0x070E,), 0x1E336, 0x0E76C, 0x013C, 0x0D27E, 0x0D2B0,
    ),
    C: Layout(
        0x1F0F2, 0x19EE4, 0x385F, 224, 0x00F0, 0x001C, 0x0120,
        0x0255, 0x0610, 0x02D6,
        ((0x00AD, 0x0F), (0x0330, 0x34), (0x0257, 0x80), (0x02BF, 0x81)),
        (), 0x19B34, 0x0A004, 0x0011, 0x07432, 0x07462,
    ),
}


class FaultTrace(CPU):
    def __init__(self, rom, config, freeze):
        super().__init__(rom, ram_size=0x800)
        self.config, self.capture = config, freeze.capture
        self.reports = []
        self.stack = set()
        self.captures = 0

    def push(self, value):
        address = self.sk << 16 | self.sp
        assert 0xF87C0 <= address < 0xF87FF
        self.stack.update((address, address + 1))
        super().push(value)

    def step(self, pc):
        cfg = self.config
        if pc == cfg.report:
            # ReportFault establishes YK=0 before reading the aligned row.
            index, remainder = divmod(self.iy - cfg.table, 10)
            assert remainder == 0 and 0 <= index < cfg.rows, hex(self.iy)
            self.reports.append(self.iy)
        if pc == self.capture:
            assert self.b < cfg.rows
            self.captures += 1
        super().step(pc)


def check_failure_writes(rom, freeze, cfg):
    stats = Counter()
    reported_ids = defaultdict(set)
    pending = freeze.current.stop - 4
    list_bytes = set(range(freeze.history.stop - 11, freeze.history.stop))
    scratch = {cfg.scratch + i for i in (0, 1, 2, 4, 5, 6, 7, 8, 9)}
    fixed = scratch | set(range(pending, pending + 4)) | list_bytes | {
        cfg.charge_flags, cfg.mil_count, cfg.cam_flags, freeze.diag,
        freeze.fault - 1, freeze.fault, freeze.lookup_result,
        *range(freeze.frame, freeze.frame + 14),
    }
    drive_states = (False,) if cfg.drive_valid is None else (False, True)
    gate_states = ((0, 0), (2, 0), (0x80, 0), (0, 0x10))

    for row, state, (diag, trans), valid, alternate in product(
        range(freeze.primary, freeze.primary + 260, 20),
        (0xC8, 0xC9, 0xD8, 0xD9, 0xE8, 0xE9, 0xF8, 0xF9),
        gate_states, drive_states, (False, True),
    ):
        row_address = 0x10000 + row
        primary = word(rom, row_address + 2)
        secondary = word(rom, 0x10000 + word(rom, row_address + 16) + 6)
        first_report = None
        for pending_state in ("empty", "threshold", "current", "occupied"):
            if pending_state != "empty" and first_report is None:
                break
            cpu = FaultTrace(rom, cfg, freeze)
            for offset in freeze.watched:
                cpu.ram_byte(offset, SENTINEL)
            cpu.xk, cpu.ix = 1, row
            cpu.yk, cpu.iy = 0xF, 0x8000 + primary
            cpu.ram_byte(primary, state)
            cpu.ram_byte(freeze.diag, diag)
            cpu.ram_byte(cfg.trans_flags, trans)
            if valid:
                cpu.ram_byte(cfg.drive_valid, 0x80)
            if alternate:
                for offset, value in cfg.selector_seed:
                    cpu.ram_byte(offset, value)

            if first_report is not None:
                fault, threshold, _, _, mask, offset = rom[first_report:first_report + 6]
                if pending_state == "threshold":
                    cpu.ram_byte(pending, fault)
                    cpu.ram_byte(pending + 2, max(0, threshold - 1))
                elif pending_state == "current":
                    cpu.ram_byte(freeze.current.start + offset, mask)
                elif pending_state == "occupied":
                    other = [i for i in (1, 2, 3) if i != fault][:2]
                    cpu.mem[RAM_BASE + pending:RAM_BASE + pending + 2] = bytes(other)
                    cpu.ram_word(pending + 2, 0x0101)

            cpu.call(cfg.obd_process, max_steps=2500)
            if pending_state == "empty" and cpu.reports:
                first_report = cpu.reports[0]

            # Limit history/current writes to byte offsets of the actual fault
            # table rows. The secondary status offset comes from the OBD row.
            offsets = {rom[address + 5] for address in cpu.reports}
            allowed = fixed | {primary, secondary}
            if freeze is B and row == 0xF056:
                allowed.update(cfg.extra_writes)
            for start in (freeze.history.start, freeze.current.start):
                allowed.update(start + offset for offset in offsets)
            writes = {address - RAM_BASE for address in cpu.writes - cpu.stack}
            case = (hex(row), hex(state), diag, trans, valid, alternate, pending_state)
            assert writes <= allowed, (case, [hex(x) for x in writes - allowed])
            if 0x070E in writes:
                assert cpu.ram_byte(0x070E) == 0x80, case
            assert not writes.intersection(freeze.watched), case
            assert all(cpu.ram_byte(offset) == SENTINEL for offset in freeze.watched), case
            assert (cpu.sp, cpu.xk, cpu.ix) == (0x87FE, 1, row), case
            reported_ids[row].update(rom[address] for address in cpu.reports)
            stats["cases"] += 1
            stats["report_calls"] += len(cpu.reports)
            stats["capture_calls"] += cpu.captures
            stats["multi_report"] += len(cpu.reports) > 1
            stats["secondary_writes"] += secondary in writes
            stats["history_writes"] += any(freeze.history.start + x in writes for x in offsets)
            stats["row_f056_marker"] += 0x070E in writes

    for key in ("report_calls", "capture_calls", "multi_report", "secondary_writes", "history_writes"):
        assert stats[key] > 0, (cfg, stats)
    assert bool(stats["row_f056_marker"]) == (freeze is B)
    return stats, reported_ids


def check_pending_age(rom, freeze, cfg):
    base = freeze.current.stop - 4
    cpu = CPU(rom, ram_size=0x800)
    cases = 0
    for index in range(cfg.rows):
        threshold = rom[cfg.table + index * 10 + 1]
        for age in {0, 1, max(1, threshold - 1), threshold, 0xFF}:
            cpu.reset_regs()
            cpu.mem[RAM_BASE + base:RAM_BASE + base + 6] = bytes((1, 2, 1, 2, index, age))
            cpu.call(cfg.age, max_steps=100)
            expected = (index, age)
            if age and ((age + 1) & 0xFF) > threshold:
                expected = (0, 0)
            elif age not in (0, 0xFF):
                expected = (index, age + 1)
            assert tuple(cpu.mem[RAM_BASE + base:RAM_BASE + base + 6]) == (0, 2, 0, 1, *expected)
            writes = {addr - RAM_BASE for addr in cpu.writes if addr < 0xF8700}
            assert writes <= set(range(base, base + 6))
            assert cpu.sp == 0x87FE
            cases += 1
    return cases


def check_pending_dispatch(rom, cfg):
    """Combine the real counter routine and age dispatch, skipping sibling services."""
    cpu = CPU(rom, ram_size=0x800)
    call = decode(rom, cfg.age_call)
    assert call.mn == "JSR" and call.target() == cfg.age
    selected = []
    for expected in (*range(1, 256), 0):
        cpu.reset_regs()
        cpu.call(cfg.counters, max_steps=100)
        assert cpu.ram_byte(cfg.counter) == expected
        cpu.jump(cfg.dispatch)
        sibling_calls = 0
        for _ in range(20):
            pc = (cpu.pk << 16) | cpu.pc
            if pc == cfg.age_call:
                assert sibling_calls == 2
                selected.append(expected)
                break
            if not cfg.dispatch <= pc < cfg.age_call:
                assert sibling_calls == 0
                break
            instruction = decode(rom, pc)
            if instruction.mn == "JSR":
                sibling_calls += 1
                cpu.jump(pc + instruction.size)
            else:
                cpu.step(pc)
        else:
            raise AssertionError(hex(cfg.dispatch))
    assert selected == [0x80]


def check_family_c(left, right):
    for start, stop in ((0x1EE60, 0x1F282), (0x1F474, 0x1F6D4)):
        assert left[start:stop] == right[start:stop]
    cfg = CONFIG[C]
    stop = cfg.table + cfg.rows * 10
    different = {address for address in range(cfg.table, stop) if left[address] != right[address]}
    expected = {0x02: (0x03, 0xC3), 0x71: (0xCB, 0x0B), 0x91: (0x03, 0xC3),
                0xA0: (0xCB, 0x0B), 0xA1: (0xCB, 0x0B), 0xB8: (0x03, 0x0B),
                0xBB: (0xC3, 0x03)}
    assert different == {cfg.table + index * 10 + 3 for index in expected}
    for index, values in expected.items():
        address = cfg.table + index * 10 + 3
        assert (left[address], right[address]) == values


def check_evap_rows(rom, performance_rom):
    cfg = CONFIG[C]
    cases = [(0xEEB0, ldp, purge, (0xBB if ldp else 0x71 if purge else None))
             for ldp, purge in product((0, 0x10), (0, 0x80))]
    cases += [(0xEED8, small | large | switch, 0,
               (0xA0 if small else 0xA1 if large else None))
              for small, large, switch in product((0, 0x20), (0, 0x40), (0, 0x04))]
    for row, ldp, purge, enabled_id in cases:
        expected = enabled_id if performance_rom else None
        cpu = FaultTrace(rom, cfg, C)
        status = word(rom, 0x10000 + row + 2)
        cpu.xk, cpu.ix = 1, row
        cpu.yk, cpu.iy = 0xF, 0x8000 + status
        cpu.ram_byte(status, 0xD9)
        cpu.ram_byte(cfg.drive_valid, 0x80)
        cpu.ram_byte(0x0330, ldp)
        cpu.ram_byte(0x0257, purge)
        for offset in C.watched:
            cpu.ram_byte(offset, SENTINEL)
        cpu.call(cfg.obd_process, max_steps=2500)
        assert cpu.sp == 0x87FE
        assert all(cpu.ram_byte(offset) == SENTINEL and RAM_BASE + offset not in cpu.writes
                   for offset in C.watched)
        expected_rows = [] if expected is None else [cfg.table + expected * 10]
        assert cpu.reports == expected_rows, (hex(row), ldp, purge, cpu.reports, expected_rows)
        written = cpu.writes & {RAM_BASE + i for i in range(C.history.start, C.history.start + 28)}
        if expected is None:
            assert not written
        else:
            address = expected_rows[0]
            offset, mask = rom[address + 5], rom[address + 4]
            assert written == {RAM_BASE + C.history.start + offset}
            assert cpu.ram_byte(C.history.start + offset) == mask
    assert len(cases) == 12


def main():
    family_c = []
    for pn, (freeze, sha256) in ROMS.items():
        rom = (ROOT / "roms" / f"{pn}.bin").read_bytes()
        assert len(rom) == 0x20000 and hashlib.sha256(rom).hexdigest() == sha256, pn
        cfg = CONFIG[freeze]
        failure, reported_ids = check_failure_writes(rom, freeze, cfg)
        age = check_pending_age(rom, freeze, cfg)
        check_pending_dispatch(rom, cfg)
        print(f"{pn}: {dict(failure)}; {age} pending-age and 256 phase cases")
        if freeze is C:
            family_c.append((rom, reported_ids))

    (left, left_ids), (right, right_ids) = family_c
    check_family_c(left, right)
    differences = {row: (left_ids[row], right_ids[row])
                   for row in left_ids.keys() | right_ids.keys() if left_ids[row] != right_ids[row]}
    assert differences == {0xEEB0: ({0xBB}, set()), 0xEED8: ({0xA0}, set())}
    check_evap_rows(left, performance_rom=True)
    check_evap_rows(right, performance_rom=False)
    print("Family C: seven fault attribute byte differences and 24 EVAP selector cases passed.")


if __name__ == "__main__":
    main()
