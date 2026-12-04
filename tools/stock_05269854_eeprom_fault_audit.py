"""Check stock EEPROM fault aging and competing scheduled writers on 05269854."""

from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path

from stock_05269854_shutdown_audit import FSYS, MAIN, PN, SHA256
from stock_05269854_sri_audit import (
    ADDRESS, DATA, DISTANCE, ENABLE, FLAGS, MILEAGE, QUEUE, REFRESH, REQUEST, RX_RING, RX_STATUS,
    RX_VERIFY, SERVICE, SPSR, SRI, STATUS, VERIFY, MileageBench,
)


REPORT_FAULT, FAULT_AGE, AGE_RETURN = 0x1BD48, 0x1BA1A, 0x1BA6A
P1696, P1697 = 0x36EF, 0x36E5
PHASE, OUTPUT_TEST, OUTPUT_FLAGS = 0x10C, 0x15350, 0x389
RING_REFRESH = 0x14110
HISTORY, CURRENT = 0x7E, 0x13A
SRI_RING = (0x0301, 0x0302, 0x0303, 0x0300)


class FaultBench(MileageBench):
    def __init__(self, image, words):
        ring = b"".join(word.to_bytes(2, "big") for word in words)
        super().__init__(image, ring + bytes(0x1F8))
        self.timeout_enable = False
        self.status_bits = 0
        self.verify_xor = 0
        self.reports = []
        self.report_slots = []
        self.ages = []
        self.aged_from = None
        self.output_tests = []
        self.ram_word(6, 1)
        assert self.boot(FSYS // 2) == MAIN and self.marker == [0x4AB6]
        assert self.ram_word(MILEAGE) == words[0]

    def rb(self, address):
        if address == SPSR and self.timeout_enable and self.pending_qspi == ENABLE:
            return 0
        return super().rb(address)

    def complete_qspi(self, command):
        super().complete_qspi(command)
        if command == STATUS and self.status_bits:
            self.ww(RX_STATUS, self.status_bits)
        if command == VERIFY and self.verify_xor:
            self.ww(RX_VERIFY, self.rw(RX_VERIFY) ^ self.verify_xor)

    def slots(self):
        # Two identifier bytes followed by their accumulation/age counters.
        return (self.ram_byte(0x14D), self.ram_byte(0x14F),
                self.ram_byte(0x14E), self.ram_byte(0x150))

    def step(self, pc):
        if pc == REPORT_FAULT and self.iy in (P1696, P1697):
            self.reports.append(self.iy)
            self.report_slots.append(self.slots())
        elif pc == FAULT_AGE:
            self.aged_from = self.slots()
        elif pc == AGE_RETURN:
            self.ages.append((self.aged_from, self.slots()))
        elif pc == OUTPUT_TEST and self.ram_byte(OUTPUT_FLAGS) & 4:
            self.output_tests.append((self.ram_byte(PHASE), self.ram_word(ADDRESS),
                                      self.ram_byte(FLAGS), self.ram_byte(OUTPUT_FLAGS)))
        super().step(pc)


def fault_bits(cpu, mask):
    return (bool(cpu.ram_byte(CURRENT) & mask), bool(cpu.ram_byte(HISTORY) & mask))


def call(cpu, entry):
    sp = cpu.sp
    cpu.call(entry)
    assert cpu.sp == sp


def latch_direct(cpu):
    assert not cpu.ram_byte(REQUEST) & 4 and not cpu.ram_byte(FLAGS) & 0x80
    cpu.ram_byte(REQUEST, cpu.ram_byte(REQUEST) | 4)
    call(cpu, SRI)
    assert not cpu.ram_byte(REQUEST) & 4


def pending_matrix(image):
    for mode in ("free", "second", "full", "age"):
        cpu = FaultBench(image, SRI_RING)
        old_device = bytes(cpu.eeprom)
        cpu.timeout_enable = True
        if mode in ("second", "full"):
            cpu.ram_byte(0x14D, 0x20)
            cpu.ram_byte(0x14F, 50)
        if mode == "full":
            cpu.ram_byte(0x14E, 0x21)
            cpu.ram_byte(0x150, 50)
        for attempt in range(1, 11):
            latch_direct(cpu)
            assert (cpu.ram_word(ADDRESS), cpu.ram_word(DATA), cpu.ram_byte(FLAGS)) == (6, 0x0304, 0xC0)
            call(cpu, SERVICE)
            assert cpu.ram_word(MILEAGE) == 0x0304 and cpu.ram_word(ADDRESS) == 0xFFFF
            assert cpu.ram_byte(FLAGS) == 0x42
            mature = mode in ("free", "second") and attempt >= 9
            assert fault_bits(cpu, 2) == (mature, mature), (mode, attempt, cpu.slots())
            if mode == "free" and attempt < 9:
                assert cpu.slots() == (0x31, attempt, 0, 0)
            if mode == "second" and attempt < 9:
                assert cpu.slots() == (0x20, 50, 0x31, attempt)
            if mode == "full":
                assert cpu.slots() == (0x20, 50, 0x21, 50)
            if mode == "age":
                assert cpu.slots() == (0x31, 1, 0, 0)
                call(cpu, FAULT_AGE)
                assert cpu.slots() == (0, 0, 0, 0)
            call(cpu, QUEUE)
            assert cpu.ram_byte(FLAGS) == 0x40
        assert not cpu.programs and cpu.eeprom == old_device
        assert cpu.reports == [P1696] * (9 if mode in ("free", "second") else 10)
        print(f"P1696 {mode}: 10 enable timeouts; current/history={fault_bits(cpu, 2)}", flush=True)


def invalid_ring_controls(image):
    good = (0x0100, 0x0101, 0x0300, 0x0400)
    bad = ((0xFFFF,) * 4, (0,) * 4, (0x0200, 0x0202, 0x0204, 0x0206),
           (0, 0x2222, 0x3333, 0xFFFF))
    for words in bad:
        cpu = FaultBench(image, words)
        initial = cpu.ram_word(ADDRESS)
        for _ in range(2):
            latch_direct(cpu)
            assert fault_bits(cpu, 1) == (True, True) and cpu.reports == [P1697]
            assert cpu.ram_word(MILEAGE) == 0 and cpu.ram_word(ADDRESS) == initial
            assert not cpu.ram_byte(FLAGS) & 0x80 and not cpu.programs
    cpu = FaultBench(image, good)
    latch_direct(cpu)
    assert fault_bits(cpu, 1) == (False, False) and not cpu.reports
    assert (cpu.ram_word(ADDRESS), cpu.ram_word(DATA)) == (4, 0x0102)

    cpu = FaultBench(image, bad[0])
    for offset, value in zip((0x14D, 0x14F, 0x14E, 0x150), (0x20, 50, 0x21, 50)):
        cpu.ram_byte(offset, value)
    latch_direct(cpu)
    assert fault_bits(cpu, 1) == (True, True) and cpu.slots() == (0x20, 50, 0x21, 50)
    # Simulate a repaired device ring while the current fault is still latched.
    cpu.eeprom[:8] = b"".join(word.to_bytes(2, "big") for word in good)
    call(cpu, RING_REFRESH)
    assert cpu.transfers[-1] == (REFRESH, None) and cpu.mem[RX_RING:RX_RING + 8] == cpu.eeprom[:8]
    latch_direct(cpu)
    assert not cpu.ram_byte(FLAGS) & 0x80 and cpu.ram_word(MILEAGE) == 0
    assert fault_bits(cpu, 1) == (True, True) and cpu.reports == [P1697]
    print("P1697: unusable rings report immediately, even with full pending slots; "
          "refreshing a repaired ring leaves the current-fault gate closed",
          flush=True)


def verify_failures(image):
    for status, verify_xor, flags in ((1, 0, 0x42), (0, 0x100, 0x42), (0, 1, 0x02)):
        cpu = FaultBench(image, SRI_RING)
        cpu.status_bits, cpu.verify_xor = status, verify_xor
        latch_direct(cpu)
        call(cpu, SERVICE)
        assert cpu.ram_byte(FLAGS) == 0xE0
        call(cpu, SERVICE)
        assert cpu.programs == [(6, b"\x03\x04")]
        assert cpu.ram_byte(FLAGS) == flags and cpu.ram_word(ADDRESS) == 0xFFFF
        assert cpu.reports == [P1696] and cpu.slots() == (0x31, 1, 0, 0)
        assert fault_bits(cpu, 2) == (False, False)
        assert cpu.ram_word(MILEAGE) == 0x0304
    print("P1696: busy status plus high- and low-byte mismatch each reach pending", flush=True)


def schedule_vss(cpu):
    assert cpu.ei == len(cpu.edges) and not cpu.ram_byte(REQUEST) & 4
    cpu.ram_word(DISTANCE, 0xFFFF)
    low = cpu.clk + FSYS // 1000
    cpu.edges.extend([(low, "vss", 0, 0), (low + FSYS // 100, "vss", 1, 0)])


def until_sri(cpu):
    assert cpu.run(cpu.clk + 4 * FSYS, stop_pc=SRI)
    assert cpu.ram_byte(PHASE) == 0x80 and cpu.ram_byte(REQUEST) & 4


def compete(image, output_first):
    cpu = FaultBench(image, SRI_RING)
    # Start near the scheduled SRI phase. The subsequent phase transitions are native.
    cpu.ram_byte(PHASE, 0x7E)
    schedule_vss(cpu)
    if output_first:
        cpu.ram_byte(OUTPUT_FLAGS, 0x06)
    until_sri(cpu)
    if output_first:
        assert cpu.programs == [(9, b"\x00")]
        assert (cpu.ram_word(ADDRESS), cpu.ram_byte(FLAGS)) == (9, 0xA0)
    else:
        assert not cpu.programs
        cpu.ram_byte(OUTPUT_FLAGS, 0x06)
    assert not cpu.run(cpu.clk + FSYS // 12)
    if output_first:
        assert cpu.ram_byte(REQUEST) & 4 and cpu.programs == [(9, b"\x00")]
        until_sri(cpu)
        assert not cpu.run(cpu.clk + FSYS // 12)
        expected = [(9, b"\x00"), (6, b"\x03\x04")]
        assert cpu.sri_phases == [0x80, 0x80]
    else:
        assert any(phase == 0x81 and addr == 6 and flags == 0xE0 and req & 4
                   for phase, addr, flags, req in cpu.output_tests)
        expected = [(6, b"\x03\x04"), (9, b"\x00")]
    assert cpu.programs == expected, (cpu.programs, cpu.output_tests)
    assert cpu.vss_latches == 1 and not cpu.ram_byte(REQUEST) & 4
    assert not cpu.ram_byte(FLAGS) & 0xA0 and not cpu.reports
    print(f"Competing Main writers: EEPROM program order {[a for a, _ in expected]}", flush=True)


def scheduled_age(image):
    cpu = FaultBench(image, SRI_RING)
    cpu.timeout_enable = True
    for ids in ((0x0A, 0x0C), (0x65, 0x5C)):
        schedule_vss(cpu)
        until_sri(cpu)
        assert not cpu.run(cpu.clk + FSYS // 15)
        before, after = cpu.ages[-1]
        assert before[::2] == after[::2] == ids and cpu.report_slots[-1][::2] == ids
        assert after[1::2] == (before[1] - 1, before[3] - 1)
        assert cpu.slots()[::2] == ids
        print(f"Native Main phase 0x80: occupied IDs {ids}, age {before[1::2]} -> "
              f"{after[1::2]}", flush=True)
    assert len(cpu.ages) == 2 and cpu.reports == [P1696, P1696]
    assert cpu.sri_phases == [0x80, 0x80] and cpu.vss_latches == 2
    assert fault_bits(cpu, 2) == (False, False) and not cpu.programs
    print("Native Main cadence: two SRI enable timeouts found both diagnostic slots occupied",
          flush=True)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--foreground", action="store_true",
                        help="also run the full native Main scheduling controls")
    args = parser.parse_args()
    image = (Path(__file__).resolve().parents[1] / "build" / f"{PN}.bin").read_bytes()
    assert sha256(image).hexdigest() == SHA256
    assert image[P1696:P1696 + 2] == b"\x31\x09" and image[P1696 + 6:P1696 + 8] == b"\x16\x96"
    assert image[P1697:P1697 + 2] == b"\x30\x01" and image[P1697 + 6:P1697 + 8] == b"\x16\x97"
    pending_matrix(image)
    invalid_ring_controls(image)
    verify_failures(image)
    if args.foreground:
        compete(image, output_first=False)
        compete(image, output_first=True)
        scheduled_age(image)


if __name__ == "__main__":
    main()
