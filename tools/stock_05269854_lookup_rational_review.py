"""Independent rational arithmetic review of nominal synthetic interpolation."""
from fractions import Fraction
from collections import Counter
from pathlib import Path
from hashlib import sha256
import json
import argparse
from stock_05269854_lookup_nominal import CPU, RawFrameCPU, ENTRY, END, TABLE, EXCERPT_SHA, fixtures, expected

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('excerpt',type=Path)
args=parser.parse_args()
fragment=args.excerpt.read_bytes()
assert len(fragment)==END-ENTRY
assert sha256(fragment).hexdigest()==EXCERPT_SHA
result={}
for cls in (CPU,RawFrameCPU):
    c=Counter()
    for xs, vals in fixtures():
        ys=[v-128 for v in vals]
        table=bytes([len(xs),0x20]+[v for x,y in zip(xs,ys) for v in (x,y&255)])
        image=bytearray(END)
        image[ENTRY:END]=fragment
        image[TABLE:TABLE+len(table)]=table
        cpu=cls(image,0x800)
        for x in range(256):
            if x<=xs[0]:
                q=Fraction(ys[0]); start=ys[0]
            elif x>=xs[-1]:
                q=Fraction(ys[-1]); start=ys[-1]
            else:
                i=next(i for i in range(len(xs)-1) if xs[i]<=x<xs[i+1])
                left,right=xs[i:i+2]; a,b=ys[i:i+2]
                q=Fraction(a*(right-x)+b*(x-left),right-left); start=a
            ref=start+int(q-start)
            assert ref==expected(x,xs,ys)
            cpu.reset_regs();cpu.a,cpu.ix,cpu.e,cpu.iy=x,TABLE,0x1357,0x2468
            cpu.call(ENTRY,max_steps=500)
            actual=cpu.a if cpu.a<128 else cpu.a-256
            c['cases']+=1
            c['reference_matches']+=1
            c['delta_trunc_mismatch']+=actual!=ref
            c['absolute_trunc_mismatch']+=actual!=int(q)
            c['nearest_mismatch']+=actual!=round(q)
            lo=q.numerator//q.denominator
            hi=-((-q.numerator)//q.denominator)
            c['outside_floor_ceil']+=not lo<=actual<=hi
            c['error_gt_one']+=abs(actual-q)>1
            c['exact_rational_cases']+=q.denominator==1
            c['exact_rational_mismatch']+=q.denominator==1 and actual!=q
    result[cls.__name__]=dict(c)
print(json.dumps(result,indent=2))
