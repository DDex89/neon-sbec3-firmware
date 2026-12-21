"""Observe native RPM-call purge storage masks on exact A/B ROMs."""

from hashlib import sha256
from itertools import product
import json

from stock_ic1_knock_audit import RAM_BASE, ROOT, Trace, decode, equates
from stock_purge_ram_domain_audit import LAYOUT
from analyse import Analysis


FAMILIES = {
    "04887050": ("04887050", 0x11D54, 0x11FAE, 0x51D4),
    "04887051": ("04887050", 0x11D54, 0x11FAE, 0x51D4),
    "05293013AC": ("05293013AC", 0x11C72, 0x11ECC, 0x51E0),
    "05293014AC": ("05293013AC", 0x11C72, 0x11ECC, 0x51E0),
}
RESET_CALLS = {
    "04887050": (0x0CFB8, 0x0D034, 0x10A),
    "05293013AC": (0x0D0F8, 0x0D174, 0x13A),
}
PIT_GUARDS = {
    # The stock period comparison and the independent RPM latch update.
    "04887050": (0x1E0F4, 0x12338),
    "05293013AC": (0x1802C, 0x1225C),
}
STARTUP_READS = {
    0xFF70E: 0x80,  # ADC complete
    0xFFC1F: 0x80,  # QSPI complete
    0xFF90B: 0x01,  # TCNT away from zero
}


class Probe(Trace):
    def op_LDED(self, ins, _fields, _nxt):
        """Use the local fixture semantics in stock_obd_reset_retention_audit."""
        assert ins.mode == "EXT"
        address = self.ea(ins)
        assert address + 3 < self.rom_size
        # CPU16RM 5.2.1: E, then D. The CCR is unchanged.
        self.e, self.d = self.rw(address), self.rw(address + 2)


class StartupProbe(Probe):
    def rb(self, address):
        value = super().rb(address)
        return STARTUP_READS.get(address, value)


def ip(cpu):
    return (cpu.ccr() >> 5) & 7


def walk(cpu, graph, call, rpm, purge_call, purge_entry, maxpc, crank_flags):
    cpu.jump(call)
    sp = cpu.sp
    events = {}
    crank_at_save = set()
    for _ in range(2400):
        pc = cpu.pk << 16 | cpu.pc
        if pc == call + 4:
            assert cpu.sp == sp and cpu.reg20("Z") == RAM_BASE
            return events, crank_at_save
        if pc == maxpc:
            crank_at_save.add(cpu.ram_byte(crank_flags))
        if pc in (rpm, purge_call, purge_entry, maxpc, maxpc + 4, maxpc + 6,
                  maxpc + 8, maxpc + 10, maxpc + 12, maxpc + 16):
            events.setdefault(pc, set()).add(ip(cpu))
        op = graph.insn[pc]
        assert decode(cpu.mem, pc).raw == op.raw
        cpu.step(pc)
    raise AssertionError(("step limit", hex(pc)))


def check_reset(image, pn, primary, eq):
    """Run both checksum outcomes from the reset vector to the native IPL clear."""
    call, unmask, retained_end = RESET_CALLS[primary]
    reset = int.from_bytes(image[2:4], "big")
    purge, maxpc, _, _, _, rich, _, _, _ = LAYOUT[pn]
    assert decode(image, call).target() == purge
    clear = decode(image, unmask)
    assert clear.mn == "ANDP" and dict(clear.vals) == {"jjkk": 0xFF1F}
    for warm in (False, True):
        cpu = StartupProbe(image)
        cpu.ram_byte(rich, 0x38)
        checksum = sum(cpu.mem[RAM_BASE + 8:RAM_BASE + retained_end])
        cpu.ram_word(eq["ResetCheckWord"], checksum if warm else checksum ^ 0x0100)
        cpu.jump(reset)
        visited = set()
        for _ in range(70000):
            pc = cpu.pk << 16 | cpu.pc
            if pc == unmask + clear.size:
                break
            assert pc == reset or ip(cpu) == 7, (pn, pc)
            visited.add(pc)
            cpu.step(pc)
        else:
            raise AssertionError((pn, "startup IPL clear not reached", pc))
        assert {call, purge, call + 4, unmask} <= visited
        assert ip(cpu) == 0 and cpu.sp == 0x87FE and cpu.reg20("Z") == RAM_BASE
        assert not cpu.ram_byte(rich) & 0x38
        live = visited.intersection(maxpc + offset for offset in (4, 6, 8, 10, 12))
        expected = {maxpc + offset for offset in (4, 6, 8, 12)} if warm else set()
        assert live == expected, (pn, warm, live)
    print(f"{pn}: cold/warm Reset through purge at IPL7, then IPL clear at ${unmask:05X}", flush=True)


def check_pit_guards(image, primary, eq):
    """Check the period and latch guards in isolation."""
    period_check, timer = PIT_GUARDS[primary]
    load = decode(image, period_check)
    compare = decode(image, load.addr + load.size)
    branch = decode(image, compare.addr + compare.size)
    assert load.mn == "LDAB" and load.mode == "IND16, Z"
    assert dict(load.vals) == {"gggg": eq["RefPeriod"]}
    assert compare.mn == "CMPB" and dict(compare.vals) == {"ii": 0x30}
    assert branch.mn == "LBLS"
    cpu = Probe(image)
    for high, low in product(range(256), (0, 255)):
        cpu.ram_word(eq["RefPeriod"], high << 8 | low)
        cpu.jump(load.addr)
        for ins in (load, compare, branch):
            assert cpu.pk << 16 | cpu.pc == ins.addr
            cpu.step(ins.addr)
        expected = branch.target() if high <= 0x30 else branch.addr + branch.size
        assert cpu.pk << 16 | cpu.pc == expected

    for flags, rpm in product(range(256), (0, 0x18FF, 0x1900, 0xFFFF)):
        cpu.reset_regs()
        cpu.ram_byte(eq["CrankFlags2"], flags)
        cpu.ram_word(eq["EngineRpm"], rpm)
        cpu.ram_word(eq["HighRpmTimer"], 0x0020)
        cpu.call(timer, max_steps=30)
        expected_flags, expected_timer = flags, 0x0020
        if flags & 0xC0 == 0x80:
            if rpm < 0x1900:
                expected_flags |= 0x02
                expected_timer += 1
            else:
                expected_flags = (flags | 0x40) & ~0x02
                expected_timer *= 0x12
        assert cpu.sp == 0x87FE
        assert cpu.ram_byte(eq["CrankFlags2"]) == expected_flags, (flags, rpm)
        assert cpu.ram_word(eq["HighRpmTimer"]) == expected_timer, (flags, rpm)
    print("512 isolated period comparisons and 1024 RPM latch cases passed", flush=True)


def check(pn, primary, rpm, purge_call, limit_at):
    image = (ROOT / "roms" / (pn + ".bin")).read_bytes()
    metadata = ROOT / "annotations" / "ports" / pn / "stats.json"
    assert len(image) == 0x20000
    assert sha256(image).hexdigest() == json.loads(metadata.read_text(encoding="utf-8"))["sha256"]
    graph = Analysis(image).run()
    assert not graph.problems and not graph.indirect
    (call,) = [i.addr for i in graph.insn.values() if i.mn == "JSR" and i.target() == rpm]
    eq = equates(primary)
    purge_entry, maxpc, end, first, second, flags, ect, _, _ = LAYOUT[pn]
    limit = int.from_bytes(image[limit_at:limit_at + 2], "big")
    assert limit == 0x000E
    assert graph.insn[purge_call].target() == purge_entry
    print(f"{pn}: MainLoop's RPM call ${call:05X}; RefPeriod lower limit ${limit:04X}", flush=True)
    periods = (0, limit, limit + 1, 0x0100, 0x1FFF, 0x2000, 0x30FF, 0x3100, 0x7EFF, 0x7F00, 0xFFFF)
    scenarios = tuple(product((0, 7), periods,
                              (0x00, 0x10), (0, 0x38), (False, True)))
    grouped = {}
    for entry_ip, period, control, rich, store in scenarios:
        c = Probe(image)
        c.set_ccr(entry_ip << 5)
        # The high and low words share the middle byte of the capture period.
        assert eq["RefPeriodLow"] == eq["RefPeriod"] + 1
        c.ram_word(eq["RefPeriod"], period)
        c.ram_byte(eq["RefPeriodLow"] + 1, 0x80)
        c.ram_byte(eq["ControlFlags943"], control)
        c.ram_byte(eq["CrankFlags2"], 0xC2)
        c.ram_byte(flags, rich)
        c.ram_byte(ect, 0x40)
        for table in (first, second):
            c.mem[0xF0000 + table:0xF0000 + table + 0x11] = bytes(
                [0x28 if store else 0x40] * 0x0D
                + [0x28 if store else 0x40, 0x38, 0x38, 0x38]
            )
        events, crank_at_save = walk(c, graph, call, rpm, purge_call, purge_entry, maxpc, eq["CrankFlags2"])
        assert events[rpm] == {entry_ip}
        expect_ip = 0 if limit < period < 0x7F00 else 7
        if control:
            assert events[purge_call] == {expect_ip}, (pn, entry_ip, period, control, rich, store, events)
            assert events[purge_entry] == {expect_ip}, (pn, entry_ip, period, control, rich, store, events)
        else:
            assert purge_call not in events and purge_entry not in events
        if rich and control:
            assert events[maxpc] == {expect_ip}
            assert all(v == {expect_ip} for k, v in events.items() if maxpc <= k < end)
            grouped.setdefault((period, store), set()).update(events[maxpc])
            assert (maxpc + 10 in events) == store
            assert crank_at_save == {0 if period >= 0x2000 else 0xC2}, (pn, period, crank_at_save)
        else:
            assert maxpc not in events and not crank_at_save
    print(f"{len(scenarios)} traces; observed IPL at save "
          + ", ".join(f"{period:04X}/{int(store)}={next(iter(s))}"
                      for (period, store), s in sorted(grouped.items())), flush=True)
    check_reset(image, pn, primary, eq)
    check_pit_guards(image, primary, eq)


def main():
    for pn, parameters in FAMILIES.items():
        check(pn, *parameters)


if __name__ == "__main__":
    main()
