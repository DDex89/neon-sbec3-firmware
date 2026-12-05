"""Nominal climate telemetry checks in the isolated instruction model.
No option changes, physical I/O or interrupt injection.
"""
from collections import Counter
from hashlib import sha256
from zipfile import ZipFile
from stock_s01_ccd_sensor_audit import HASHES, CPU, RawFrameCPU, BUFFERS, FLAGS


def audit(name, image):
    assert sha256(image).hexdigest() == HASHES[name]
    schedule = [int.from_bytes(image[0x30000+2*i:0x30002+2*i], 'big') for i in range(128)]
    counts = Counter()
    # Original calibration data and original options, never modified.
    assert not image[0x32c] & 0x40
    climate_data = (image[0x320], (image[0x321] & 0xf7) | (8 if image[0x32e] & 0x80 else 0))
    for label, index, frame_id, values in (
        ('climate_data', 10, 0xac, (climate_data,)),
        ('climate_sensor', 11, 0x75, tuple((v, 0) for v in (40, 80, 125, 160))),
    ):
        p = 0x30102+4*index
        target = int.from_bytes(image[p:p+2], 'big')
        positions = [i for i,x in enumerate(schedule) if x == target]
        assert len(positions) == 1
        for pos in positions:
            for a,b in values:
                for occupied,flags in enumerate(FLAGS):
                    outcomes = []
                    expected = bytes((frame_id,a,b,(frame_id+a+b)&255))
                    for cls in (CPU, RawFrameCPU):
                        cpu = cls(image)
                        cpu.ram_byte(0x9c8,(pos-1)%128)
                        cpu.ram_byte(0x100b,8)
                        cpu.ram_byte(0x97d,flags)
                        if label == 'climate_sensor':
                            cpu.ram_byte(0xa88,a)
                        before = tuple(bytes((0xa0+j,0x21,0x32,0x43,0x54,0x65)) for j in range(3))
                        for addr,data in zip(BUFFERS,before):
                            cpu.mem[addr:addr+6] = data
                        sp = cpu.sp
                        steps = cpu.call(0x3060e,max_steps=1000)
                        assert cpu.sp == sp and cpu.ram_byte(0x9c8) == pos
                        assert bytes(cpu.mem[:len(image)]) == image
                        assert all(0xf8000 <= addr < 0xf9000 for addr in cpu.writes)
                        if label == 'climate_sensor':
                            assert cpu.ram_byte(0xa88) == a
                        expected_buffers = list(before)
                        if occupied < 3:
                            expected_buffers[occupied] = expected + before[occupied][4:]
                        actual = tuple(bytes(cpu.mem[addr:addr+6]) for addr in BUFFERS)
                        assert actual == tuple(expected_buffers),(name,label,occupied)
                        assert cpu.ram_byte(0x97d) == FLAGS[min(occupied+1,3)]
                        assert cpu.ram_byte(0x97c) == frame_id
                        outcomes.append((actual,steps))
                    assert outcomes[0] == outcomes[1]
                    counts[label] += 1
    assert counts == {'climate_data':4,'climate_sensor':16}
    print(name,dict(counts),'inputs=20 runs=40 PASS')
    return counts


if __name__ == '__main__':
    import sys
    total = Counter()
    with ZipFile(sys.argv[1]) as z:
        assert z.testzip() is None
        for name in HASHES:
            total.update(audit(name,z.read('FLASH_original/'+name+'.bin')))
    print('TOTAL',dict(total),'inputs='+str(sum(total.values())), 'runs='+str(2*sum(total.values())), 'PASS')
