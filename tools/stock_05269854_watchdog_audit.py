"""Check native shutdown and Reset around a modeled watchdog deadline."""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from stock_05269854_shutdown_audit import (
    ADC_POLL, CHECKSUM_STORES, DEFAULT_PROFILE, FSYS, KEY_POLL, MAIN, NV_END, NV_START,
    OUTPUTS, PN, PORTC, PROFILE_SHA256, RESET, SHA256, SWSR, ShutdownBench, Timeline,
    edges_from_profile,
)


SYPCR = 0xFFA21
RSR, RSR_SOFTWARE_WATCHDOG = 0xFFA07, 0x20
RAM_START, RAM_END = 0xF8000, 0xF8800
SLOW_REFERENCE_HZ = 32_768
# MC68HC16ZUM, table 5-10. The SBEC3 fixture assumes a slow reference.
TIMEOUT_CLOCKS = FSYS * (1 << 11) // SLOW_REFERENCE_HZ


class WatchdogTrace(ShutdownBench):
    def __init__(self, image, timeline, pins, edges):
        self.service_bytes = []
        self.port_transitions = []
        self.reset_status_reads = []
        super().__init__(image, timeline, pins, edges)

    def rb(self, address):
        value = super().rb(address)
        if address == RSR:
            self.reset_status_reads.append((self.current_pc, value))
        return value

    def wb(self, address, value):
        if address == SWSR:
            self.service_bytes.append((self.clk, self.current_pc, value & 0xFF))
        elif address == PORTC and (self.mem[PORTC] ^ value) & 0x20:
            self.port_transitions.append((self.clk, self.current_pc, bool(value & 0x20)))
        super().wb(address, value)


def restart(image, stalled, pins, saved_word, *, key_off=False):
    # Carry standby RAM through a directed reset and recreate volatile peripherals.
    cpu = WatchdogTrace(image, stalled.timeline, pins, [])
    cpu.mem[RAM_START:RAM_END] = stalled.mem[RAM_START:RAM_END]
    cpu.ram_word(6, saved_word)
    cpu.mem[RSR] = RSR_SOFTWARE_WATCHDOG
    cpu.off = key_off
    assert cpu.boot(FSYS // 2) == MAIN
    assert cpu.mem[RSR] == RSR_SOFTWARE_WATCHDOG and not cpu.reset_status_reads
    assert cpu.rb(SYPCR) == 0x94 and not cpu.div_overflows
    return cpu


def check_restart(image, stalled, pins):
    expected_checksum = sum(stalled.mem[NV_START:NV_END]) & 0xFFFF
    interrupted_word = stalled.ram_word(6)
    assert interrupted_word != expected_checksum
    for saved_word, marker in ((interrupted_word, 0x4AB6), (expected_checksum, 0x4AB5)):
        cpu = restart(image, stalled, pins, saved_word)
        assert cpu.marker == [marker] and cpu.ram_word(6) == marker
        print(f"Modeled watchdog Reset: saved word ${saved_word:04X}, "
              f"computed checksum ${expected_checksum:04X}, MainLoop marker ${marker:04X}, "
              "no firmware read of RSR before MainLoop", flush=True)
    check_held_key_off(image, stalled, pins)


def check_held_key_off(image, stalled, pins):
    cpu = restart(image, stalled, pins, stalled.ram_word(6), key_off=True)
    assert cpu.marker == [0x4AB6] and cpu.off
    cpu.scenario = "held"
    assert cpu.run(cpu.clk + 3 * FSYS, stop_pc=ADC_POLL)
    assert cpu.off and cpu.counts["qualified"] == 1 and not cpu.checksums
    assert cpu.counts["main calls"] in (8, 20)

    repeated = deepcopy(cpu)
    repeated.adc_ready = False
    feed_count = len(repeated.service_bytes)
    deadline = repeated.service_bytes[-1][0] + TIMEOUT_CLOCKS
    assert repeated.service_bytes[-1][2] == 0xAA and repeated.clk < deadline
    assert not repeated.run(deadline)
    assert (repeated.pk << 16 | repeated.pc) == ADC_POLL
    assert len(repeated.service_bytes) == feed_count and not repeated.checksums
    assert repeated.off and not repeated.counts["key wait"]

    assert cpu.run(cpu.clk + 3 * FSYS, stop_pc=KEY_POLL)
    assert cpu.rb(PORTC) & 0x10 and cpu.checksums[0][0] == CHECKSUM_STORES[0]
    assert all(cpu.rw(address) == 0 for address in OUTPUTS)
    feed_start = len(cpu.service_bytes)
    assert not cpu.run(cpu.clk + TIMEOUT_CLOCKS)
    values = [value for _, _, value in cpu.service_bytes[feed_start:]]
    assert len(values) > 2 and all(value == (0xAA if i % 2 else 0x55)
                                   for i, value in enumerate(values))
    assert cpu.off and cpu.counts["key wait"] > 1 and cpu.marker == [0x4AB6]
    assert len(cpu.checksums) == 1 and not cpu.counts["rekey polls"]

    cpu.off = False
    assert cpu.run(cpu.clk + FSYS, stop_pc=RESET)
    assert cpu.counts["rekey polls"] == 64
    assert tuple(pc for pc, _, _ in cpu.checksums) == CHECKSUM_STORES
    assert cpu.run(cpu.clk + FSYS, stop_pc=MAIN)
    assert cpu.marker == [0x4AB6, 0x4AB5] and not cpu.div_overflows
    print(f"Held key-off: {cpu.counts['main calls']} foreground calls to shutdown; "
          f"ready ADC fed watchdog during key wait, then 64 polls to warm rekey; "
          f"held CCF0 reached a second deadline after {repeated.counts['ADC polls']} polls "
          "without another watchdog feed", flush=True)


def check_shutdown(image, profile):
    timeline = Timeline([(0, 800), (2160, 800)], FSYS)
    pins, edges = edges_from_profile(profile, 1, 1, 0, timeline, 0, 3)
    cpu = WatchdogTrace(image, timeline, pins, edges)
    cpu.ram_word(6, 1)
    assert cpu.boot(FSYS // 2) == MAIN and cpu.marker == [0x4AB6]
    assert cpu.rb(SYPCR) == 0x94  # SWE=1, SWP=0, SWT=01.
    assert not cpu.run(cpu.t0 + int(timeline.clk(2160)) + FSYS // 20)
    assert sum(vector == 0x41 for vector, _, _ in cpu.isr_log) == 48
    assert not cpu.div_overflows
    cpu.scenario, cpu.off = "full", True
    assert cpu.run(cpu.clk + 10 * FSYS, stop_pc=ADC_POLL)

    assert len(cpu.service_bytes) % 2 == 0 and cpu.service_bytes
    pairs = list(zip(cpu.service_bytes[::2], cpu.service_bytes[1::2], strict=True))
    assert all(first[2] == 0x55 and second[2] == 0xAA and first[0] < second[0]
               for first, second in pairs)
    assert any(pc in (0x0E6E4, 0x0E6FE, 0x0E70E) for _, pc, _ in cpu.port_transitions)
    last_feed = pairs[-1][1][0]
    deadline = last_feed + TIMEOUT_CLOCKS
    assert cpu.clk < deadline and (cpu.ccr() >> 5) & 7 == 7

    ready = deepcopy(cpu)
    assert ready.run(deadline, stop_pc=0x0D432)
    assert ready.clk < deadline

    cpu.adc_ready = False
    assert not cpu.run(deadline)
    assert cpu.counts["ADC polls"] > 256 and (cpu.pk << 16 | cpu.pc) == ADC_POLL
    assert (cpu.ccr() >> 5) & 7 == 7
    assert len(cpu.service_bytes) == 2 * len(pairs) and not cpu.checksums
    assert not cpu.counts["key wait"]
    print(f"$94, {len(pairs)} ordered SWSR pairs; deadline {TIMEOUT_CLOCKS} system clocks "
          f"after last feed, {deadline - ready.clk} clocks after the ready control leaves "
          f"the stall region; held CCF0 ran {cpu.counts['ADC polls']} polls without a feed "
          "or checksum", flush=True)
    check_restart(image, cpu, pins)


def main():
    image = (Path(__file__).resolve().parents[1] / "build" / f"{PN}.bin").read_bytes()
    raw = Path(DEFAULT_PROFILE).read_bytes()
    assert sha256(image).hexdigest() == SHA256 and sha256(raw).hexdigest() == PROFILE_SHA256
    check_shutdown(image, json.loads(raw))


if __name__ == "__main__":
    main()
