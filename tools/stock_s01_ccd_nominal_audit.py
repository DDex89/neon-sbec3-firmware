"""Read-only nominal CCD schedule and telemetry regression on exact stock ROMs.

Run against the owner's private evidence ZIP. No physical bus, IRQ injection,
peripheral timing, firmware writes, or adversarial inputs are exercised.
"""
import argparse
from collections import Counter
from hashlib import sha256
from zipfile import ZipFile
from cpu16sim import CPU
from cpu16frames import RawFrameCPU

HASHES = {
    '05269833AH': '91cb7e264c3cc657153ccab9c8137ef2ae12d96ce5dae670ed29a4a3ed6af9da',
    '05269833AI': '37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd',
    '05269834AJ': '936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3',
    '05293190AC': 'f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea',
}


def audit(name, image):
    assert sha256(image).hexdigest() == HASHES[name]
    schedule = [int.from_bytes(image[0x30000+2*i:0x30002+2*i], 'big')
                for i in range(128)]
    targets = set(schedule)
    assert len(targets) == 18
    assert {int.from_bytes(image[a+2:a+4], 'big')
            for a in range(0x30100, 0x30148, 4)} == targets
    counts, dispatch_steps = Counter(), 0
    for old in range(128):
        expected = (old+1) % 128
        target = 0x30000 + schedule[expected]
        outcomes = []
        for cls in (CPU, RawFrameCPU):
            cpu = cls(image)
            cpu.ram_byte(0x9c8, old)
            cpu.reads.clear()
            cpu.writes.clear()
            cpu.jump(0x3060e)
            for _ in range(256):
                pc = cpu.pk*65536 + cpu.pc
                if pc == target:
                    break
                cpu.step(pc)
            else:
                raise AssertionError((name, 'nominal dispatch did not reach target'))
            assert cpu.ram_byte(0x9c8) == expected
            assert bytes(cpu.mem[:len(image)]) == image
            assert all(0xf8000 <= a < 0xf9000 for a in cpu.writes)
            outcomes.append((cpu.pk*65536+cpu.pc, cpu.ram_byte(0x9c8), cpu.steps))
            dispatch_steps = max(dispatch_steps, cpu.steps)
        assert outcomes[0] == outcomes[1]
        counts[schedule[expected]] += 1
    assert counts == Counter(schedule)
    nominal = Counter()
    for old in range(128):
        selected = schedule[(old+1) % 128]
        if selected not in (0x069e, 0x06a6):
            continue
        values = ((48,12), (64,20), (80,35)) if selected == 0x06a6 else ((48,12),)
        for map_value, aux in values:
            outcomes = []
            for cls in (CPU, RawFrameCPU):
                cpu = cls(image)
                cpu.ram_byte(0x9c8, old)
                cpu.ram_byte(0xa7e, map_value)
                cpu.ram_byte(0xd59, aux)
                cpu.ram_byte(0x100b, 8)  # supplied normal busy transmitter
                cpu.ram_byte(0x97d, 0)   # empty modeled queue
                sp = cpu.sp
                cpu.call(0x3060e, max_steps=1000)
                assert cpu.sp == sp and cpu.ram_byte(0x9c8) == (old+1) % 128
                assert bytes(cpu.mem[:len(image)]) == image
                assert all(0xf8000 <= a < 0xf9000 for a in cpu.writes)
                actual = (cpu.ram_byte(0x97c), cpu.ram_byte(0x97d), bytes(cpu.mem[0xf8990:0xf8994]))
                expected = ((0xe4, 0x10, bytes([0xe4, aux, map_value, (0xe4+aux+map_value)&255]))
                            if selected == 0x06a6 else (0, 0, bytes(4)))
                assert actual == expected
                outcomes.append(actual)
            assert outcomes[0] == outcomes[1]
            nominal['telemetry' if selected == 0x06a6 else 'no_frame'] += 1
    print(name, 'dispatch_inputs=128 dispatch_runs=256 destinations=18',
          'max_dispatch_instructions='+str(dispatch_steps),
          'routine_inputs='+str(sum(nominal.values())),
          'routine_runs='+str(2*sum(nominal.values())), dict(nominal), 'PASS')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('evidence_zip')
    args = parser.parse_args()
    with ZipFile(args.evidence_zip) as archive:
        assert archive.testzip() is None
        for part_number in HASHES:
            audit(part_number, archive.read('FLASH_original/'+part_number+'.bin'))
