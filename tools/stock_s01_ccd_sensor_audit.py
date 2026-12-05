"""Nominal read-only sensor telemetry regression in the stock instruction model.

Private stock evidence ZIP only; no real bus I/O or autonomous IRQ timing.
Uses the same pinned ROM identities and frame modes as the nominal audit.
"""
import argparse
from collections import Counter
from hashlib import sha256
from zipfile import ZipFile
from stock_s01_ccd_nominal_audit import HASHES, CPU, RawFrameCPU

# Source-reviewed ordinary sensor builders; values are raw fixture bytes.
BUILDERS = (
    ('temperatures', 8, 0x8c, 0x0a6a, 0x0a5a, 2),
    ('charge_voltage', 9, 0xd4, 0x0a51, 0x0db9, 2),
    ('baro_air', 13, 0x54, 0x000c, 0x0a62, 1),
)
PAIRS = ((40, 45), (80, 60), (125, 95), (160, 120))
BUFFERS = (0xf8990, 0xf8996, 0xf899c)
FLAGS = (0, 0x10, 0x18, 0x1c)


def audit(name, image):
    assert sha256(image).hexdigest() == HASHES[name]
    schedule = [int.from_bytes(image[0x30000+2*i:0x30002+2*i], 'big')
                for i in range(128)]
    counts = Counter()
    saturated = 0
    max_steps = 0
    for label, table_index, frame_id, aoff, boff, frequency in BUILDERS:
        p = 0x30102 + 4*table_index
        target = int.from_bytes(image[p:p+2], 'big')
        positions = [i for i,x in enumerate(schedule) if x == target]
        assert len(positions) == frequency
        for pos in positions:
            for a,b in PAIRS:
                expected = bytes((frame_id,a,b,(frame_id+a+b)&255))
                for occupied, flags in enumerate(FLAGS):
                    # The busy status is supplied; no actual transmission.
                    results = []
                    for cls in (CPU, RawFrameCPU):
                        cpu = cls(image)
                        cpu.ram_byte(0x9c8, (pos-1)%128)
                        cpu.ram_byte(aoff,a)
                        cpu.ram_byte(boff,b)
                        cpu.ram_byte(0x100b,8)
                        cpu.ram_byte(0x97d,flags)
                        before = tuple(bytes((0xa0+j, 0x21, 0x32, 0x43, 0x54, 0x65))
                                       for j in range(3))
                        for addr,data in zip(BUFFERS,before):
                            cpu.mem[addr:addr+6] = data
                        sp = cpu.sp
                        steps = cpu.call(0x3060e,max_steps=1000)
                        assert cpu.sp == sp
                        assert cpu.ram_byte(0x9c8) == pos
                        assert cpu.ram_byte(aoff) == a and cpu.ram_byte(boff) == b
                        assert bytes(cpu.mem[:len(image)]) == image
                        assert all(0xf8000 <= addr < 0xf9000 for addr in cpu.writes)
                        expected_buffers = list(before)
                        if occupied < 3:
                            expected_buffers[occupied] = expected + before[occupied][4:]
                        expected_flags = FLAGS[min(occupied+1,3)]
                        actual = tuple(bytes(cpu.mem[addr:addr+6]) for addr in BUFFERS)
                        assert actual == tuple(expected_buffers), (name,label,pos,occupied)
                        assert cpu.ram_byte(0x97d) == expected_flags
                        assert cpu.ram_byte(0x97c) == frame_id
                        results.append((actual,expected_flags,steps))
                        max_steps=max(max_steps,steps)
                    assert results[0] == results[1]
                    counts[label]+=1
                    saturated += occupied == 3
    assert sum(counts.values()) == 80 and saturated == 20
    print(name, dict(counts), 'inputs=80 runs=160 full_queue_inputs=20',
          'max_instructions='+str(max_steps),'PASS')
    return counts


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('evidence_zip')
    args=p.parse_args()
    total=Counter()
    with ZipFile(args.evidence_zip) as z:
        assert z.testzip() is None
        for name in HASHES:
            total.update(audit(name,z.read('FLASH_original/'+name+'.bin')))
    print('TOTAL',dict(total),'inputs='+str(sum(total.values())),
          'runs='+str(2*sum(total.values())),'PASS')
