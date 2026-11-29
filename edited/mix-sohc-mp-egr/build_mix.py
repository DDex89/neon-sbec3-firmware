#!/usr/bin/env python3
"""R&D: MIX-SOHC-MP-EGR — stock Neon SOHC 05293148AA with the Mopar recipe and EGR on, as a manual
(MT) and an automatic (ATX) calibration. No code changes.

  MT   05293148AA + the Mopar recipe of 05007037-edited variant B (WOT spark from 5007033 vs
       4874157, rev limit cut 7200 / restore 7168 rpm, Mopar WOT/tip-in/knock items of 05007038),
       EGR left on as in the stock image.
  ATX  MT + the automatic option bits of family C + the factory automatic-minus-manual
       difference of family B (05293014AC minus 05293013AC), carried over through the
       instructions that read each value (same-named routines, same order of calibration
       operands). Values already set by the Mopar recipe, surge control (off in the automatic),
       option and header bytes are not carried over; fault descriptors are only reported.
       Park/neutral rev limit as in 05293014AC (cut 6464, restore 6048 rpm).

    FCC_BINS=<folder with 5007033 5007034 5269718 4874157 4874164 .bin> \
        python3 build_mix.py <ROM folder: 05293148AA 05007038 05293013AC 05293014AC> <output folder>

Writes MIX-SOHC-MP-EGR-MT.bin, MIX-SOHC-MP-EGR-ATX.bin (checksum corrected), patch-MT.json,
patch-ATX.json and atx_transfer_log.json (every carried or skipped item with its rule and
confidence). Research images only: not for a vehicle.
"""
import hashlib, json, os, sys, difflib, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', '05007037-edited'))
from calmap import Img, build_map
import build_variants as bv, fcc_eval
SHA = {'05293148AA': '1c39aaef1f4702d2c4aeb1c35612083495a25a243705c62e99df11ba4ecb3951',
       '05007038': '82581758ea9cfbe3f45e01e27b425a1569caa99b6170c1f88fd6cdab9694f651',
       '05293013AC': 'e2cd98527a32d0618d0c3f0bc0b637440d3a10e3447f93a51ae2fff49e539f23',
       '05293014AC': None}
WORD = {'LDD','LDE','LDX','LDY','LDZ','CPD','CPE','CPX','CPY','CPZ','ADDD','ADDE','SUBD','SUBE','ADCD','ADCE','SBCD','SBCE','ANDD','ANDE','ORD','ORE','EORD','EORE','STD','STE','STX','STY','LDS','CPS','EMULS','EDIV'}
def sg(v,signed): return v-256 if signed and v>127 else v
def t2d(d,a):
    n,fl=d[a],d[a+1]; s=bool(fl&0x20)
    return [(d[a+2+2*i], sg(d[a+3+2*i],s)) for i in range(n)], s
def ev2d(pts,x):
    if x<=pts[0][0]: return pts[0][1]
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        if x<=x1: return y0+(y1-y0)*(x-x0)/max(1,(x1-x0))
    return pts[-1][1]
def t3d(d,a,kind):
    r,c,fl=d[a],d[a+1],d[a+2]; s=bool(fl&0x80); p=a+3
    if kind=='3D': ax=list(d[p:p+c]); p+=c
    else: ax=[i*255/(c-1) for i in range(c)]
    v=[[sg(d[p+j*c+i],s) for i in range(c)] for j in range(r)]
    return r,c,s,ax,v,p
def ev3d(t,pos,x):
    r,c,s,ax,v,p=t
    if x<=ax[0]: i,fc=0,0.0
    elif x>=ax[-1]: i,fc=c-2,1.0
    else:
        i=max(k for k in range(c-1) if ax[k]<=x); fc=(x-ax[i])/max(1,(ax[i+1]-ax[i]))
    pr=pos*(r-1)/256; j=min(int(pr),r-2); fr=pr-j
    top=v[j][i]+(v[j][i+1]-v[j][i])*fc; bot=v[j+1][i]+(v[j+1][i+1]-v[j+1][i])*fc
    return top+(bot-top)*fr
def clamp(v,signed): return max(-128,min(127,round(v))) if signed else max(0,min(255,round(v)))
SENT={0x00,0xFF,0xFE}


def diffsets():
    read = collections.defaultdict(list)
    for a, i in Bm.an.insn.items():
        v = dict(i.vals)
        if i.mode == 'EXT' and 'hhll' in v: read[v['hhll']].append(a)
    owner = {}
    for a, t in Bm.tab.items():
        for k in range(a, a + t['size']): owner[k] = a
    diff = [i for i in range(0x20000) if Bm.d[i] != Ba.d[i]]
    return {'consts': [x for x in diff if x not in owner and x in read],
            'other': [x for x in diff if x not in owner and x not in read],
            'owner_tabs': sorted({owner[x] for x in diff if x in owner})}

def run(target, protected):
    """target: bytearray starting as the MT image; protected: set of addresses set by the MP recipe."""
    log=[]; touched=set()
    # --- option bits (family C meaning matched by routine usage) ---
    opt=[(0x324,1,1,'automatic transmission (EquipmentFlags bit 5 at reset)','B Options0325.5 / factory ATX'),
         (0x324,3,0,'manual transmission flag off','B Options0325.5'),
         (0x32E,4,0,'surge spark control off','B Options0323.2 (SurgeControl)'),
         (0x32E,7,1,'per-event spark on (EventSparkControl)','B Options0323.7'),
         (0x32F,6,1,'GearStateUpdate branch','B Options0324.6')]
    for a,b,v,txt,src in opt:
        old=target[a]; target[a]=(old&~(1<<b))|(v<<b); touched.add(a)
        log.append(dict(kind='option',c='$%04X.%d'%(a,b),name=txt,b=src,c_old=old>>b&1,c_new=v,rule='option',conf='high' if a==0x324 else 'medium'))
    # word-sized constants
    mnem={}; rout={}
    for name,lst in Bm.refs.items():
        for mn,tgt,ia in lst:
            if tgt[0]=='C': mnem.setdefault(tgt[1],mn.split()[0]); rout.setdefault(tgt[1],name)
    s=diffsets()
    done=set()
    for x in sorted(s['consts']):
        if x in done: continue
        if 0x0300<=x<0x0360 or 0x3E00<=x<0x3E20:   # header, option bytes (set bit by bit above), checksum target
            log.append(dict(kind='const',b='$%04X'%x,name='header, option byte or checksum',rule='not transferred',conf='-')); continue
        if ('C',x) not in mp:
            log.append(dict(kind='const',b='$%04X'%x,name=Bm.nm.labels.get(x,''),routine=rout.get(x,''),rule='not mapped',conf='-')); continue
        cx=mp[('C',x)][0][1]; w=mnem.get(x) in WORD
        n=2 if w else 1
        for k in range(n): done.add(x+k)
        bm=int.from_bytes(Bm.d[x:x+n],'big'); ba=int.from_bytes(Ba.d[x:x+n],'big'); cv=int.from_bytes(target[cx:cx+n],'big')
        if rout.get(x,'').startswith('Surge'):
            log.append(dict(kind='const',b='$%04X'%x,c='$%04X'%cx,name=C.nm.labels.get(cx,''),routine=rout.get(x,''),rule='not transferred: surge control is off in the automatic',conf='-')); continue
        if any(cx+k in protected for k in range(n)):
            log.append(dict(kind='const',b='$%04X'%x,c='$%04X'%cx,name=C.nm.labels.get(cx,''),bm=bm,ba=ba,c_old=cv,c_new=cv,rule='kept: set by the Mopar recipe',conf='-')); continue
        lim=(1<<(8*n))-1; cname=C.nm.labels.get(cx,'') or Bm.nm.labels.get(x,'')
        sent=(lambda v: v in (0, lim, lim-1))
        if cv==bm: nv,rule,conf=ba,'C equals B manual: take B automatic','high'
        elif cv==ba: nv,rule,conf=cv,'C already equals B automatic','high'
        elif sent(ba) or sent(bm): nv,rule,conf=ba,'B manual or automatic value is a disable/limit value: take B automatic','medium'
        elif any(k in cname for k in ('Coolant','Temp')):
            nv=max(0,min(lim,cv+ba-bm)); rule,conf='temperature: add the B automatic-minus-manual difference','low'
        else:
            nv=max(1 if cv else 0,min(lim,round(cv*ba/bm))); rule,conf='scale by the B automatic/manual ratio','low'
        target[cx:cx+n]=nv.to_bytes(n,'big'); touched.update(range(cx,cx+n))
        log.append(dict(kind='const',b='$%04X'%x,c='$%04X'%cx,name=cname,routine=rout.get(x,''),bm=bm,ba=ba,c_old=cv,c_new=nv,rule=rule,conf=conf,width=n))
    # --- tables ---
    cbyname={t['name']:a for a,t in C.tab.items()}
    for ta in s['owner_tabs']:
        tb=Bm.tab[ta]; name=tb['name']
        if ('T',ta) in mp: ca=mp[('T',ta)][0][1]; how='by reading instruction'
        elif name in cbyname and not name.startswith('Tab'): ca=cbyname[name]; how='by name'
        else:
            log.append(dict(kind='table',b='$%04X'%ta,name=name,rule='not mapped',conf='-')); continue
        if name=='FaultTable' or C.tab[ca]['name']=='FaultTable':
            log.append(dict(kind='table',b='$%04X'%ta,c='$%04X'%ca,name=name,rule='fault descriptors: handled separately',conf='-')); continue
        tc=C.tab[ca]; kind=tb['kind']
        if name.startswith('Surge') or tc['name'].startswith('Surge'):
            log.append(dict(kind='table',b='$%04X'%ta,c='$%04X'%ca,name=name,rule='not transferred: surge control is off in the automatic',conf='-')); continue
        if any(k in protected for k in range(ca,ca+tc['size'])):
            log.append(dict(kind='table',b='$%04X'%ta,c='$%04X'%ca,name=tc['name'],rule='kept: set by the Mopar recipe',conf='-')); continue
        bm=bytes(Bm.d[ta:ta+tb['size']]); ba=bytes(Ba.d[ta:ta+Ba.tab.get(ta,tb)['size']]); cc=bytes(target[ca:ca+tc['size']])
        if tc['kind']!=kind:
            log.append(dict(kind='table',b='$%04X'%ta,c='$%04X'%ca,name=name,rule='different table kinds, skipped',conf='-')); continue
        if cc==bm and len(ba)==len(bm):
            target[ca:ca+len(ba)]=ba; rule,conf='C equals B manual: take B automatic','high'
        elif kind in ('2D','2Dr'):
            pm,sgn=t2d(Bm.d,ta); pa,_=t2d(Ba.d,ta); pc,sc=t2d(target,ca)
            for i,(x,y) in enumerate(pc):
                target[ca+3+2*i]=clamp(y+ev2d(pa,x)-ev2d(pm,x),sc)&0xFF
            rule,conf='add the B automatic-minus-manual curve at the C points','medium'
        elif kind in ('3D','3Dn'):
            m3=t3d(Bm.d,ta,kind); a3=t3d(Ba.d,ta,kind); c3=t3d(target,ca,tc['kind'])
            r,c,s3,ax,v,p=c3
            for j in range(r):
                pos=min(255,j*256/(r-1))
                for i in range(c):
                    target[p+j*c+i]=clamp(v[j][i]+ev3d(a3,pos,ax[i])-ev3d(m3,pos,ax[i]),s3)&0xFF
            rule,conf='add the B automatic-minus-manual map at the C cells','medium'
        else:
            log.append(dict(kind='table',b='$%04X'%ta,c='$%04X'%ca,name=name,rule='table kind %s: skipped'%kind,conf='-')); continue
        touched.update(range(ca,ca+tc['size']))
        log.append(dict(kind='table',b='$%04X'%ta,c='$%04X'%ca,name=tc['name'],how=how,rule=rule,conf=conf,
                        changed=sum(1 for k in range(tc['size']) if target[ca+k]!=cc[k])))
    # --- fault descriptors: same P-code rows, attribute byte (+3) as in B automatic ---
    def rows(d,a,n=208):
        return [(a+10*i, d[a+10*i:a+10*i+10]) for i in range(n)]
    fb=[t for t in Bm.tab if Bm.tab[t]['name']=='FaultTable'][0]; fc=[t for t in C.tab if C.tab[t]['name']=='FaultTable'][0]
    cr={bytes(r[6:8]):(ad,r) for ad,r in rows(target,fc)}
    for (ad,rm),(_,ra) in zip(rows(Bm.d,fb),rows(Ba.d,fb)):
        if rm==ra: continue
        code=bytes(ra[6:8]); pc='P%02X%02X'%(code[0],code[1])
        if code in cr and code!=b'\x00\x00':
            cad,crow=cr[code]
            if rm[3]!=ra[3]:
                log.append(dict(kind='fault',name=pc,b='$%04X'%ad,c='$%04X'%cad,bm=rm[3],ba=ra[3],c_old=target[cad+3],c_new=target[cad+3],rule='not changed: enabled in B automatic (attributes %02X->%02X); B has a different transmission, decide separately'%(rm[3],ra[3]),conf='-'))
        else:
            log.append(dict(kind='fault',name=pc,b='$%04X'%ad,rule='no row with this P-code in C',conf='-'))
    return log, touched


def patch(base, new):
    return {'%05X' % i: [base[i], new[i]] for i in range(len(base)) if base[i] != new[i]}


if __name__ == '__main__':
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    for pn, h in SHA.items():
        d = open(os.path.join(src, pn + '.bin'), 'rb').read()[:0x20000]
        assert h is None or hashlib.sha256(d).hexdigest() == h, pn
    Bm, Ba, C = Img('05293013AC', src), Img('05293014AC', src), Img('05293148AA', src)
    mp, st = build_map(Bm, C)
    bv.F = fcc_eval.load()
    c038 = open(os.path.join(src, '05007038.bin'), 'rb').read()[:0x20000]
    MT = bytearray(C.d); lg = {'clamped': {}}
    bv.move_spark(MT, bv.WTS, 'wot', 'mop_sohc', 'stk_sohc', lg, 'WotSpark')
    bv.set_rev(MT, 7200, 7168)
    prot = set(range(bv.WTS, bv.WTS + 3 + 17 + 153)) | {0x161E, 0x161F, 0x1620, 0x1621}
    for name, lo, hi in bv.MOPAR_ITEMS:
        MT[lo:hi] = c038[lo:hi]; prot |= set(range(lo, hi))
    assert MT[bv.EGR_MAP_MIN_RPM] == 2          # EGR stays on, as in the stock SOHC image
    ATX = bytearray(MT)
    log, touched = run(ATX, prot)
    ATX[0x1621], ATX[0x1620] = Ba.d[0x110E], Ba.d[0x110D]   # P/N cut / restore of 05293014AC
    log.append(dict(kind='const', b='$110D/$110E', c='$1620/$1621', name='RevLimitAlt (park/neutral)',
                    c_new='%d / %d rpm' % (ATX[0x1620] * 32, ATX[0x1621] * 32), rule='05293014AC values', conf='high'))
    bv.fix_sum(MT); bv.fix_sum(ATX)
    for tag, d in (('MT', MT), ('ATX', ATX)):
        open(os.path.join(out, 'MIX-SOHC-MP-EGR-%s.bin' % tag), 'wb').write(d)
        p = patch(C.d, d)
        json.dump({'base': '05293148AA', 'bytes_changed': len(p), 'sha256': hashlib.sha256(d).hexdigest(), 'changes': p},
                  open(os.path.join(out, 'patch-%s.json' % tag), 'w'), indent=0)
        print('%s: %d bytes changed from 05293148AA, sha256 %s' % (tag, len(p), hashlib.sha256(d).hexdigest()[:16]))
    json.dump(log, open(os.path.join(out, 'atx_transfer_log.json'), 'w'), indent=1)
    cnt = collections.Counter((e['kind'], e['conf']) for e in log)
    print('ATX transfer log:', dict(sorted(cnt.items())))
