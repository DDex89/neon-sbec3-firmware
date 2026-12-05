"""Selected ordinary CCD IRQ2-dispatch to foreground receive compositions."""
import argparse
from hashlib import sha256
from pathlib import Path
import re
import sys

PARTS = {"05269833AI": 0x08A02, "05293190AC": 0x08A2C, "05269834AJ": 0x08A02}
BUS_FLAGS, READY, SIZE, AC = 0x979, 0x97D, 0x9AE, 0xC21
PRIMARY, SECONDARY = 0x9A2, 0x9A8
BASE = 0xF8000
RING_WORKSPACE = set(range(0xF80F0, 0xF80FA))


def expect(condition, detail):
    if not condition:
        raise AssertionError(detail)


def frame(payload):
    identifier = 0x7E
    return bytes((identifier, payload, (identifier + payload) & 0xFF, 0, 0, 0))


def verify(image, dispatch, cpu_class):
    def buffer(cpu, base):
        return bytes(cpu.mem[BASE + base:BASE + base + 6])

    def invoke(cpu, entry):
        sp = cpu.sp
        steps = cpu.call(entry, max_steps=1000)
        expect(cpu.sp == sp, "stack restored")
        expect(not cpu.writes & RING_WORKSPACE, "ring workspace untouched")
        return steps

    def publish(cpu, base, payload, *, complete=True, checksum_ok=True):
        data = frame(payload)
        expected = data
        ready_before = cpu.ram_byte(READY)
        if not checksum_ok:
            data = bytes((data[0], data[1], data[2] ^ 1, 0, 0, 0))
        for offset, byte in enumerate(data):
            cpu.ram_byte(base + offset, byte)
        cpu.ram_byte(SIZE, 3)
        cpu.ram_byte(BUS_FLAGS, (0x20 if complete else 0) | (base == SECONDARY))
        count = invoke(cpu, dispatch)
        expect(cpu.ram_byte(SIZE) == 0, "IRQ2 completion resets byte count")
        mask = 1 if base == SECONDARY else 2
        if complete and checksum_ok:
            expect(cpu.ram_byte(READY) == ready_before | mask, "ready publication")
            expect(buffer(cpu, base) == expected, "accepted buffer stays intact")
        else:
            expect(cpu.ram_byte(READY) == ready_before, "no ready publication")
            after = bytes(6) if complete else data
            expect(buffer(cpu, base) == after, "rejected/idle buffer handling")
        return count

    # 7E selects the two A/C flag bits independently via these ordinary status values.
    cases = (
        ("no receive completion", ((PRIMARY, 0x01, False, True),), 0, False),
        ("one accepted primary", ((PRIMARY, 0x01, True, True),), 0x08, True),
        ("one rejected primary", ((PRIMARY, 0x01, True, False),), 0, True),
        ("both accepted, primary overrides secondary",
         ((PRIMARY, 0x01, True, True), (SECONDARY, 0x10, True, True)), 0x08, True),
        ("both accepted, reverse application flags",
         ((PRIMARY, 0x10, True, True), (SECONDARY, 0x01, True, True)), 0x04, True),
        ("rejected secondary preserves accepted primary",
         ((PRIMARY, 0x01, True, True), (SECONDARY, 0x10, True, False)), 0x08, True),
    )
    for name, events, final_ac, cleared in cases:
        cpu = cpu_class(image)
        total = 0
        for base, payload, complete, ok in events:
            other = PRIMARY if base == SECONDARY else SECONDARY
            previous = buffer(cpu, other)
            total += publish(cpu, base, payload, complete=complete, checksum_ok=ok)
            expect(buffer(cpu, other) == previous, "unselected buffer preserved")
        total += invoke(cpu, 0x3017C)
        expect(cpu.ram_byte(READY) == 0, "foreground retires all accepted frames")
        expect(cpu.ram_byte(AC) & 0x0C == final_ac, "foreground application flags")
        expect(buffer(cpu, SECONDARY) == bytes(6), "secondary final state")
        expect(buffer(cpu, PRIMARY) == (bytes(6) if cleared else frame(0x01)), "primary final state")
        expect(cpu.mem[:len(image)] == image, "ROM unchanged")
        print(f"  PASS {name} ({total} modeled instructions)")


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
    for part, dispatch in PARTS.items():
        image = (args.rom_dir / (part + ".bin")).read_bytes()
        expect(sha256(image).hexdigest() == hashes[part], "ROM hash mismatch for " + part)
        expect(image[0x32E] & 4 == 0, "original CCD option for " + part)
        expect(image[0x30160:0x30162] == bytes((0x7E, 0x83)), "original A/C receive descriptor")
        print(f"{part} Irq2Dispatch=${dispatch:05X}, CcdReceive=$3017C")
        verify(image, dispatch, CPU)
    print("18/18 selected histories passed")


if __name__ == "__main__":
    main()
