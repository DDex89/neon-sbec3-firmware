"""Trace 05269854 VSS, foreground SRI and the modeled EEPROM and key-off paths."""

from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path

from crank_cam_fixture import R, Timeline
from stock_05269854_shutdown_audit import FSYS, MAIN, PN, SHA256, ShutdownBench, finish


DISTANCE, MILEAGE, REQUEST = 0x32, 0x1E, 0x30E
ADDRESS, DATA, FLAGS = 0x486, 0x488, 0x48A
SPCR1, SPCR2, SPSR = 0xFFC1A, 0xFFC1C, 0xFFC1F
RX_STATUS, RX_VERIFY, RX_RING = 0xFFD02, 0xFFD12, 0xFFD18
TX_STATUS, TX_ENABLE, TX_WRITE = 0xFFD22, 0xFFD28, 0xFFD2A
TX_VERIFY, TX_RING = 0xFFD30, 0xFFD36
STATUS, ENABLE, PROGRAM_BYTE, PROGRAM_WORD, VERIFY, REFRESH = (
    0x0101, 0x0404, 0x0605, 0x0705, 0x0908, 0x0F0B
)
VSS_LATCH, SRI, SERVICE, QUEUE = 0x052A4, 0x121B8, 0x14188, 0x14050
IC3F = 0x04


class MileageBench(ShutdownBench):
    def __init__(self, image, eeprom):
        super().__init__(image, Timeline([(0, 800), (720, 800)], FSYS),
                         {"crank": 0, "cam": 1, "vss": 1}, [])
        self.eeprom = bytearray(eeprom)
        self.write_enabled = False
        self.pending_qspi = None
        self.transfers = []
        self.programs = []
        self.foreground = []
        self.sri_phases = []
        self.vss_latches = 0

    def apply_edge(self, clock, pin, level, angle):
        if pin != "vss":
            return super().apply_edge(clock, pin, level, angle)
        previous = self.pin[pin]
        self.pin[pin] = level
        edge_select = (self.mem[R["TCTL2"]] >> 4) & 3
        if previous != level and edge_select & (1 if level else 2):
            self.tic[3] = self.tcnt_at(clock)
            self.tflg1 |= IC3F

    def rb(self, address):
        if address == SPSR:
            if self.pending_qspi is not None:
                self.complete_qspi(self.pending_qspi)
                self.pending_qspi = None
                self.mem[SPCR1] &= 0x7F
                self.mem[SPSR] |= 0x80
            return self.mem[SPSR]
        value = super().rb(address)
        if address == R["PORTGP"]:
            return (value & ~IC3F) | (self.pin["vss"] << 2)
        return value

    def wb(self, address, value):
        super().wb(address, value)
        if address == SPCR1 and value & 0x80:
            self.pending_qspi = self.rw(SPCR2)

    def complete_qspi(self, command):
        # Other QSPI devices have neutral completion, as in the base Bench.
        if command == STATUS:
            assert self.rw(TX_STATUS) == 0x0500
            self.ww(RX_STATUS, 0)
            self.transfers.append((command, None))
        elif command == ENABLE:
            assert self.rw(TX_ENABLE) == 0x0006
            self.write_enabled = True
            self.transfers.append((command, None))
        elif command in (PROGRAM_BYTE, PROGRAM_WORD):
            assert self.write_enabled
            assert bool(self.rb(0xFFD46) & 0x80) == (command == PROGRAM_WORD)
            address = self.transfer_address(TX_WRITE, 0x02)
            length = 2 if command == PROGRAM_WORD else 1
            payload = bytes(self.rb(TX_WRITE + 3 + 2 * offset) for offset in range(length))
            assert address + len(payload) <= len(self.eeprom)
            self.eeprom[address:address + len(payload)] = payload
            self.write_enabled = False
            self.programs.append((address, payload))
            self.transfers.append((command, address))
        elif command == VERIFY:
            address = self.transfer_address(TX_VERIFY, 0x03)
            self.ww(RX_VERIFY, self.eeprom[address] << 8 | self.eeprom[(address + 1) & 0x1FF])
            self.transfers.append((command, address))
        elif command == REFRESH:
            assert self.rw(TX_RING) == 0x0300
            self.mem[RX_RING:RX_RING + 8] = self.eeprom[:8]
            self.transfers.append((command, None))

    def transfer_address(self, tx, opcode):
        high, low = self.rb(tx), self.rb(tx + 1)
        assert high in (opcode, opcode | 8)
        return (high & 8) << 5 | low

    def step(self, pc):
        if pc == VSS_LATCH:
            self.vss_latches += 1
        if pc in (SRI, SERVICE, QUEUE):
            request, flags = self.ram_byte(REQUEST) & 4, self.ram_byte(FLAGS)
            if request or flags & 0xE0:
                self.foreground.append((pc, request, self.ram_word(ADDRESS),
                                        self.ram_word(DATA), flags))
            if pc == SRI and request:
                self.sri_phases.append(self.ram_byte(0x10C))
        super().step(pc)


def cold_start(image, eeprom):
    cpu = MileageBench(image, eeprom)
    cpu.ram_word(6, 1)
    assert cpu.boot(FSYS // 2) == MAIN and cpu.marker == [0x4AB6]
    assert cpu.ram_word(MILEAGE) == int.from_bytes(eeprom[:2], "big")
    assert cpu.mem[RX_RING:RX_RING + 8] == eeprom[:8] and not cpu.programs
    cpu.transfers.clear()
    return cpu


def send_capture(cpu, previous_count, expect_request):
    # Supply the count before the VSS input. The ISR must latch the request.
    assert not cpu.ram_byte(REQUEST) & 4, state(cpu)
    cpu.ram_word(DISTANCE, previous_count)
    low, high = cpu.clk + FSYS // 1000, cpu.clk + FSYS // 100
    cpu.edges.extend([(low, "vss", 0, 0), (high, "vss", 1, 0)])
    count = cpu.vss_latches
    captures = sum(vector == 0x43 for vector, _, _ in cpu.isr_log)
    # SriMileageStore runs at foreground phase $80 after the native loop counter advances.
    observation = 2 * FSYS if expect_request else FSYS // 20
    assert not cpu.run(cpu.clk + observation)
    assert sum(vector == 0x43 for vector, _, _ in cpu.isr_log) == captures + 1
    assert cpu.vss_latches == count + int(expect_request)
    assert not cpu.ram_byte(REQUEST) & 4, state(cpu)


def state(cpu):
    return (hex(cpu.pk << 16 | cpu.pc), hex(cpu.ram_byte(0x10C)),
            hex(cpu.ram_byte(FLAGS)), cpu.foreground[-8:], cpu.transfers[-8:])


def check_write(cpu, latest, address, previous_count):
    start = len(cpu.programs)
    before = bytes(cpu.eeprom)
    cpu.transfers.clear()
    cpu.foreground.clear()
    cpu.sri_phases.clear()
    send_capture(cpu, previous_count, expect_request=True)
    value = (latest + 1) & 0xFFFF
    payload = value.to_bytes(2, "big")
    assert cpu.programs[start:] == [(address, payload)], cpu.programs
    assert cpu.eeprom == before[:address] + payload + before[address + 2:]
    assert cpu.ram_word(MILEAGE) == value
    assert cpu.ram_word(ADDRESS) == 0xFFFF and not cpu.ram_byte(FLAGS) & 0xE2
    pending = (SERVICE, 0, address, value, 0xC0)
    verifying = (SERVICE, 0, address, value, 0xE0)
    consumer = next(i for i, event in enumerate(cpu.foreground) if event[:2] == (SRI, 4))
    assert cpu.sri_phases == [0x80]
    assert consumer < cpu.foreground.index(pending) < cpu.foreground.index(verifying)
    program = cpu.transfers.index((PROGRAM_WORD, address))
    assert (ENABLE, None) in cpu.transfers[:program]
    assert cpu.transfers[program + 1:program + 4] == [
        (STATUS, None), (VERIFY, address), (REFRESH, None)
    ], cpu.transfers
    assert cpu.mem[RX_RING:RX_RING + 8] == cpu.eeprom[:8]
    print(f"SRI phase 0x80: programmed and verified 0x{value:04X} at 0x{address:02X}", flush=True)


def check_sri(image):
    # The option selects either the full 16-bit wrap or the $8333 boundary.
    limit = 0x8333 if image[0x031D] & 0x0A else 0xFFFF
    print(f"{PN} stock VSS boundary 0x{limit:04X}", flush=True)
    for latest in (0x0303, 0xFFFF):
        ring = [latest - 2, latest - 1, latest, latest - 3]
        eeprom = b"".join(word.to_bytes(2, "big") for word in ring) + bytes(0x1F8)
        cpu = cold_start(image, eeprom)
        send_capture(cpu, limit - 1, expect_request=False)
        assert not cpu.programs and cpu.ram_word(DISTANCE) == limit
        check_write(cpu, latest, 6, limit)

        retained = cpu.ram_word(MILEAGE)
        cpu.scenario, cpu.off = "early", True
        finish(cpu, retain_baro=True)
        assert cpu.ram_word(MILEAGE) == retained
        assert len(cpu.programs) == 1
        cold = cold_start(image, cpu.eeprom)
        assert cold.ram_word(MILEAGE) == latest - 2 != retained

        # The next VSS event compares the refreshed ring, regardless of the Reset view.
        next_latest, next_address = (0xFFFF, 6) if latest == 0xFFFF else (retained, 0)
        cpu.scenario = ""
        check_write(cpu, next_latest, next_address, limit)
        check_write(cold, next_latest, next_address, limit)
        print(f"ring latest 0x{latest:04X}: verified slot 0x06; warm 0x{retained:04X}, "
              f"cold 0x{latest - 2:04X}; next slot 0x{next_address:02X} "
              f"word 0x{(next_latest + 1) & 0xFFFF:04X} on both", flush=True)


def check_ic3_hold(image):
    cpu = cold_start(image, bytes(512))
    cpu.scenario, cpu.off = "full", True
    # Wait for the long hold and initial GPT flag clear. Then signal a VSS edge.
    assert cpu.run(cpu.clk + 3 * FSYS, stop_pc=0x0D3F0), cpu.counts
    assert not cpu.tflg1 & 5 and cpu.counts["hold polls"] == 0x7F80
    low = cpu.clk + FSYS // 1000
    cpu.edges.extend([(low, "vss", 0, 0), (low + FSYS // 100, "vss", 1, 0)])
    assert cpu.run(cpu.clk + FSYS, stop_pc=0x0D436)
    assert cpu.off and cpu.tflg1 & 5 == IC3F and not cpu.counts["ADC polls"]
    assert (cpu.ccr() >> 5) & 7 == 7
    assert cpu.counts["hold polls"] == 0x7F80 + 0x510
    print(f"IC3F with key off, TFLG1=0x{cpu.tflg1:02X}, "
          f"polls={cpu.counts['hold polls']}", flush=True)
    finish(cpu, retain_baro=True)
    assert not any(vector == 0x43 for vector, _, _ in cpu.isr_log)
    assert not cpu.vss_latches and not cpu.programs


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--ic3-hold", action="store_true",
                        help="check the independent VSS flag exit during key-off")
    args = parser.parse_args()
    image = (Path(__file__).resolve().parents[1] / "build" / f"{PN}.bin").read_bytes()
    assert sha256(image).hexdigest() == SHA256
    check = check_ic3_hold if args.ic3_hold else check_sri
    check(image)


if __name__ == "__main__":
    main()
