from pathlib import Path
assert __debug__
exec(Path('scheduled.py').read_text().split('mode,delta=sys.argv')[0])

def setup(q=3,p=3):
    b=Scheduled()
    for a,v in [(0xffa22,p),(0xffa23,56),(0xffa24,0),(0xffa25,7),
                (0xffc04,24+q),(0xffc05,254),(0xffc1c,143),(0xffc1d,4)]:
        b.write(a,v)
    b.arm(0,1024)
    b.write(0xffc1a,128)
    assert b.start(0)==1024
    return b

for q in range(1,8):
    for p in range(1,8):
        for mask in range(8):
            b=setup(q,p)
            assert not b.advance(1023) and b.accept(0) is None
            assert b.advance(1024)
            order=['qspi','pit'] if q>=p else ['pit','qspi']
            for source in order:
                if {'pit':p,'qspi':q}[source]>mask:
                    assert b.accept(mask)==source
                else:
                    assert b.accept(mask) is None
                    assert b.accept(0)==source
            assert b.accept(0) is None
            assert not b.advance(1025)
            assert b.accept(0) is None
b=setup()
b.write(0xffa25,0)
b.advance(1024)
assert b.accept(0)=='qspi' and b.accept(0) is None
b=setup()
b.advance(4097)
assert b.tick==5120 and b.accept(0)=='qspi' and b.accept(0)=='pit' and b.accept(0) is None
print('PASS 392 collisions + disabled PIT + tick coalescing')
