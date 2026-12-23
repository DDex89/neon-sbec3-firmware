#!/usr/bin/env python3
"""Check names carried over by tools/port.py against how 05293190AC uses them.

For every name a port carried into an image (not overridden by annotations/hand), compare its use in
that image with its use in the reference: the operands next to it (the value a constant is compared
with, the RAM a value is loaded from or stored to) and, for tables, the input loaded before the
lookup and the RAM the result is stored to. A name whose neighbours or table input/output share
nothing with the reference is printed for review; most are structural differences, some are
mis-pairings (2026-12-23: BattTempHeatFactor, FlexEthanolScale and MisfireLoadScaleDrive on the
128 KiB images).

usage: tools/port_audit.py 04887050 [05293013AC ...]
"""
import glob,os,re,json,collections,sys
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
def lj(p):
    try: return json.load(open(os.path.join(ROOT,p)))
    except FileNotFoundError: return {}
OPS=re.compile(r'^\s{8}([A-Z]+)\s*(.*)$')
def parse(pn):
    L=[]
    for f in sorted(glob.glob(os.path.join(ROOT,'src',pn,'bank*.asm'))): L+=open(f).read().split('\n')
    ins=[]; cur=None
    for l in L:
        m=re.match(r'^([A-Za-z_]\w*):$',l)
        if m and not re.match(r'^L[0-9A-F]{5}$',m.group(1)): cur=m.group(1); continue
        m=OPS.match(l.split(';')[0])
        if m and m.group(1)!='DC' and not l.strip().startswith('dc.'):
            ins.append((cur,m.group(1),m.group(2).strip()))
    return ins
def names_in(op):
    out=[]
    for t in re.findall(r'#?[<>]?([A-Z][A-Za-z0-9_]+)',op):
        if re.fullmatch(r'L[0-9A-F]{5}|[0-9A-F]+|JumpTable_\w+',t): continue
        out.append(t)
    return out
def sig(ins):
    S=collections.defaultdict(lambda:{'rt':collections.Counter(),'nb':collections.Counter(),'in':collections.Counter(),'out':collections.Counter()})
    for i,(r,op,arg) in enumerate(ins):
        ns=names_in(arg)
        for n in ns:
            S[n]['rt'][r]+=1
            for j in (i-1,i+1):
                if 0<=j<len(ins) and ins[j][0]==r:
                    for m in names_in(ins[j][2]):
                        if m!=n: S[n]['nb'][m]+=1
        if op=='LDX' and arg.startswith('#'):
            t=arg[1:]
            # input: last load before within 4 ins; output: first store after JSR within 4
            for j in range(i-1,max(i-5,-1),-1):
                if ins[j][1] in ('LDAA','LDAB','LDD','LDE') and ins[j][0]==r:
                    for m in names_in(ins[j][2]): S[t]['in'][m]+=1
                    break
            for j in range(i+1,min(i+7,len(ins))):
                if ins[j][1] in ('STAA','STAB','STD','STE') and ins[j][0]==r:
                    for m in names_in(ins[j][2]): S[t]['out'][m]+=1
                    break
    return S
def audit(pn,ref):
    img=sig(parse(pn))
    # ported names (not hand)
    hand=set()
    for fn in ('ram.json','labels.json'):
        hand|={v for v in lj(f'annotations/hand/{pn}/{fn}').values() if isinstance(v,str)}
    ht=lj(f'annotations/hand/{pn}/tables.json')
    for part in ('scalars','tables','special'):
        hand|={v['name'] for v in ht.get(part,{}).values()}
    pt=lj(f'annotations/ports/{pn}/tables.json'); pr=lj(f'annotations/ports/{pn}/ram.json')
    ported={}
    for k,v in pr.items():
        if isinstance(v,str) and not k.startswith('_') and v not in hand: ported[v]='ram'
    for part in ('scalars','tables'):
        for k,v in pt.get(part,{}).items():
            if v['name'] not in hand: ported[v['name']]=part
    flags=[]
    for n,kind in ported.items():
        a=img.get(n); b=ref.get(n)
        if not a or not b: continue
        reasons=[]
        if kind=='tables':
            for key in ('in','out'):
                x,y=set(a[key]),set(b[key])
                if x and y and not (x&y): reasons.append(f"{key}: img {sorted(x)[:4]} ref {sorted(y)[:4]}")
        nbx={m for m in a['nb'] if m in ported or m in ref}; nby=set(b['nb'])
        if kind!='tables' and nbx and nby and not (nbx&nby) and len(nbx)<=6:
            reasons.append(f"nb: img {sorted(nbx)[:5]} ref {sorted(nby)[:5]}")
        if reasons: flags.append((n,kind,reasons,sorted(a['rt'])[:3],sorted(b['rt'])[:3]))
    print(pn,len(ported),len(flags))
    for x in flags: print(x)

if __name__=='__main__':
    ref=sig(parse('05293190AC'))
    for pn in sys.argv[1:]: audit(pn,ref)
