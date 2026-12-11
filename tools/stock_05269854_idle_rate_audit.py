"""Trace native SOHC segment speed through the idle-rate divide and its consumer."""

from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from crank_cam_fixture import Bench, DEFAULT_PROFILE, Timeline, edges_from_profile, labels
from cpu16sim import Halt


PN = "05269854"
IMAGE_SHA256 = "aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38"
# Exact byte identities of the same pinned JSON in the two checkout EOL forms.
PROFILE_SHA256 = frozenset((
    "fdb95a64bf9d476a5570b9234d0b7c9447ea5c4f5f608e997985487537f8556d",  # CRLF, historical checkout
    "86fc21fc7cf67406366552f23c18ba0fdd943200b98f192d51243c883f4012c5",  # LF, repository blob
))
FSYS = 16_777_216
RPM = 0xF8200
REFERENCE = 0xF8202
RATE = 0xF865E
FILTERED = 0xF865C
OUTPUT = 0xF8690
SPEED_INPUTS = {0x0A3FE: RPM, 0x0A402: REFERENCE, 0x0A40A: RPM}
SEGMENT_INPUTS = {0x19BA2: 0xF801A, 0x19BB4: 0xF8016}
TRACKED_WORDS = {RPM, REFERENCE, 0xF8016, 0xF8018, 0xF801A, 0xF801C}
SEGMENT_DIVIDES = {0x19B86, *SEGMENT_INPUTS}


def signed(value, bits):
    top = 1 << (bits - 1)
    return (value ^ top) - top


class IdleTrace(Bench):
    def __init__(self, image, pins, edges, timeline):
        super().__init__(image, labels(PN), pins, edges, timeline, 0, {}, FSYS)
        self.div_policy = "halt"
        self.executing = None
        self.writers = {}
        self.rpm_divider = None
        self.operand_reads = {}
        self.idle_divides = []
        self.outputs = []
        self.admissions = Counter()
        self.segment_sources = Counter()
        self.segment_publications = Counter()

    def ww(self, address, value):
        super().ww(address, value)
        if address in TRACKED_WORDS:
            producer = self.rpm_divider if self.executing == 0x19BB6 else None
            self.writers[address] = self.executing, value & 0xFFFF, producer

    def step(self, pc):
        self.executing = pc
        if pc in SPEED_INPUTS:
            address = SPEED_INPUTS[pc]
            writer = self.writers[address]
            assert self.rw(address) == writer[1]
            self.operand_reads[pc] = writer
        elif pc == 0x0A2A6:
            self.admissions["0669.6 set"] += bool(self.rb(0xF8669) & 0x40)
        elif pc == 0x0A3F2:
            self.admissions["066A.2 set at final guard"] += bool(self.rb(0xF866A) & 4)
        elif pc == 0x0A416:
            assert self.idle_divides[-1]["entered_result"] == self.ix
        elif pc == 0x0A45C and self.idle_divides:
            # The divide path has its own output record. The bypass enters
            # the same store and supplies the prior value through B.
            info = self.idle_divides[-1]
            if not info.get("consumed"):
                filt = self.rw(FILTERED)
                assert self.rw(RATE) == info["entered_result"]
                scaled = signed(filt, 16) >> 4
                clipped = min(127, max(-128, scaled))
                assert signed(self.b, 8) == clipped
                self.outputs.append((signed(self.rw(RATE), 16), signed(filt, 16), clipped))
                info["consumed"] = True
        if pc in SEGMENT_DIVIDES:
            dividend, divisor = self.e << 16 | self.d, self.ix
            assert divisor == self.ram_word(0xF4)
            sources = None
            if pc in SEGMENT_INPUTS:
                address = SEGMENT_INPUTS[pc]
                high = self.writers.get(address, (None, 0, None))
                low = self.writers.get(address + 2, (None, 0, None))
                assert dividend == (high[1] << 16 | low[1])
                sources = high[0], low[0]
                self.segment_sources[pc, sources, dividend == 0] += 1
            super().step(pc)
            assert self.ix == dividend // divisor
            self.rpm_divider = (pc, dividend, divisor, self.ix, sources)
            return
        super().step(pc)
        if pc == 0x19BB6:
            assert self.rpm_divider[3] == self.rw(RPM)
            self.segment_publications[self.rpm_divider[0], self.rpm_divider[1] == 0] += 1

    def op_EDIVS(self, ins, operands, successor):
        if ins.addr != 0x0A414:
            return super().op_EDIVS(ins, operands, successor)
        rpm, reference, multiplier = (self.operand_reads[pc] for pc in (0x0A3FE, 0x0A402, 0x0A40A))
        difference = signed((rpm[1] - reference[1]) & 0xFFFF, 16)
        dividend = difference * signed(multiplier[1], 16)
        assert dividend == signed(self.e << 16 | self.d, 32)
        assert self.ix == self.rw(0x5208) == 0x0780
        quotient = abs(dividend) // self.ix * (-1 if dividend < 0 else 1)
        info = {"rpm": rpm, "reference": reference, "multiplier": multiplier, "q": quotient,
                "flags": tuple(self.rb(a) for a in (0xF8588, 0xF8669, 0xF866A))}
        self.idle_divides.append(info)
        assert info["flags"][0] & 0x80 and not info["flags"][2] & 4
        super().op_EDIVS(ins, operands, successor)
        if self.div_policy == "halt":
            assert signed(self.ix, 16) == quotient
        info["entered_result"] = self.ix


def run(image, profile, rpm, startup, *, ramp=False):
    cycles = 4 if ramp else 3
    points = [(0, 800), (1440, 800), (2160, rpm), (2880, rpm)] if ramp else [(0, rpm), (2160, rpm)]
    timeline = Timeline(points, FSYS)
    pins, edges = edges_from_profile(profile, 1, 1, 0, timeline, 0, cycles)
    cpu = IdleTrace(image, pins, edges, timeline)
    segment_defaults = image[0x2645:0x264D]
    if startup == "cold":
        # A checksum mismatch on otherwise zero retained RAM selects defaults.
        cpu.ram_word(0x06, 1)
    elif startup == "seeded":
        # Isolate the two retained segment constants from all other cold defaults.
        cpu.mem[0xF8016:0xF801E] = segment_defaults
        for offset in range(0, len(segment_defaults), 2):
            word = int.from_bytes(segment_defaults[offset:offset + 2], "big")
            cpu.writers[0xF8016 + offset] = None, word, None
        cpu.ram_word(0x06, sum(segment_defaults))
    cpu.boot(FSYS // 2)
    assert cpu.ram_word(0x06) == (0x4AB6 if startup == "cold" else 0x4AB5)
    prefix = f"{startup}, {'ramp to ' if ramp else ''}{rpm} rpm"
    segment_seed = bytes(cpu.mem[0xF8016:0xF801E])
    assert segment_seed == (bytes(8) if startup == "zero" else segment_defaults)
    print(f"{prefix}: segment calibration bytes at Main {segment_seed.hex()}", flush=True)
    try:
        cpu.run(cpu.t0 + int(timeline.clk(cycles * 720)))
    except Halt:
        assert cpu.div_overflows == [0x0A414]
        assert (cpu.pk << 16 | cpu.pc) == 0x0A416
        hit = cpu.idle_divides[-1]
        assert not -32768 <= hit["q"] <= 32767
        print(f"{prefix}: native overflow inputs {hit}", flush=True)
        for policy in ("keep", "saturate", "truncate"):
            continuation = deepcopy(cpu)
            continuation.idle_divides.pop()
            continuation.div_policy = policy
            continuation.jump(0x0A414)
            assert continuation.run(continuation.clk + 15_000, stop_pc=0x0A460)
            rate, filtered, output = continuation.outputs[-1]
            assert signed(continuation.rb(OUTPUT), 8) == output
            print(f"  {policy}: F865E/F865C/F8690 signed {(rate, filtered, output)}", flush=True)
    else:
        assert not cpu.div_overflows and cpu.idle_divides
        assert len(cpu.outputs) == len(cpu.idle_divides)
        print(f"{prefix}: {len(cpu.outputs)} normal divide/consumer pairs, "
              f"producer PCs {dict(Counter(hex(row['rpm'][0]) for row in cpu.idle_divides))}, "
              f"admission {dict(cpu.admissions)}, example {cpu.idle_divides[-1]} -> {cpu.outputs[-1]}", flush=True)
    print(f"  producer by divide PC / zero dividend {dict(cpu.segment_publications)}; "
          f"segment input writers {dict(cpu.segment_sources)}", flush=True)
    return not cpu.div_overflows


def main():
    root = Path(__file__).resolve().parents[1]
    image = (root / "build" / f"{PN}.bin").read_bytes()
    profile = Path(DEFAULT_PROFILE).read_bytes()
    assert sha256(image).hexdigest() == IMAGE_SHA256 and sha256(profile).hexdigest() in PROFILE_SHA256
    profile = json.loads(profile)
    for startup in ("zero", "cold", "seeded"):
        for rpm in (800, 1500, 3000):
            completed = run(image, profile, rpm, startup)
            assert completed == (startup != "zero" or rpm == 800)
    for rpm in (1500, 3000):
        assert run(image, profile, rpm, "cold", ramp=True) == (rpm == 1500)


if __name__ == "__main__":
    main()
