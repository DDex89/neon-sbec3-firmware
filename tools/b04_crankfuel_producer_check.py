"""Recheck the pure producer model against accepted lookup logs; no new CPU run."""
from itertools import product
from pathlib import Path
from b04_crankfuel_producer_oracle import prelude, producer, composed_tail
from b04_crankfuel_lookup2d_native import TABLES


def main(root):
    l2, l3 = {}, {}
    for line in (root / 'CRANKFUEL_LOOKUP2D.log').read_text().splitlines():
        if line.startswith('PASS '):
            _, n, t, x, y, _ = line.split()
            key = n, TABLES[n][int(t)][0], int(x)
            assert key not in l2
            l2[key] = int(y)
    for line in (root / 'LOOKUP3D.log').read_text().splitlines():
        if line.startswith('PASS '):
            _, n, t, pos, x, y, _ = line.split()
            key = n, int(t), int(pos), int(x)
            assert key not in l3
            l3[key] = int(y)
    assert len(l2) == 11264 and len(l3) == 16384
    for n in ('AI', 'AJ', 'F', 'G'):
        for t, x in product(range(2), range(256)):
            assert len({l3[n,t,p,x] for p in (0,1,31,32,63,127,128,255)}) == 1
    pre_count = prod_count = f_diff = 0
    for n in ('AI', 'AJ', 'F', 'G'):
        read = lambda name,x: l2[n,name,x]
        for coolant, events, ethanol in product(range(256), (0,1,4,5,8,9,23,255), (0,1,31,127,128,199,200,255)):
            lim = 128 if n == 'G' else 160
            c = coolant
            if c <= lim and events != 0:
                c = min(255, c + read('CrankCoolantAdder', events))
                if c > lim: c = lim
            assert prelude(n,coolant,events,ethanol) == (c,l3[n,1,0,coolant])
            # The accepted table rows are identical; row 0 is a logged witness.
            pre_count += 1
        vec = (0,1,4,5,7,8,16,19,31,87,88,89,98,99,100,127,128,129,159,160,161,177,200,232,254,255)
        for i, j, flags in product(range(len(vec)), range(len(vec)), product((False,True), repeat=4)):
            monitor,data,segment,opened = flags
            coolant,retained = vec[i],vec[j]
            crank=vec[(i+j)%len(vec)]; rpm=vec[(i+3*j)%len(vec)]
            decay=vec[(j+7)%len(vec)];baro=vec[(i+11)%len(vec)]
            vacuum=vec[(i+2*j)%len(vec)];batt=vec[(i+j+9)%len(vec)]
            ethanol=vec[(i+5*j)%len(vec)]
            sc=coolant
            if monitor:
                if data:
                    if (n=='F' and segment) or coolant>retained:sc=retained
            col=sc
            if not monitor or (not data and not (n=='F' and segment)):
                col=crank
                if not opened and col<99:col=99
            base=l3[n,0,0,col]
            r=read('CrankRpmDecayClosed' if opened else 'CrankRpmDecay',rpm)
            a=read('CrankV0769Decay',decay);b=read('CrankBaroDecay',baro)
            v=read('CrankVacuumFactor',vacuum);add=read('CrankCoolantAdder2',sc) if batt<=88 else 0
            expected=dict(column=col,scratch_c=sc,scratch_e=b,scratch0=base**2,
                scratch2=(-r*read('CrankRpmDecayWeight',sc))%65536,
                scratch4=(-a*read('CrankV0769DecayWeight',sc))%65536,
                scratch6=(-b*read('CrankBaroDecayWeight',sc))%65536,
                scratch8=v*256,scratch_a=add*256,
                lookup_result=add if batt<=88 else v,extra_lookup=batt<=88)
            got=producer(n,coolant,crank,retained,monitor,data,segment,opened,ethanol,rpm,decay,baro,vacuum,batt)
            assert got==expected,(n,i,j,flags,got,expected)
            s8,pulse,bank,cool,y=composed_tail(n,got)
            assert all(0<=x<=65535 for x in (s8,pulse,bank,cool)) and 0<=y<=255
            if n=='F' and segment:
                alt=producer(n,coolant,crank,retained,monitor,data,False,opened,ethanol,rpm,decay,baro,vacuum,batt)
                f_diff+=int((alt['scratch_c'],alt['column'])!=(got['scratch_c'],got['column']))
            prod_count+=1
    print('ACCEPTED_LOOKUP_ROWS',len(l2),len(l3))
    print('PRELUDE_REFERENCE_CASES',pre_count)
    print('PRODUCER_REFERENCE_CASES',prod_count)
    print('PRODUCER_FIELD_COMPARISONS',prod_count*11)
    print('F_SEGMENT_SELECTION_DIFFERENCES',f_diff)
    print('PASS; NO CPU EXECUTION')

if __name__=='__main__':
    import sys
    main(Path(sys.argv[1]))
