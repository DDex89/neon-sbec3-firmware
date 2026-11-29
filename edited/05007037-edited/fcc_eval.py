"""Steady-state warm-engine evaluator for 1995 Neon FCC (68HC11) calibrations.

Fuel: (MAP - MAPMIN) x DFPART / 2 x (1 + PRTTBL / 256), times the WOT factor
(256 - WOTENR x WOTMUL / 256) x (256 + WOTENR) / 65536 at WOT (neon-fcc-firmware,
docs/en/engine_control.md). Spark: HOTMRP or WOTMRP in degrees. Axes through RPMSCL and
MAPHI / MAPWOT. Addresses are B4CC; B559 images are shifted by the code-base map.
The FCC images are read from the folder in $FCC_BINS (default ./fcc).
"""
import os
F=os.environ.get('FCC_BINS','fcc')
FILES={'mop_sohc':F+'/5007033.bin','mop_dohc':F+'/5007034.bin',
       'stk_dohc_b':F+'/5269718.bin','stk_sohc':F+'/4874157.bin','stk_dohc':F+'/4874164.bin'}
BASE={'mop_sohc':'B4CC','mop_dohc':'B4CC','stk_dohc_b':'B4CC','stk_sohc':'B559','stk_dohc':'B559'}
RUNS=[(0xB800,0xC983,0),(0xC983,0xCB37,4),(0xCB37,0xDFF8,6)]
A=dict(PRTTBL=0xBEC9,WOTENR=0xC0CA,WOTMUL=0xC27D,HOTMRP=0xB829,WOTMRP=0xBAE6,DFPART=0xBEB8,
       MAPMIN=0xBEB9,MAPFAC=0xBEBA,MAPHI=0xCEEB,MAPWOT=0xCEFE,RPMSCL=0xCF5D,REVLMT5=0xC571,REVLMT6=0xC572)
class Img:
    def __init__(s,k):
        d=open(FILES[k],'rb').read(); s.k=k; s.base=BASE[k]
        s.d=d if len(d)==0x10000 else bytes(0x10000-len(d))+d
    def ad(s,a):
        if s.base=='B4CC': return a
        for lo,hi,dl in RUNS:
            if lo<=a<hi: return a+dl
        raise ValueError(hex(a))
    def b(s,n): return s.d[s.ad(A[n])]
    def curve(s,n,x):
        a=s.ad(A[n]); cnt=s.d[a]; p=a+1; pts=[]
        for i in range(cnt-1): pts.append((s.d[p],s.d[p+1],(s.d[p+2]<<8)|s.d[p+3])); p+=4
        xl,yl=s.d[p],s.d[p+1]
        if x<=pts[0][0]: return pts[0][1]
        for (x0,y0,sl),nx in zip(pts,[q[0] for q in pts[1:]]+[xl]):
            if x<nx: return min(255,y0+(x-x0)*sl/256)
        return yl
    def t3(s,n,row,col):
        a=s.ad(A[n]); r,c,fl=s.d[a],s.d[a+1],s.d[a+2]
        v=lambda j,i:(lambda x:x-256 if fl&0x80 and x>127 else x)(s.d[a+3+j*c+i])
        pr=row*(r-1)/256; pc=col*(c-1)/256; j=min(int(pr),r-2); i=min(int(pc),c-2); fr=pr-j; fc=pc-i
        top=v(j,i)+(v(j,i+1)-v(j,i))*fc; bot=v(j+1,i)+(v(j+1,i+1)-v(j+1,i))*fc
        return top+(bot-top)*fr
    def fuel(s,rpm32,mp,wot):
        air=max(0,mp-s.b('MAPMIN'))*s.b('DFPART')/2
        pt=s.t3('PRTTBL',s.curve('MAPHI',mp),s.curve('RPMSCL',rpm32))
        pw=air*(1+pt/256)
        if wot:
            tef=s.t3('WOTENR',s.curve('MAPWOT',mp),s.curve('RPMSCL',rpm32)); W=s.b('WOTMUL')
            pw*=(256-tef*W/256)*(256+tef)/65536
        return pw
    def spark(s,rpm32,mp,wot):
        return s.t3('WOTMRP' if wot else 'HOTMRP',s.curve('MAPHI',mp),s.curve('RPMSCL',rpm32))/2
I={}
def load():
    for k in FILES: I[k]=Img(k)
    return I
if __name__=='__main__':
    load()
    for k,m in I.items():
        print(k, 'DFPART',m.b('DFPART'),'MAPMIN',m.b('MAPMIN'),'WOTMUL',m.b('WOTMUL'),'REV',m.b('REVLMT5')*32,m.b('REVLMT6')*32,
              'RPMSCL',[m.curve('RPMSCL',x) for x in (17,26,47,63,100,203)],'MAPHI',[m.curve('MAPHI',x) for x in (32,112,240)])
