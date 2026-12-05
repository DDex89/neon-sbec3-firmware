"""Check stock split writes, verification timeouts and modeled EEPROM restart boundaries."""

from copy import deepcopy
from hashlib import sha256
from pathlib import Path

from stock_05269854_eeprom_fault_audit import CURRENT, OUTPUT_FLAGS, P1696, PHASE, REPORT_FAULT, call
from stock_05269854_shutdown_audit import FSYS, MAIN, PN, SHA256
from stock_05269854_sri_audit import (
    ADDRESS, DATA, FLAGS, MILEAGE, PROGRAM_BYTE, PROGRAM_WORD, QUEUE, REQUEST,
    RX_RING, SERVICE, SPSR, SRI, VERIFY, MileageBench,
)


READ_BYTE, PROGRAM_DISPATCH, AFTER_PROGRAM = 0x13F4C, 0x1421C, 0x1422A
VERIFY_SERVICE, AFTER_VERIFY = 0x14250, 0x14260
MARKER_EEPROM, MARKER_RAM = 0x97, 0x38D
BEFORE_ROLLOVER = (0x02FD, 0x02FE, 0x02FF, 0x02FC)


class BoundaryBench(MileageBench):
    def __init__(self, image, eeprom):
        super().__init__(image, eeprom)
        self.discard_program = False
        self.timeout_verify = False
        self.verify_returns = []
        self.write_faults = 0
        self.requests_in_service = []
        self.ram_word(6, 1)
        assert self.boot(FSYS // 2) == MAIN and self.marker == [0x4AB6]
        assert self.ram_word(MILEAGE) == int.from_bytes(eeprom[:2], "big")
        assert self.mem[RX_RING:RX_RING + 8] == eeprom[:8] and not self.programs

    def rb(self, address):
        if address == SPSR and self.timeout_verify and self.pending_qspi == VERIFY:
            return 0
        return super().rb(address)

    def complete_qspi(self, command):
        if self.discard_program and command in (PROGRAM_BYTE, PROGRAM_WORD):
            contents = self.eeprom[:]
            super().complete_qspi(command)
            self.eeprom[:] = contents
            return
        super().complete_qspi(command)

    def step(self, pc):
        if pc == AFTER_VERIFY:
            self.verify_returns.append((self.d, self.c))
        elif pc == REPORT_FAULT and self.iy == P1696:
            self.write_faults += 1
        elif pc == SERVICE and self.ram_byte(FLAGS) & 0xA0 == 0x80:
            self.requests_in_service.append((self.ram_byte(PHASE), self.ram_word(ADDRESS),
                                             self.ram_word(DATA), self.ram_byte(FLAGS)))
        super().step(pc)


def device(words=BEFORE_ROLLOVER):
    memory = bytearray([0x5A] * 0x200)
    memory[:8] = b"".join(value.to_bytes(2, "big") for value in words)
    memory[MARKER_EEPROM] = 0xA6
    return memory


def until(cpu, entry):
    assert cpu.run(cpu.clk + FSYS // 5, stop_pc=entry), hex(entry)


def cold_snapshot(image, eeprom, expected_marker):
    restarted = BoundaryBench(image, eeprom)
    assert restarted.ram_word(MARKER_RAM) == expected_marker
    assert not restarted.ram_byte(FLAGS) & 0xD0
    assert not restarted.run(restarted.clk + FSYS // 25)
    assert not restarted.programs and restarted.eeprom == eeprom


def clear_split_with_read(cpu):
    cpu.d = MARKER_EEPROM
    call(cpu, READ_BYTE)
    assert not cpu.ram_byte(FLAGS) and cpu.d == 0x4A5A
    cpu.jump(MAIN)


def check_next_trim(after_split):
    for clear, expected in [(False, (0x91, b"\xB5")), (True, (0x90, b"\x19"))]:
        cpu = deepcopy(after_split)
        if clear:
            clear_split_with_read(cpu)
        # Withdraw the test writer and supply the existing fuel-trim repair predicate.
        cpu.ram_byte(OUTPUT_FLAGS, 0)
        cpu.ram_byte(0x47B, 0x10)
        cpu.ram_word(0x4B7, 0x12ED)
        until(cpu, AFTER_PROGRAM)
        assert cpu.requests_in_service[-1] == (3, 0x90, 0x19B5, 0x80 if clear else 0x90), (
            clear, cpu.requests_in_service, cpu.programs, cpu.ram_word(0x4B5)
        )
        assert cpu.programs == [(0x97, b"\x4A"), expected], cpu.programs
    print("First fuel-trim repair request 0090=19 also consumes a stale split flag: "
          "0091=B5 instead; inserted native read restores 0090=19", flush=True)


def check_split(image):
    initial = device()
    cpu = BoundaryBench(image, initial)
    assert cpu.ram_word(MARKER_RAM) == 0xA65A
    # Supply only the output-test predicate. Native foreground submits both requests.
    cpu.ram_byte(OUTPUT_FLAGS, 0x04)
    until(cpu, PROGRAM_DISPATCH)
    assert (cpu.ram_word(ADDRESS), cpu.ram_word(DATA), cpu.ram_byte(FLAGS)) == (0x97, 0x4AB5, 0x90)
    assert not cpu.programs and cpu.eeprom == initial
    cold_snapshot(image, cpu.eeprom, 0xA65A)

    until(cpu, VERIFY_SERVICE)
    assert cpu.ram_word(ADDRESS) == 0x97 and cpu.ram_byte(FLAGS) == 0xB0
    assert cpu.programs == [(0x97, b"\x4A")] and cpu.eeprom[0x97:0x99] == b"\x4A\x5A"
    assert cpu.ram_word(MARKER_RAM) == 0xA65A
    cold_snapshot(image, cpu.eeprom, 0x4A5A)

    until(cpu, QUEUE)
    assert cpu.verify_returns == [(0x4A5A, 0)] and cpu.ram_byte(FLAGS) == 0x12
    assert cpu.ram_word(ADDRESS) == 0xFFFF
    until(cpu, MAIN)
    assert cpu.ram_word(MARKER_RAM) == 0x4A5A and cpu.ram_byte(FLAGS) == 0x10
    cold_snapshot(image, cpu.eeprom, 0x4A5A)

    idle = deepcopy(cpu)
    call(idle, SERVICE)
    assert idle.programs == cpu.programs and idle.ram_byte(FLAGS) == 0x10
    assert idle.ram_word(ADDRESS) == 0xFFFF

    check_next_trim(cpu)
    cleared = deepcopy(cpu)
    clear_split_with_read(cleared)

    for bench, expected_address, payload in [(cpu, 0x0A, b"\xB5"), (cleared, 0x09, b"\x00")]:
        assert not bench.run(bench.clk + FSYS // 12)
        assert bench.programs == [(0x97, b"\x4A"), (expected_address, payload)], bench.requests_in_service
        first, second = bench.requests_in_service[:2]
        assert first == (1, 0x97, 0x4AB5, 0xC0)
        assert second == (3, 0x09, 0x00B5, 0x90 if bench is cpu else 0x80), second
        assert bench.eeprom[0x97:0x99] == b"\x4A\x5A"
        assert not bench.write_faults
    print("Split 0097: cold marker A65A before program, 4A5A after first byte and after readback; "
          "native next request 0009=00 sends 000A=B5; inserted native read restores 0009=00", flush=True)


def check_verify_timeout(image):
    cases = [
        (0x97, 0x003C, False, 0x12),
        (0x97, 0x4AB5, True, 0x12),
        (0x06, 0x0008, False, 0x02),
        (0x06, 0x0000, True, 0x02),
        (0x06, 0x0108, True, 0x42),
    ]
    for address, data, fault, terminal_flags in cases:
        eeprom = device()
        cpu = BoundaryBench(image, eeprom)
        cpu.discard_program = True
        cpu.ram_word(ADDRESS, address)
        cpu.ram_word(DATA, data)
        cpu.ram_byte(FLAGS, 0xC0)
        call(cpu, SERVICE)
        assert len(cpu.programs) == 1 and cpu.eeprom == eeprom
        cpu.timeout_verify = True
        call(cpu, SERVICE)
        assert cpu.verify_returns == [(0x0008, 1)], (address, data, cpu.verify_returns)
        assert cpu.write_faults == int(fault)
        assert cpu.ram_word(ADDRESS) == 0xFFFF and cpu.ram_byte(FLAGS) == terminal_flags
        assert cpu.eeprom == eeprom
    print("Five failed-verification controls: D=0008/C=1; two accepted by byte/word comparison "
          "without persistence, three entered P1696 report", flush=True)


def request_sri(cpu):
    cpu.ram_byte(REQUEST, cpu.ram_byte(REQUEST) | 4)
    call(cpu, SRI)
    assert not cpu.ram_byte(REQUEST) & 4 and cpu.ram_byte(FLAGS) == 0xC0
    return cpu.ram_word(ADDRESS), cpu.ram_word(DATA)


def check_word_restart(image):
    before = device()
    first = BoundaryBench(image, before)
    assert request_sri(first) == (6, 0x0300)
    call(first, SERVICE)
    assert first.ram_byte(FLAGS) == 0xE0 and first.programs == [(6, b"\x03\x00")]
    after = first.eeprom[:]
    assert before[6:8] == b"\x02\xFC" and after[6:8] == b"\x03\x00"
    outcomes = [
        (before[6:8], (6, 0x0300)),
        (after[6:7] + before[7:8], (6, 0x0300)),
        (before[6:7] + after[7:8], (6, 0x0300)),
        (after[6:8], (0, 0x0301)),
    ]
    for persisted, expected in outcomes:
        contents = before[:]
        contents[6:8] = persisted
        restarted = BoundaryBench(image, contents)
        assert restarted.ram_word(MILEAGE) == 0x02FD and not restarted.ram_byte(FLAGS) & 0xD0
        assert request_sri(restarted) == expected
        assert not restarted.programs and restarted.eeprom == contents
    print("SRI cold restart before verification: old/high-only/low-only repeat 06=0300; "
          "complete word advances to 00=0301", flush=True)


def check_powerdown_arbitration(image):
    for delay, fault in [(1, False), (7, False), (8, False), (1, True), (7, True), (8, True)]:
        cpu = BoundaryBench(image, device())
        assert request_sri(cpu) == (6, 0x0300)
        cpu.ram_byte(0x394, delay)
        if fault:
            cpu.ram_byte(CURRENT, cpu.ram_byte(CURRENT) | 2)
        call(cpu, SERVICE)
        assert cpu.programs == [(6, b"\x03\x00")] and not cpu.verify_returns
        if delay < 8 and fault:
            assert cpu.ram_byte(0x394) == delay
            assert cpu.ram_byte(FLAGS) == 0x42 and cpu.ram_word(ADDRESS) == 0xFFFF
            call(cpu, SERVICE)
            assert not cpu.verify_returns
        else:
            assert cpu.ram_byte(0x394) == 8 and cpu.ram_byte(FLAGS) == 0xE0
            call(cpu, SERVICE)
            assert cpu.verify_returns == [(0x0300, 0)]
        assert not cpu.write_faults and len(cpu.programs) == 1
    print("Six selected debounce controls: delays 1 and 7 rise to 8 with P1696 clear; "
          "with current P1696 they keep the short delay and discard pending verification", flush=True)


def main():
    image = (Path(__file__).resolve().parents[1] / "build" / f"{PN}.bin").read_bytes()
    assert sha256(image).hexdigest() == SHA256
    check_split(image)
    check_verify_timeout(image)
    check_word_restart(image)
    check_powerdown_arbitration(image)


if __name__ == "__main__":
    main()
