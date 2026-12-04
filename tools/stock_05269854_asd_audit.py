"""Audit 05269854 ASD commands, feedback gates and key-off after crank loss."""

from argparse import ArgumentParser
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from stock_05269854_shutdown_audit import (
    DEFAULT_PROFILE, ENTRY, FSYS, KEY_INPUT, MAIN, PN, PROFILE_SHA256, RETURN, SHA256,
    ShutdownBench, Timeline, edges_from_profile, finish,
)


CONTROL, CHECK, REPORT = 0x15200, 0x1AB10, 0x1BD48
RELAY_STATUS_ROW = 0x36BD
SPE_START, SPCR1, SPCR2, TR0 = 0x13E68, 0xFFC1A, 0xFFC1C, 0xFFD20
RELAY_FLAGS, RELAY_MASK = 0x47E, 0x18
COOLANT, BATTERY, RUNTIME, HALF_WRAPS, REF_PERIOD = 0x333, 0x317, 0x10B, 0x362, 0x363
START_LATCH, ENGINE_FLAGS, SYNC_FLAGS = 0x10F, 0x588, 0x3A1


class ReferenceBoundary(Exception):
    """A requested pre-instruction key-off boundary has been reached."""


class RelayBench(ShutdownBench):
    def __init__(self, image, profile, cycles):
        timeline = Timeline([(0, 800), (720 * max(cycles, 1), 800)], FSYS)
        pins, edges = edges_from_profile(profile, 1, 1, 0, timeline, 0, max(cycles, 1))
        delay = FSYS * 9 // 10
        edges = [(clock + delay, pin, level, angle) for clock, pin, level, angle in edges] if cycles else []
        super().__init__(image, timeline, pins, edges)
        self.feedback = None
        self.feedback_reports = 0
        self.relay_writes = []
        self.transmitted = []
        self.first_rekey_frame = None
        self.shutdown_words = []
        self.key_ref = []
        self.key_off_returns = 0
        self.stop_at_ref = None
        self.last_edge = None
        self.ram_word(6, 1)
        assert self.boot(FSYS // 2) == MAIN and self.marker == [0x4AB6]
        if self.edges:
            self.last_edge = max(t for t, pin, _, _ in self.edges if pin == "crank")

    def rb(self, address):
        value = super().rb(address)
        if address == KEY_INPUT and self.feedback is not None:
            return (value & ~4) | (4 if self.feedback else 0)
        return value

    def wb(self, address, value):
        if address == 0xF8000 + RELAY_FLAGS and (self.mem[address] ^ value) & RELAY_MASK:
            self.relay_writes.append((self.clk, self.current_pc, value & RELAY_MASK,
                                      self.ram_word(RUNTIME), self.ram_byte(HALF_WRAPS)))
        super().wb(address, value)
        if address == TR0 + 1 and self.shutdown_started and len(self.marker) == 1:
            self.shutdown_words.append(self.rw(TR0))
        if address == SPCR1 and value & 0x80 and self.current_pc == SPE_START and not self.rw(SPCR2):
            word = self.rw(TR0)
            bits = (word >> 8) & RELAY_MASK
            if len(self.marker) == 2 and self.first_rekey_frame is None:
                self.first_rekey_frame = (self.clk, word)
            if not self.transmitted or bits != self.transmitted[-1][1]:
                self.transmitted.append((self.clk, bits, word))

    def step(self, pc):
        if pc == ENTRY:
            reference = self.ram_byte(REF_PERIOD)
            if reference == self.stop_at_ref:
                self.stop_at_ref = None
                raise ReferenceBoundary
            if self.off:
                self.key_ref.append(reference)
        elif pc == REPORT and self.iy == RELAY_STATUS_ROW:
            self.feedback_reports += 1
        elif pc == RETURN and self.off and not self.shutdown_started:
            self.key_off_returns += 1
        super().step(pc)


def called(cpu, pc):
    sp = cpu.sp
    cpu.call(pc)
    assert cpu.sp == sp


def check_thresholds(image, profile):
    cpu = RelayBench(image, profile, cycles=0)
    cases = [
        # coolant count, battery count, running latch, foreground passes, half-wrap count
        (0x8F, 0xB2, False, 58, 24),
        (0x8E, 0xB2, False, 118, 24),
        (0x8F, 0xB1, False, 58, 24),
        (0x8E, 0xB1, False, 118, 69),
        (0x8F, 0xB2, True, 58, 16),
        (0x8E, 0xB2, True, 118, 16),
        (0x8E, 0xB1, True, 118, 24),
    ]
    for coolant, battery, running, foreground, half_wraps in cases:
        cpu.ram_byte(COOLANT, coolant)
        cpu.ram_byte(BATTERY, battery)
        cpu.ram_byte(ENGINE_FLAGS, 0)
        cpu.ram_byte(START_LATCH, 0x20 if running else 0)
        cpu.ram_byte(0x472, 0)
        cpu.ram_byte(0x477, 0)
        for passes, references, off in [
            (foreground - 1, half_wraps, False),
            (foreground, half_wraps - 1, False),
            (foreground, half_wraps, True),
            (foreground + 1, half_wraps + 1, True),
        ]:
            cpu.ram_word(RUNTIME, passes)
            cpu.ram_byte(HALF_WRAPS, references)
            # Preload the relay pair opposite the expected result to observe either update.
            cpu.ram_byte(RELAY_FLAGS, 0 if off else RELAY_MASK)
            called(cpu, CONTROL)
            assert cpu.ram_byte(RELAY_FLAGS) & RELAY_MASK == (RELAY_MASK if off else 0)
    print("28 native ASD threshold cases passed", flush=True)


def check_feedback(image, profile):
    cpu = RelayBench(image, profile, cycles=0)
    count = cpu.feedback_reports
    for engine, test_enabled, command_off, feedback, report in [
        (False, False, False, False, True),
        (False, False, False, True, False),
        (False, False, True, False, False),
        (False, False, True, True, True),
        (True, False, False, False, False),
        (True, True, False, False, True),
        (True, True, False, True, False),
    ]:
        cpu.ram_byte(0x394, 0)
        cpu.ram_byte(BATTERY, 0x82)
        cpu.ram_byte(ENGINE_FLAGS, 0x80 if engine else 0)
        cpu.ram_byte(0x414, 0x20 if test_enabled else 0)
        cpu.ram_byte(0x34E, 0)
        cpu.ram_byte(RELAY_FLAGS, 0x10 if command_off else 0)
        cpu.feedback = feedback
        called(cpu, CHECK)
        count += int(report)
        assert cpu.feedback_reports == count
    cpu.ram_byte(BATTERY, 0x81)
    cpu.feedback = False
    called(cpu, CHECK)
    assert cpu.feedback_reports == count
    print("8 native ASD feedback controls passed", flush=True)


def wait_for_reference(cpu, ref):
    cpu.stop_at_ref = ref
    try:
        cpu.run(cpu.clk + FSYS // 2)
    except ReferenceBoundary:
        return
    raise AssertionError(("missing natural RefPeriod", ref, cpu.ram_byte(REF_PERIOD)))


def check_key_off(cpu, expected_calls):
    first = cpu.ram_byte(REF_PERIOD)
    cpu.scenario, cpu.off = "early", True
    finish(cpu, retain_baro=True)
    assert cpu.counts["main calls"] == expected_calls and cpu.key_ref[0] == first
    assert cpu.key_off_returns == expected_calls - 1
    assert cpu.shutdown_words == [0xFFFF] and not cpu.counts["ADC polls"]
    print(f"Post-crank key-off: RefPeriod high {first} -> {cpu.key_ref[-1]}, "
          f"{expected_calls} calls and native FFFF output word", flush=True)


def check_timeline(image, profile):
    cpu = RelayBench(image, profile, cycles=4)
    assert not cpu.run(cpu.last_edge + FSYS // 100)
    assert sum(vector == 0x41 for vector, _, _ in cpu.isr_log) == 64
    assert cpu.ram_byte(SYNC_FLAGS) & 0x80 and cpu.ram_byte(ENGINE_FLAGS) & 0x80
    assert cpu.ram_word(0x306) > 0 and not cpu.ram_byte(RELAY_FLAGS) & RELAY_MASK
    assert [bits for _, bits, _ in cpu.transmitted] == [RELAY_MASK, 0]
    assert any(0x05108 <= pc < 0x0516C and bits == 0 for _, pc, bits, _, _ in cpu.relay_writes)

    wait_for_reference(cpu, 3)
    assert not cpu.ram_byte(RELAY_FLAGS) & RELAY_MASK
    longer = deepcopy(cpu)
    wait_for_reference(cpu, 4)
    assert not cpu.ram_byte(RELAY_FLAGS) & RELAY_MASK
    shorter = deepcopy(cpu)
    check_key_off(shorter, 8)
    check_key_off(longer, 20)
    assert longer.key_ref[-1] >= 4

    assert not cpu.run(cpu.last_edge + FSYS)
    assert cpu.ram_byte(RELAY_FLAGS) & RELAY_MASK == RELAY_MASK
    tail = cpu.transmitted[-1]
    assert tail[1] == RELAY_MASK and tail[0] > cpu.last_edge
    assert [bits for _, bits, _ in cpu.transmitted] == [RELAY_MASK, 0, RELAY_MASK]
    assert cpu.relay_writes[-1][4] == 24
    assert not cpu.div_overflows
    print(f"Warm timeline: transmitted {cpu.transmitted}, RAM {cpu.relay_writes}, "
          f"last crank edge clock {cpu.last_edge}", flush=True)

    assert shorter.first_rekey_frame is not None and shorter.first_rekey_frame[1] == 0xE7FF
    assert not shorter.run(shorter.clk + FSYS * 9 // 10)
    assert shorter.transmitted[-1][1] == RELAY_MASK
    assert shorter.relay_writes[-1][3] == 58, shorter.relay_writes
    print(f"Warm rekey prime frame {shorter.first_rekey_frame}, "
          f"relay shut-off {shorter.relay_writes[-1]}", flush=True)


def check_cold_no_crank(image, profile):
    cpu = RelayBench(image, profile, cycles=0)
    assert cpu.ram_byte(0x472) == 0x0A
    assert not cpu.run(cpu.t0 + FSYS * 3 // 2)
    assert not any(vector == 0x41 for vector, _, _ in cpu.isr_log)
    assert cpu.ram_byte(0x472) == 0x0A and cpu.ram_word(RUNTIME) >= 118
    assert cpu.transmitted == [(cpu.transmitted[0][0], RELAY_MASK, 0xFFFF)]
    print(f"Cold no-crank: transmitted {cpu.transmitted}, no prime", flush=True)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("direct", "warm", "cold"))
    args = parser.parse_args()
    image = (Path(__file__).resolve().parents[1] / "build" / f"{PN}.bin").read_bytes()
    raw = Path(DEFAULT_PROFILE).read_bytes()
    assert sha256(image).hexdigest() == SHA256 and sha256(raw).hexdigest() == PROFILE_SHA256
    assert image[0x51D6:0x51DD] == bytes((0, 58, 0, 118, 16, 24, 69))
    profile = json.loads(raw)
    if args.mode == "direct":
        check_thresholds(image, profile)
        check_feedback(image, profile)
    elif args.mode == "warm":
        check_timeline(image, profile)
    else:
        check_cold_no_crank(image, profile)


if __name__ == "__main__":
    main()
