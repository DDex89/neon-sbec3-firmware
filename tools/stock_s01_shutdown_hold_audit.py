"""Run stock power-hold and capture-flag exits up to the post-hold option gate."""
import argparse
from hashlib import sha256
from pathlib import Path
import re
import sys

FIRST_CALLS = {
    "05269833AI": 0x0DF88,
    "05269834AJ": 0x0DF88,
    "05293190AC": 0x0DFAA,
    "05032017AA": 0x0DFD0,
}
KEY_INPUT, WATCHDOG, TFLG1 = 0xF9000, 0xFFA27, 0xFF922
POWER_WORK = 0x00A
HOLD = 0x0C468
WORKSPACE = set(range(0xF80F0, 0xF80FA))

# Cases start at the first hold call, the second hold's LDX, or the short-window LDX.
# The final two fields are expected key reads and capture-flag reads.
CASES = (
    ("uninterrupted all windows", 0, None, (), 130320, 25),
    ("key-on in first hold", 0, 1, (), 1, 0),
    ("key-on in second hold", 6, 1, (), 1, 0),
    ("key-on in short hold", 0x16, 1, (), 1, 0),
    ("IC1F on first short-window sample", 0x16, None, (1,), 1296, 1),
    ("IC3F on first short-window sample", 0x16, None, (4,), 1296, 1),
    ("OC2F then IC3F", 0x16, None, (0x10, 4), 2592, 2),
)


def expect(condition, detail):
    if not condition:
        raise AssertionError(detail)


def verify(image, first, parent, decode, case):
    name, start_offset, key_on_at, timer_samples, key_count, timer_count = case
    timer_read = first + 0x20
    stop = first + 0x30
    expect(decode(image, first).target() == HOLD, "stock first hold call")
    expect(decode(image, timer_read).mn == "LDAA", "stock capture read")
    expect(decode(image, first + 0x26).target() == stop, "stock capture exit target")

    class HoldCPU(parent):
        def __init__(self):
            super().__init__(image)
            self.key_reads = 0
            self.timer_reads = 0
            self.feed_bytes = 0

        def rb(self, addr):
            if addr == KEY_INPUT:
                self.key_reads += 1
                self.reads.add(addr)
                return 0 if self.key_reads == key_on_at else 8
            if addr == TFLG1 and self.ins.addr == timer_read:
                index = self.timer_reads
                self.timer_reads += 1
                self.reads.add(addr)
                return timer_samples[index] if index < len(timer_samples) else 0
            return super().rb(addr)

        def wb(self, addr, value):
            if addr == WATCHDOG:
                expect(value == (0x55 if self.feed_bytes % 2 == 0 else 0xAA), "watchdog byte order")
                self.feed_bytes += 1
            super().wb(addr, value)

    cpu = HoldCPU()
    cpu.set_ccr(cpu.ccr() | 0xE0, pk=False)
    cpu.ram_byte(POWER_WORK, 0xA0)
    if start_offset == 0:
        cpu.ix = 0xBF40
    if start_offset == 0x16:
        cpu.b = 25

    sp = cpu.sp
    cpu.jump(first + start_offset)
    while (pc := (cpu.pk << 16) | cpu.pc) != stop:
        expect(cpu.steps < 15_000_000, "hold slice exceeded instruction budget")
        cpu.step(pc)

    expect(cpu.key_reads == key_count and cpu.timer_reads == timer_count, "hold sample counts")
    expect(cpu.feed_bytes == 2 * key_count, "one watchdog sequence per key sample")
    flag_expected = 0x80 if name == "uninterrupted all windows" else 0xA0
    expect(cpu.ram_byte(POWER_WORK) == flag_expected, "power-down work flag")
    expect(cpu.sp == sp and cpu.ccr() & 0xE0 == 0xE0, "stack and IPL unchanged")
    expect(not cpu.writes & WORKSPACE, "RING scratch untouched")
    expect(cpu.mem[:len(image)] == image, "ROM unchanged")
    print(f"  PASS {name}: key={cpu.key_reads}, GPT={cpu.timer_reads}, modeled steps={cpu.steps}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tools", type=Path, required=True)
    parser.add_argument("--rom-dir", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.tools.resolve()))
    from cpu16 import decode
    from cpu16sim import CPU

    manifest = args.manifest.read_text(encoding="utf-8")
    hashes = dict(re.findall(r"`([0-9A-Z]+)\.bin`.*?`([0-9a-f]{64})`", manifest))
    for part, first in FIRST_CALLS.items():
        image = (args.rom_dir / (part + ".bin")).read_bytes()
        expect(sha256(image).hexdigest() == hashes[part], "original ROM hash")
        print(part, flush=True)
        for case in CASES:
            verify(image, first, CPU, decode, case)
    print("28/28 selected hold histories and exit controls passed", flush=True)


if __name__ == "__main__":
    main()
