"""Sequential nominal telemetry on a persistent instruction-model CPU.
Only already qualified sensor/empty-frame categories; no bus I/O, no IRQ,
no firmware changes. Unreviewed schedule entries end each sequence.
"""
from collections import Counter
from hashlib import sha256
from zipfile import ZipFile
from stock_s01_ccd_sensor_audit import HASHES, CPU, RawFrameCPU, BUILDERS, PAIRS, BUFFERS, FLAGS


def audit(name, image):
    assert sha256(image).hexdigest() == HASHES[name]
    schedule = [int.from_bytes(image[0x30000+2*i:0x30002+2*i], 'big') for i in range(128)]
    definitions = {int.from_bytes(image[0x30102+4*idx:0x30104+4*idx], 'big'):(label, frame, aoff, boff) for label,idx,frame,aoff,boff,freq in BUILDERS}
    definitions[0x06a6] = ('map', 0xe4, 0xd59, 0xa7e)
    definitions[0x069e] = ('empty', None, None, None)
    starts = [i for i in range(128) if schedule[i] in definitions and schedule[(i-1)%128] not in definitions]
    sequences=[]
    for i in starts:
        seq=[]
        while schedule[(i+len(seq))%128] in definitions:
            seq.append((i+len(seq))%128)
            assert len(seq)<128
        sequences.append(seq)
    assert sum(map(len,sequences)) == 65
    counts=Counter(); maxsteps=0; histories=0
    for seq in sequences:
        for occupied in range(4):
            for phase in range(len(PAIRS)):
                histories += 1
                results=[]
                for cls in (CPU,RawFrameCPU):
                    cpu=cls(image); sp=cpu.sp
                    cpu.ram_byte(0x9c8,(seq[0]-1)%128)
                    cpu.ram_byte(0x100b,8)
                    cpu.ram_byte(0x97d,FLAGS[occupied])
                    expected_buffers=[bytes((0xa0+j,0x21,0x32,0x43,0x54,0x65)) for j in range(3)]
                    for addr,data in zip(BUFFERS,expected_buffers):cpu.mem[addr:addr+6]=data
                    n=occupied; trace=[]
                    for k,pos in enumerate(seq):
                        label,frame,aoff,boff=definitions[schedule[pos]]
                        a,b=PAIRS[(phase+k)%len(PAIRS)]
                        if frame is not None:
                            cpu.ram_byte(aoff,a);cpu.ram_byte(boff,b)
                        steps=cpu.call(0x3060e,max_steps=1000)
                        assert cpu.sp==sp and cpu.ram_byte(0x9c8)==pos
                        assert all(0xf8000<=addr<0xf9000 for addr in cpu.writes)
                        if frame is not None:
                            assert cpu.ram_byte(aoff)==a and cpu.ram_byte(boff)==b
                            if n<3:
                                expected_buffers[n]=bytes((frame,a,b,(frame+a+b)&255))+expected_buffers[n][4:]
                                n+=1
                        actual=tuple(bytes(cpu.mem[addr:addr+6]) for addr in BUFFERS)
                        assert actual==tuple(expected_buffers),(name,seq,occupied,phase,pos,label,n)
                        assert cpu.ram_byte(0x97d)==FLAGS[n]
                        trace.append((steps,actual,n));maxsteps=max(maxsteps,steps)
                        if cls is CPU: counts[label]+=1
                    assert bytes(cpu.mem[:len(image)])==image
                    results.append(trace)
                assert results[0]==results[1]
    print(name,'sequences',len(sequences),'max_length',max(map(len,sequences)),'histories',histories,'calls_per_mode',sum(counts.values()),'categories',dict(counts),'max_instructions',maxsteps,'PASS',flush=True)
    return histories,sum(counts.values())


if __name__=='__main__':
    import sys
    with ZipFile(sys.argv[1]) as z:
        assert z.testzip() is None
        totals=[audit(n,z.read('FLASH_original/'+n+'.bin')) for n in HASHES]
    print('TOTAL histories',sum(x[0] for x in totals),'calls_per_mode',sum(x[1] for x in totals),'runs',2*sum(x[1] for x in totals),'PASS')
