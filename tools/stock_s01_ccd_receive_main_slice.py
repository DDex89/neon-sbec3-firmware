"""Run selected stock CCD receive histories through the actual Main call slice."""
import argparse
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import re
import sys

# Entry, first instruction after BusEepromWrite, expected subroutine calls.
SLICES = {
    "05269833AI": (0xDE46, 0xDE5E, (0x3017C, 0x30564)),
    "05269834AJ": (0xDE46, 0xDE5E, (0x3017C, 0x30564)),
    "05293190AC": (0xDE68, 0xDE80, (0x3017C, 0x30564)),
}
EEPROM_LANES = set(range(0xF8946, 0xF894B))
QSPI_LANES = set(range(0xFFC18, 0xFFC20)) | set(range(0xFFD00, 0xFFD50))


def expect(condition, detail):
    if not condition:
        raise AssertionError(detail)


def cpu_for_slice(cpu_class, decode, rom_id, stats):
    start, stop, expected_calls = SLICES[rom_id]

    class MainSliceCPU(cpu_class):
        def call(self, entry, max_steps=200000):
            if entry != 0x3017C:
                return super().call(entry, max_steps=max_steps)

            expect(self.ram_byte(0x94A) == 0, "fixture has no EEPROM request")
            self.set_ccr(self.ccr() & ~0xE0, pk=False)
            self.reads, self.writes = set(), set()
            self.steps = 0
            self.jump(start)
            calls = []
            while (pc := (self.pk << 16) | self.pc) != stop:
                expect(self.steps < max_steps, "foreground slice did not return")
                insn = decode(self.mem, pc)
                expect(insn is not None, "foreground instruction not decoded")
                if insn.mn in {"JSR", "BSR", "LBSR"}:
                    calls.append(insn.target())
                self.step(pc)
            expect(tuple(calls) == expected_calls, f"unexpected actual call trace {calls}")
            expect(0x032E in self.reads, "stock option read by foreground")
            expect(self.ccr() & 0xE0 == 0, "foreground IPL restored to zero")
            expect(not self.writes & (EEPROM_LANES | QSPI_LANES), "no writes to request/peripheral lanes")
            stats.append(self.steps)
            return self.steps

    return MainSliceCPU


def observe_earlier_entry(cpu_class, image, selector):
    """Trace the earlier EEPROM service/queue path without peripheral completion."""
    cpu = cpu_class(image)
    cpu.set_ccr(cpu.ccr() & ~0xE0, pk=False)
    # Two four-byte extended calls precede the decoded selector on these ROMs.
    cpu.jump(selector - 8)
    while (pc := (cpu.pk << 16) | cpu.pc) != selector:
        expect(cpu.steps < 4000, "EEPROM predecessor did not reach selector")
        cpu.step(pc)
    expect(bool(cpu.writes & {0xFFC1C, 0xFFC1D}), "QSPI control write observed")
    return cpu.steps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tools", type=Path, required=True)
    parser.add_argument("--rom-dir", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--fixture", type=Path, default=Path(__file__).with_name("stock_s01_ccd_receive_byte_lifecycle.py"))
    args = parser.parse_args()
    sys.path.insert(0, str(args.tools.resolve()))
    from cpu16 import decode
    from cpu16sim import CPU

    spec = spec_from_file_location("ccd_byte_fixture", args.fixture)
    fixture = module_from_spec(spec)
    spec.loader.exec_module(fixture)
    manifest = args.manifest.read_text(encoding="utf-8")
    expected = dict(re.findall(r"`([0-9A-Z]+)\.bin`.*?`([0-9a-f]{64})`", manifest))
    all_images = {}
    for part, (irq4, irq2) in fixture.PARTS.items():
        image = (args.rom_dir / (part + ".bin")).read_bytes()
        expect(sha256(image).hexdigest() == expected[part], f"{part} original ROM hash")
        expect(image[0x032E] & 4 == 0, f"{part} stock CCD selection")
        all_images[part] = image
        stats = []
        print(f"{part} main slice ${SLICES[part][0]:05X}–${SLICES[part][1]-1:05X}")
        histories, _, _, slices = fixture.verify(image, irq4, irq2, cpu_for_slice(CPU, decode, part, stats))
        expect(histories == 6 and slices == len(stats) == 7, "unexpected fixture coverage")
        print(f"  {slices} Main slices, {min(stats)}..{max(stats)} modeled instructions")
        earlier = observe_earlier_entry(CPU, image, SLICES[part][0])
        print(f"  Earlier no-completion EEPROM probe: {earlier} instructions, SPCR2 write observed")
    start, stop, _ = SLICES["05269833AI"]
    expect(all_images["05269833AI"][start:stop] == all_images["05269834AJ"][start:stop], "AI/AJ caller bytes")
    print("PASS 18 reused input histories and 21 new foreground slices; AI/AJ caller bytes match.")


if __name__ == "__main__":
    main()
