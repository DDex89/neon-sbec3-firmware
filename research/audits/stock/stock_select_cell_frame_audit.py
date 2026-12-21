#!/usr/bin/env python3
"""Test SelectCell3x3 locals with both stock calibration argument producers."""

from hashlib import sha256
from itertools import product
import json

from stock_ic1_knock_audit import (
    CANDIDATE, FOREGROUND_RESUME, IC1_DISPATCH, IC1_SIGNED_DIVISION_SITES, LAYOUTS, ROOT, Trace,
    decode, equates, ic1_cpu, run_ic1, supply_ic1_capture,
)


CELL_LAYOUTS = {
    "04887050": (0x0E91A, 0x0E91C, 0x0E980, 0, (
        (0x08654, 0x08688, 0x1470, "EventCellIndex"),
        (0x089DA, 0x08A06, 0x12D8, "O2CellIndex"),
    )),
    "05293013AC": (0x0EA1A, 0x0EA1E, None, 8, (
        (0x08674, 0x086A8, 0x1488, "EventCellIndex"),
        (0x08AC8, 0x08AF4, 0x12EF, "O2CellIndex"),
    )),
}
SEEDS = (0, 1, 2, 0xA5)


def check(pn, image):
    entry, local_base_insn, read_pc, extra, callers = CELL_LAYOUTS[pn]
    addresses = equates(pn)
    assert decode(image, local_base_insn).mn == "TSY"
    if read_pc is not None:
        ins = decode(image, read_pc)
        assert ins.mn == "LDAB" and ins.mode == "IND8, Y" and dict(ins.vals)["ff"] == 3
    trials = changed = inherited = 0
    for start, publication, rpm_table, index_name in callers:
        call = decode(image, publication - 6)
        assert call.mn == "JSR" and call.target() == entry
        index_address = addresses[index_name]
        rpm_values = tuple(int.from_bytes(image[rpm_table + n:rpm_table + n + 2], "big") for n in (0, 2))
        assert 0 < rpm_values[0] < rpm_values[1]
        for previous, rpm in product(range(9), rpm_values):
            results = []
            for seed in SEEDS:
                cpu = Trace(image)
                cpu.ram_byte(index_address, previous)
                cpu.ram_byte(addresses["Map"], 0)  # Both stock low thresholds exceed zero.
                cpu.ram_word(addresses["EngineRpm"], rpm)
                # Twelve caller argument bytes, four raw return bytes and
                # four local bytes. B also saves E,X,Y,K before the locals.
                locals_address = 0xF0000 + cpu.sp - 12 - 4 - extra - 4 + 2
                cpu.mem[locals_address:locals_address + 4] = bytes([seed]) * 4
                initial_sp = cpu.sp
                cpu.jump(start)
                recorded = None
                for _ in range(180):
                    pc = (cpu.pk << 16) | cpu.pc
                    if pc == read_pc:
                        assert cpu.reg20("Y") == locals_address
                        recorded = cpu.mem[locals_address + 3]
                        if previous < 3:
                            assert locals_address + 3 not in cpu.writes and recorded == seed
                            inherited += 1
                    cpu.step(pc)
                    if pc == local_base_insn:
                        assert cpu.reg20("Y") == locals_address
                    if pc == publication:
                        break
                else:
                    raise AssertionError((pn, index_name, previous, rpm, seed))
                assert cpu.sp == initial_sp
                result = cpu.ram_byte(index_address)
                assert result in range(9)
                assert CANDIDATE.isdisjoint(cpu.writes | cpu.reads)
                if read_pc is not None:
                    assert recorded is not None and locals_address + 3 in cpu.reads
                else:
                    assert locals_address in cpu.writes and locals_address + 1 in cpu.writes
                results.append(result)
                trials += 1
            varied = len(set(results)) > 1
            if read_pc is None or previous >= 3:
                assert not varied
            if read_pc is not None and previous < 3 and rpm == rpm_values[0]:
                assert results[0] != results[1]
            changed += varied
    if read_pc is not None:
        assert inherited == 48 and changed
    print(f"{pn}: {trials} caller-fed cell selections, {inherited} inherited-local reads, "
          f"{changed} input groups with a seed-dependent result", flush=True)


def observe_ic1_cells(pn, image):
    entry, _, read, _, _ = CELL_LAYOUTS[pn]
    eq, layout = equates(pn), LAYOUTS[pn]
    vector = int.from_bytes(image[0x82:0x84], "big")
    helpers = (layout.sample, None, layout.learn, None)
    called = 0
    inherited = []
    before_call = None

    def observe(cpu, pc):
        nonlocal called, before_call
        if pc == entry:
            called += 1
            before_call = cpu.b, len(cpu.stores)
        if pc == read:
            previous, first = before_call
            if previous < 3:
                address = cpu.reg20("Y") + 3
                assert all(address not in range(a, a + width) for a, width in cpu.stores[first:])
                inherited.append(cpu.mem[address])

    for cam, cylinder in ((0, 0), (0x20, 3)):
        cpu = ic1_cpu(image, layout, eq, FOREGROUND_RESUME[pn], cylinder, cam)
        for index in range(16):
            phase = index % 4
            supply_ic1_capture(cpu, eq, index)
            run_ic1(cpu, vector, layout, IC1_DISPATCH[phase], helpers[phase],
                    IC1_SIGNED_DIVISION_SITES[pn], before_step=observe)
    assert called == 8
    if read is not None:
        assert inherited
    print(f"{pn}: {called} cell calls in accepted IC1, "
          f"{len(inherited)} inherited-local reads with bytes {sorted(set(inherited))}", flush=True)


def main():
    variants = json.loads((ROOT / "tools" / "variants.json").read_text(encoding="utf-8"))
    for pn in CELL_LAYOUTS:
        image = (ROOT / "roms" / f"{pn}.bin").read_bytes()
        assert len(image) == 0x20000 and sha256(image).hexdigest() == variants[pn]["sha256"]
        check(pn, image)
        observe_ic1_cells(pn, image)


if __name__ == "__main__":
    main()
