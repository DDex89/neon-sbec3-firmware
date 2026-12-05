"""Execute selected stock post-hold retained-RAM and software rekey paths."""
import argparse
from hashlib import sha256
from pathlib import Path
import re
import sys

# Post-hold entry, early-key branch, key wait and confirmation instruction,
# ROM addresses of the two thresholds, and filtered fuel sender RAM offset.
PARTS = {
    "05269833AI": (0xDFB8, 0xE014, 0xE06C, 0xE078, 0x117D, 0x31E6, 0xA94),
    "05269834AJ": (0xDFB8, 0xE014, 0xE06C, 0xE078, 0x117D, 0x31E6, 0xA94),
    "05293190AC": (0xDFDA, 0xE036, 0xE08E, 0xE09A, 0x1209, 0x32B0, 0xA94),
    "05032017AA": (0xE000, 0xE080, 0xE0D8, 0xE0E4, 0x16A8, 0x56C3, 0xA98),
}
BASE = 0xF8000
RESET = 0x0D08C
KEY = 0xF9000
CHECKWORD = 0x0006
FLEX_FLAGS = 0x0050
PORTC = 0x7A41
RAM_END = 0x82EE


def expect(condition, detail):
    if not condition:
        raise AssertionError(detail)


def audit(image, layout, cpu_class, bounce, initial_off, long_off_time, copy_fuel):
    start, early_key, wait, confirm, off_rom, fuel_rom, sender = layout
    off_min, fuel_min = image[off_rom], image[fuel_rom]
    # Family G has a zero off-time threshold; use equality and +1 there.
    off_start = int(long_off_time) if off_min == 0 else off_min - int(not long_off_time)
    expect(fuel_min > 0, "positive stock fuel sender threshold")
    expect(image[0x032C] & 0x40 == 0, "stock non-flex path")

    class RekeyCPU(cpu_class):
        def __init__(self):
            super().__init__(image)
            self.early_reads = 0
            self.wait_reads = 0
            self.confirm_reads = 0
            self.publications = []

        def rb(self, addr):
            if addr == KEY:
                self.reads.add(addr)
                if self.ins.addr == early_key:
                    self.early_reads += 1
                    return 0
                if self.ins.addr == wait:
                    self.wait_reads += 1
                    return 8 if self.wait_reads <= initial_off else 0
                if self.ins.addr == confirm:
                    self.confirm_reads += 1
                    return 8 if bounce is not None and self.confirm_reads == bounce + 1 else 0
                raise AssertionError("unclassified key input read")
            return super().rb(addr)

        def wb(self, addr, value):
            super().wb(addr, value)
            if addr == BASE + CHECKWORD + 1:
                computed = self.ram_word(CHECKWORD)
                expected = sum(self.mem[BASE + 0x0A:0xF0000 + RAM_END]) & 0xFFFF
                expect(computed == expected, "independent retained RAM checksum")
                expect(not any(self.mem[BASE + 0xF0:BASE + 0x100]), "scratch cleared before publication")
                self.publications.append((computed, self.ram_byte(FLEX_FLAGS) & 4))

    cpu = RekeyCPU()
    cpu.set_ccr(cpu.ccr() | 0xE0, pk=False)
    cpu.ram_word(CHECKWORD, 0xAAAA)
    cpu.ram_byte(0x00A, 0x20)
    cpu.ram_byte(0x0812, off_start)
    cpu.ram_byte(0x017C, 0x37)
    cpu.ram_byte(0x0C3C, fuel_min if copy_fuel else fuel_min - 1)
    cpu.ram_byte(sender, 0x52)
    cpu.ram_byte(0x0120, 0x17)
    for offset in range(0xF0, 0x100):
        cpu.ram_byte(offset, 0x80 + offset - 0xF0)

    sp = cpu.sp
    cpu.jump(start)
    while (pc := (cpu.pk << 16) | cpu.pc) != RESET:
        expect(cpu.steps < 15000, "software Reset was not reached")
        cpu.step(pc)

    expect(cpu.early_reads == 1, "early key-on branch")
    expect(cpu.wait_reads == initial_off + (1 if bounce is None else 2), "key wait samples")
    expect(cpu.confirm_reads == (64 if bounce is None else 65 + bounce), "rekey confirmation restart")
    expect(len(cpu.publications) == 2, "two reset-checkword publications")
    first, second = cpu.publications
    expect(first[1] == 4 and second[1] == 0, "power-down state at publication")
    expect((first[0] - second[0]) & 0xFFFF == 4, "checksum delta for power-down bit")
    expect(cpu.ram_byte(0x017C) == (0 if off_start >= off_min else 0x37), "engine off-time threshold")
    expect(cpu.ram_byte(0x0120) == (0x52 if copy_fuel else 0x17), "fuel sender copy threshold")
    expect(cpu.ram_byte(PORTC) & 0x10 != 0, "port output bit at rekey")
    expect(not cpu.writes & {0xFFC1C, 0xFFC1D}, "no QSPI transaction in this path")
    expect(cpu.sp == sp and cpu.ccr() & 0xE0 == 0xE0, "stack and IPL at Reset target")
    expect(cpu.mem[:len(image)] == image, "original ROM unchanged")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tools", type=Path, required=True)
    parser.add_argument("--rom-dir", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.tools.resolve()))
    from cpu16sim import CPU

    manifest = args.manifest.read_text(encoding="utf-8")
    hashes = dict(re.findall(r"`([0-9A-Z]+)\.bin`.*?`([0-9a-f]{64})`", manifest))
    for part, layout in PARTS.items():
        image = (args.rom_dir / (part + ".bin")).read_bytes()
        expect(sha256(image).hexdigest() == hashes[part], "original ROM hash")
        print(part, flush=True)
        for interruption in (*range(64), None):
            audit(image, layout, CPU, interruption, 0, False, False)
        print("  65/65 uninterrupted and interrupted confirmations", flush=True)
        for long_off_time, copy_fuel in ((True, False), (False, True), (True, True)):
            audit(image, layout, CPU, None, 0, long_off_time, copy_fuel)
        audit(image, layout, CPU, None, 3, False, False)
        print("  4/4 extra threshold and wait controls", flush=True)
    print("276/276 selected post-hold and rekey histories passed", flush=True)


if __name__ == "__main__":
    main()
