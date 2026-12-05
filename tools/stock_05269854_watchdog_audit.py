"""Check ordered native watchdog service and the shutdown ADC timeout boundary."""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from stock_05269854_shutdown_audit import (
    ADC_POLL, DEFAULT_PROFILE, FSYS, MAIN, PN, PORTC, PROFILE_SHA256, SHA256, SWSR,
    ShutdownBench, Timeline, edges_from_profile,
)


SYPCR = 0xFFA21
SLOW_REFERENCE_HZ = 32_768
# MC68HC16ZUM, table 5-10. The SBEC3 fixture assumes a slow reference.
TIMEOUT_CLOCKS = FSYS * (1 << 11) // SLOW_REFERENCE_HZ


class WatchdogTrace(ShutdownBench):
    def __init__(self, image, timeline, pins, edges):
        self.service_bytes = []
        self.port_transitions = []
        super().__init__(image, timeline, pins, edges)

    def wb(self, address, value):
        if address == SWSR:
            self.service_bytes.append((self.clk, self.current_pc, value & 0xFF))
        elif address == PORTC and (self.mem[PORTC] ^ value) & 0x20:
            self.port_transitions.append((self.clk, self.current_pc, bool(value & 0x20)))
        super().wb(address, value)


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
          "or checksum; RESET line and reset cause are outside this trace", flush=True)


def main():
    image = (Path(__file__).resolve().parents[1] / "build" / f"{PN}.bin").read_bytes()
    raw = Path(DEFAULT_PROFILE).read_bytes()
    assert sha256(image).hexdigest() == SHA256 and sha256(raw).hexdigest() == PROFILE_SHA256
    check_shutdown(image, json.loads(raw))


if __name__ == "__main__":
    main()
