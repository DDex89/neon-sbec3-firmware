"""Run exact P05269854 RESET, foreground key-off and software rekey locally."""

from argparse import ArgumentParser
from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from crank_cam_fixture import Bench, DEFAULT_PROFILE, Timeline, edges_from_profile, labels


PN = "05269854"
SHA256 = "aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38"
# Exact byte identities of the same pinned JSON in the two checkout EOL forms.
PROFILE_SHA256 = frozenset((
    "fdb95a64bf9d476a5570b9234d0b7c9447ea5c4f5f608e997985487537f8556d",  # CRLF, historical checkout
    "86fc21fc7cf67406366552f23c18ba0fdd943200b98f192d51243c883f4012c5",  # LF, repository blob
))
FSYS = 16_000_000                 # SYNCR $7F80 = 512 x a 31.25 kHz reference (docs/en/architecture.md)
RESET, MAIN = 0x0C760, 0x0D0AE
ENTRY, QUALIFIED, RETURN = 0x0D328, 0x0D358, 0x0D534
QUIESCE, HOLD_POLL, ADC_POLL, ADC_END = 0x0D3A2, 0x0E726, 0x0D40C, 0x0D432
KEY_POLL, REKEY_POLL = 0x0D50C, 0x0D518
KEY_INPUT, PORTC, SWSR = 0xF8800, 0xFFA41, 0xFFA27
ADC_COMPLETE, ADC_RESULT = 0xFF70F, 0xFF711
NV_START, NV_END = 0xF8008, 0xF810A
OUTPUTS = (0xF8856, 0xF8858, 0xF885A, 0xF885C, 0xF885E, 0xF8860)
CHECKSUM_STORES = (0x0D4FE, 0x0D52E)


class ShutdownBench(Bench):
    def __init__(self, image, timeline, pins, edges):
        super().__init__(image, labels(PN), pins, edges, timeline, 0, {}, FSYS)
        self.div_policy = "halt"
        self.off = False
        self.scenario = ""
        self.counts = Counter()
        self.events_at = {}
        self.marker = []
        self.reset_baro = []
        self.rekey_map_code = None
        self.sampling_startup_map = False
        self.checksums = []
        self.adc_ready = True
        self.adc_code = image[0x3DA9]
        self.stall_limit = None
        self.shutdown_started = False
        self.watchdog_writes = 0
        self.current_pc = None

    def rb(self, address):
        value = super().rb(address)
        if address == KEY_INPUT:
            return (value & ~8) | (8 if self.off else 0)
        if self.current_pc == ADC_POLL and address == ADC_COMPLETE:
            return (value & ~1) | int(self.adc_ready)
        if address == ADC_RESULT:
            if self.current_pc == 0x0D412:
                return self.adc_code
            if self.sampling_startup_map and self.rekey_map_code is not None:
                return self.rekey_map_code
        return value

    def wb(self, address, value):
        super().wb(address, value)
        if address == SWSR:
            self.watchdog_writes += 1

    def step(self, pc):
        self.current_pc = pc
        if pc == ENTRY and self.scenario:
            self.counts["main calls"] += 1
            if self.scenario == "cancel" and self.counts["main calls"] == 4:
                self.off = False
        elif pc == QUALIFIED:
            self.shutdown_started = True
            self.counts["qualified"] += 1
        elif pc == RETURN and self.scenario:
            self.counts["subroutine returns"] += 1
        elif pc == QUIESCE:
            self.events_at["timer control operands"] = self.d
        elif pc == HOLD_POLL and self.shutdown_started:
            self.counts["hold polls"] += 1
            if self.scenario == "early" and self.counts["hold polls"] == 3:
                self.off = False
        elif pc == ADC_POLL and self.shutdown_started:
            self.counts["ADC polls"] += 1
        elif pc == ADC_END and self.shutdown_started:
            self.events_at["ADC result"] = self.ram_byte(8)
        elif pc == 0x0D436 and self.shutdown_started:
            self.events_at["after hold"] = self.ram_byte(8)
        elif pc == 0x0D504 and self.shutdown_started:
            self.events_at["cleared outputs"] = tuple(self.rw(address) for address in OUTPUTS)
        elif pc == KEY_POLL:
            self.counts["key wait"] += 1
            if self.scenario == "full" and self.counts["key wait"] == 4:
                self.off = False
        elif pc == REKEY_POLL:
            self.counts["rekey polls"] += 1
        elif pc == 0x0C7C0:
            self.marker.append(self.iy)
        elif pc == 0x0CB74:
            self.sampling_startup_map = True
        elif pc == 0x0CB9A:
            self.sampling_startup_map = False
            self.reset_baro.append((self.ram_byte(8), self.ram_byte(0x0D), self.ram_byte(0x33F)))
        elif pc in (0x13ED4, 0x14136, 0x14188) and self.shutdown_started:
            self.counts[f"{pc:05X}"] += 1
        super().step(pc)
        if pc in CHECKSUM_STORES:
            saved = self.ram_word(6)
            assert saved == (sum(self.mem[NV_START:NV_END]) & 0xFFFF)
            self.checksums.append((pc, saved, self.ram_byte(8)))
        if pc == ADC_POLL and self.stall_limit == self.counts["ADC polls"]:
            raise AdcPollLimit


class AdcPollLimit(Exception):
    """Stop the observation only; the modeled controller remains in the ADC poll."""


def cold_reset(image, profile, cycles):
    timeline = Timeline([(0, 800), (720 * max(cycles, 1), 800)], FSYS)
    pins, edges = edges_from_profile(profile, 1, 1, 0, timeline, 0, max(cycles, 1))
    if not cycles:
        edges = []
    cpu = ShutdownBench(image, timeline, pins, edges)
    cpu.ram_word(6, 1)
    assert cpu.boot(FSYS // 2) == MAIN
    assert cpu.marker == [0x4AB6]
    return cpu


def boot(image, profile):
    cpu = cold_reset(image, profile, 3)
    timeline = cpu.timeline
    assert cpu.run(cpu.t0 + int(timeline.clk(2160)) + FSYS // 20, stop_pc=None) is False
    assert sum(vector == 0x41 for vector, _, _ in cpu.isr_log) == 48
    assert not cpu.div_overflows
    return cpu


def finish(cpu, retain_baro=False):
    assert cpu.run(cpu.clk + 10 * FSYS, stop_pc=RESET), (cpu.scenario, cpu.counts)
    flags_before_reset = cpu.ram_byte(8)
    baro_before_reset = cpu.ram_byte(0x0D)
    assert cpu.counts["qualified"] == 1
    assert cpu.counts["rekey polls"] == 64
    assert cpu.events_at["timer control operands"] == 0x2A70
    assert cpu.events_at["cleared outputs"] == (0,) * len(OUTPUTS)
    assert tuple(p for p, _, _ in cpu.checksums) == CHECKSUM_STORES
    assert cpu.rb(PORTC) & 0x10
    assert not any(cpu.counts[p] for p in ("13ED4", "14136", "14188"))
    cpu.rekey_map_code = 113
    assert cpu.run(cpu.clk + FSYS, stop_pc=MAIN)
    assert cpu.marker == [0x4AB6, 0x4AB5] and cpu.ram_word(6) == 0x4AB5
    assert not cpu.div_overflows
    flag_samples = [cpu.events_at["after hold"], flags_before_reset, cpu.ram_byte(8)]
    flag_samples.extend(flags for _, _, flags in cpu.checksums)
    assert all(bool(flags & 0x20) == retain_baro for flags in flag_samples)
    assert len(cpu.reset_baro) == 2
    flags, baro, startup_map = cpu.reset_baro[-1]
    assert bool(flags & 0x20) == retain_baro
    assert startup_map != baro_before_reset, (startup_map, baro_before_reset)
    assert baro == (baro_before_reset if retain_baro else startup_map)
    print(f"{cpu.scenario}: {dict(cpu.counts)}; flags {cpu.events_at}; "
          f"checksums {cpu.checksums}; flags before Reset / at Main "
          f"{flags_before_reset:#04x}/{cpu.ram_byte(8):#04x}; reset markers {cpu.marker}; "
          f"BARO before Reset / after startup MAP={baro_before_reset:#04x}/{baro:#04x}, "
          f"startup MAP={startup_map:#04x}", flush=True)


def check_adc_and_rekey(image, profile):
    common = boot(image, profile)
    cancel = deepcopy(common)
    cancel.scenario, cancel.off = "cancel", True
    assert not cancel.run(cancel.clk + FSYS // 20)
    assert cancel.counts["main calls"] >= 4 and not cancel.shutdown_started and len(cancel.marker) == 1
    assert not cancel.ram_byte(0x394)
    print(f"cancel: {dict(cancel.counts)}; no qualified shutdown", flush=True)

    early = deepcopy(common)
    early.scenario, early.off = "early", True
    finish(early, retain_baro=True)
    assert early.counts["hold polls"] == 3 and not early.counts["ADC polls"]
    assert early.events_at["after hold"] & 0x20

    qualified = deepcopy(common)
    qualified.scenario, qualified.off = "full", True
    assert qualified.run(qualified.clk + 10 * FSYS, stop_pc=ADC_POLL)
    assert qualified.counts["hold polls"] == 0x7F80 + 25 * 0x510
    stalled = deepcopy(qualified)
    stalled.adc_ready, stalled.stall_limit = False, 256
    feeds = stalled.watchdog_writes
    try:
        stalled.run(stalled.clk + FSYS // 10)
    except AdcPollLimit:
        assert stalled.watchdog_writes == feeds and (stalled.ccr() >> 5) & 7 == 7
        assert not stalled.checksums and not stalled.counts["key wait"]
    else:
        raise AssertionError("missing bounded ADC stall")
    print("ADC stall: 256 native polls, IPL 7, no watchdog writes or checksum publication", flush=True)

    for name, code, polls, fault in (("on threshold", image[0x3DA9], 1, False),
                                     ("below threshold", image[0x3DA9] - 1, 3, True)):
        case = deepcopy(qualified)
        case.adc_code = code
        finish(case)
        assert case.counts["ADC polls"] == polls
        assert bool(case.events_at["ADC result"] & 4) == fault
        assert not case.events_at["after hold"] & 0x20
        print(f"{name}: ADC polls={polls}; fault flag before tail={fault}", flush=True)


def check_additional_branches(image, profile):
    quiet = cold_reset(image, profile, 0)
    assert quiet.run(quiet.clk + FSYS // 10, stop_pc=ENTRY)
    assert quiet.ram_byte(0x363) == 0xFF
    quiet.scenario, quiet.off = "early", True
    finish(quiet, retain_baro=True)
    assert quiet.counts["main calls"] == 8 and quiet.counts["subroutine returns"] == 7
    assert quiet.counts["hold polls"] == 3 and not quiet.counts["ADC polls"]
    assert not any(vector == 0x41 for vector, _, _ in quiet.isr_log)
    print("eight-call admission: native cold $FF RefPeriod, no crank captures", flush=True)

    running = cold_reset(image, profile, 10)
    assert not running.run(running.t0 + int(running.timeline.clk(720)))
    assert running.run(running.clk + FSYS // 10, stop_pc=ENTRY)
    assert sum(vector == 0x41 for vector, _, _ in running.isr_log) == 16
    assert running.ram_byte(0x363) == 0
    running.scenario, running.off = "full", True
    assert running.run(running.clk + 3 * FSYS, stop_pc=0x0D436)
    assert running.off and running.tflg1 & 0x05 == 0x01
    assert running.counts["hold polls"] == 0x7F80 + 0x510
    assert not running.counts["ADC polls"] and (running.ccr() >> 5) & 7 == 7
    print(f"GPT flag exit: TFLG1={running.tflg1:#04x}, key still off, "
          f"{running.counts['hold polls']} hold polls", flush=True)
    finish(running, retain_baro=True)
    assert running.counts["main calls"] == 20 and running.counts["key wait"] == 4


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--additional-branches", action="store_true",
                        help="test the eight-call and native GPT-flag routes")
    args = parser.parse_args()
    image = (Path(__file__).resolve().parents[1] / "build" / f"{PN}.bin").read_bytes()
    raw_profile = Path(DEFAULT_PROFILE).read_bytes()
    assert sha256(image).hexdigest() == SHA256 and sha256(raw_profile).hexdigest() in PROFILE_SHA256
    check = check_additional_branches if args.additional_branches else check_adc_and_rekey
    check(image, json.loads(raw_profile))


if __name__ == "__main__":
    main()
