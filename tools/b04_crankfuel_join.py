"""B04 original late join extension through CrankFuel return; offline only."""
# Derived from exact b04_late_join.py blob db5570cce0b07e1877dab8c170fbd84ff3824473.
# The previously accepted prefix and its accounting are preserved.
from pathlib import Path
from hashlib import sha1, sha256
from collections import Counter
import json, sys
from cpu16 import decode
from cpu16sim import CPU
from b04_crankfuel_join_observer import admit, observe
PINS={'cpu16sim.py':'6d3b53e241085d4f686af59a06cb5a3c05315d37','cpu16.py':'9da4a5068bda97cd35f7b0f7556c166edeee2085','cpu16_isa.json':'7cc7427ae08bd042e4ec007aab8f3458257d5742'}
ROMS={'37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd':'AI','936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3':'AJ','f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea':'F','0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4':'G'}
B=0xf8000; END=B+4096; IO=0xf9012
class Bench(CPU):
    def rb(self,a):
        a &= 0xfffff
        assert a<self.rom_size or B<=a<END or a==IO,('read guard',hex(a))
        return super().rb(a)
    def wb(self,a,v):
        a &= 0xfffff
        assert B<=a<END,('write guard',hex(a))
        return super().wb(a,v)
def interp(t,x):
    if x<=t[0][0]:return t[0][1]
    if x>=t[-1][0]:return t[-1][1]
    for (a,b),(c,d) in zip(t,t[1:]):
        if a<=x<=c:return b+(1 if d>=b else -1)*((x-a)*abs(d-b)//(c-a))
    raise AssertionError(x)
def run(n,r):
    admit(n,r)
    g=int(n=='G');d=0x3e*g
    start,join,call,skip=[x+d for x in (0xd83c,0xd8d6,0xd96e,0xd972)]
    ts=[x+d for x in (0xd85e,0xd878,0xd888,0xd8b2)]
    aux=[x+d for x in (0xd8ee,0xd928,0xd93c)]
    assert all(decode(r,p).target()==0xc08e for p in ts+aux)
    hot,cold,init2,init,acp,btp=[decode(r,p+d).vals[0][1] for p in (0xd850,0xd85a,0xd874,0xd884,0xd8ea,0xd91a)]
    assert (hot,cold,init2,init)=={'AI':(0x7057,0x7047,0x1534,0x57d),'AJ':(0x7057,0x7047,0x1534,0x57d),'F':(0x7057,0x7047,0x15c0,0x609),'G':(0x705b,0x704b,0x1a5f,0x583)}[n]
    assert [r[decode(r,p+d).vals[0][1]] for p in (0xd83c,0xd844,0xd84a,0xd890,0xd898,0xd89e,0xd8c2,0xd8cc,0xd8d6,0xd8de,0xd8e4,0xd90e,0xd914)]==[174,253,26,174,253,26,255,255,224,251,3,250,5]
    assert not(r[0x330]&5 or r[0x333]&0x40 or r[0x33d]&8)
    def table(p):
        assert r[p+1]==0x80
        t=list(zip(r[p+2:p+2+2*r[p]:2],r[p+3:p+2+2*r[p]:2]));assert all(a<c for (a,b),(c,d) in zip(t,t[1:])) or (p==init and not g and t==[(255,255)]*8);return t
    T={p:table(p) for p in (hot,cold,init2,init,acp,btp)}
    assert T[hot]==[(66,255),(87,241),(197,181),(255,141)]
    assert T[cold]==[(0,211),(83,171),(215,120),(230,110),(241,100),(246,94),(255,73)]
    assert T[acp]==[(9,0),(240,255)] and T[btp]==[(0,213),(47,173),(75,158),(100,148),(130,138),(160,128),(189,118),(222,103),(241,88),(255,71)]
    assert decode(r,0xc1a0).vals[0][1]==0xc5d and decode(r,call).mn=='JSR'
    # Reuse the independently defined isolated-stage oracles, not the observed RAM.
    e3target=decode(r,call).target()
    assert decode(r,e3target+0xe).mn=='LDX' and decode(r,e3target+0x42).mn=='LDX'
    def e3table(p):
        assert r[p+1]==128 and 1<=r[p]<=16
        q=list(zip(r[p+2:p+2+2*r[p]:2],r[p+3:p+2+2*r[p]:2]));assert all(a<c for (a,b),(c,d) in zip(q,q[1:]));return q
    e3p1=e3table(decode(r,e3target+0xe).vals[0][1]);e3p2=e3table(decode(r,e3target+0x20).vals[0][1]);e3copy=decode(r,e3target+0x42).vals[0][1]
    assert bool(r[0x331]&128)==bool(g)
    f=n=='F';aj=n=='AJ';event=0xda2a if g else 0xd9f6;dt=0xdac0 if g else 0xda92 if f else 0xda8c;end=dt+4
    charge_site=0xd988+d;charge_lookup=0x2c6e4+0x88*g
    charge_table=0x7089+42*g;charge_pts=[(110,239),(128,233),(143,228),(158,223),(171,218)]
    assert r[charge_table:charge_table+12]==bytes([5,128]+[a for p in charge_pts for a in p])
    assert decode(r,charge_site).target()==0x2c6de+0x88*g
    assert [r[decode(r,p+d).vals[0][1]] for p in (0xd978,0xd990,0xd9a4,0xd9c0,0xd9c4)]==[5,0,128 if g else 5,3,92]
    assert [r[decode(r,p+0x88*g).vals[0][1]] for p in (0x2c6e8,0x2c6ec,0x2c6fa)]==[0 if g else 4,7,211]
    hook=0xda66 if g else 0xda32;lp=0xdab8 if g else 0xda8a if f else 0xda84;event_table=0x199f if g else 0x1500 if f else 0x1474
    event_pts=[(255,0)] if g else [(121,224),(144,1)] if aj else [(121,224),(138,59),(155,1)]
    assert r[event_table:event_table+2+2*len(event_pts)]==bytes([len(event_pts),128]+[a for p in event_pts for a in p])
    assert r[0x333]&0x80 and not r[0x32b]&0x80 and not r[0x32c]&0x40
    assert decode(r,hook).target()==0x3d000 and decode(r,0x3d000).mn=='RTS' and decode(r,lp).target()==0xc08e
    assert r[decode(r,event+8).vals[0][1]]==26 and decode(r,dt).target()==0x1001c and decode(r,dt).size==4
    dv=0xa56 if g else 0xa51;dp=0xb74 if g else 0xb76 if f else 0xaea
    dt_pts=[(97,100),(113,71),(194,28),(227,21),(255,15)] if g else [(97,94),(145,54),(195,31),(227,23),(255,18)]
    assert r[dp:dp+12]==bytes([5,128]+[a for p in dt_pts for a in p])
    assert r[0x1001e:0x10020]==dv.to_bytes(2,'big') and r[0x10022:0x10024]==dp.to_bytes(2,'big')
    assert sha256(r[0xc08e:0xc1a8]).hexdigest()=='bdc350aae931e546593b2a83d0654b384ad3eeb404e82feee4497be4772b6f9a'
    print('TABLES',n,json.dumps(T,separators=(',',':')))
    def word(ex,p,v):ex[p:p+2]=v.to_bytes(2,'big')
    def advance(c,stop):
        s=c.steps;trace=[]
        while (pc:=(c.pk<<16)|c.pc)!=stop:
            assert c.steps-s<1500,(n,hex(pc),hex(stop))
            trace.append((pc,c.a,c.ix));c.step(pc)
        return trace,c.steps-s
    counts=Counter();out=sha256()
    # Selected joint boundary vectors, not exhaustive. Four range selections,
    # two retained markers, four RAM patterns. No EEPROM transaction.
    vectors=[(25,253,2,4),(26,252,3,5),(66,66,9,47),(67,65,10,48),(252,26,240,250),(253,25,251,251),(0,255,0,255),(255,0,255,0)]
    def temp(x,m):return interp(T[cold if m else hot],x) if 26<=x<253 else 174
    def chk(c,ex,mode,stage):
        assert c.mem[B:END-32]==ex[:-32],(n,stage,[(hex(i),a,b) for i,(a,b) in enumerate(zip(c.mem[B:END-32],ex[:-32])) if a!=b][:10])
        assert c.mem[:len(r)]==r and c.sp==0x8ffe and c.ccr()&0xe0==0xe0 and c.reg20('Z')==B and c.mem[IO]==mode
    for seed in (0,0x55,0xaa,0xff):
      for marker in (0x4ab5,0x4ab6):
       for mode in (0,8,16,24):
        for v,(er,ar,ac,bt) in enumerate(vectors):
            c=Bench(r);c.mem[B:END]=bytes([seed])*4096;c.ram_word(6,marker)
            for off,x in ((0xa6c+4*g,er),(0xa61+5*g,ar),(0xa87+4*g,ac),(0xa59+5*g,bt)):c.ram_byte(off,x)
            # All downstream stimulus is present at the sole initial setup.
            raw=(0,3,88,89,92,127,250,255)[v];old=(seed+17*v+mode)%256;baro=(0,127,128,255,1,126,129,254)[v];cr=(seed+31*v)%256;battery=(0,97,113,145,194,227,254,255)[v]
            for p,x in ((0xa74+4*g,raw),(0xb,old),(0xc,baro),(0xea,cr),(dv,battery)):c.ram_byte(p,x)
            c.mem[IO]=mode;ex=bytearray(c.mem[B:END]);c.jump(start);calls=[]
            while (pc:=(c.pk<<16)|c.pc)!=join:
                assert c.steps<1000,(n,hex(pc))
                if pc in ts:calls.append((pc,c.ix,c.a))
                c.step(pc)
            et,at=temp(er,mode&8),temp(ar,mode&16);v2,v1=interp(T[init2],et),interp(T[init],et)
            exp=([(ts[0],cold if mode&8 else hot,er)] if 26<=er<253 else [])+[(ts[1],init2,et),(ts[2],init,et)]+([(ts[3],cold if mode&16 else hot,ar)] if 26<=ar<253 else [])
            assert calls==exp,(n,calls,exp)
            for off in (0xa6a,0xa6e,0xa6d,0xa68):ex[off+4*g]=et
            ex[0xa62+5*g]=ex[0x803]=at;ex[0xa6b+4*g]=v2;ex[0xc00]=v1;ex[0xc5d]=at if 26<=ar<253 else v1
            ex[0x6c7]|=8 if et==at==255 else 0
            chk(c,ex,mode,'temperature');s1=c.steps;h1=sha256(c.mem[B:END]).hexdigest();nc=len(calls)
            # Continue the same instance. No jumps, reset, memory or register writes by harness.
            calls=[]
            while (pc:=(c.pk<<16)|c.pc) not in (call,skip):
                assert c.steps-s1<1000,(n,hex(pc))
                if pc in aux:calls.append((pc,c.ix,c.a))
                c.step(pc)
            av=3<=ac<251;bv=5<=bt<=250;a=interp(T[acp],ac) if av else 224;b=interp(T[btp],bt) if bv else 190
            exp=([(aux[0],acp,ac)] if av else [])+([(aux[1],btp,bt)] if bv else [])
            assert calls==exp,(n,calls,exp)
            ex[0xa88+4*g]=a;ex[0xa5a+5*g]=ex[0xa5e+5*g]=b
            if marker==0x4ab6:ex[0x194]=b
            if av:ex[0xc5d]=a
            if bv:ex[0xc5d]=b
            assert pc==(call if marker==0x4ab6 else skip)
            chk(c,ex,mode,'auxiliary');h2=sha256(c.mem[B:END]).hexdigest()
            s2=c.steps-s1;aux_count=len(calls);take=pc==call
            # No harness writes or register reset after start. Advance original caller.
            if take:
                tr,s3=advance(c,skip)
                assert sum(p==e3target for p,_,_ in tr)==1 and sum(p==0xc08e for p,_,_ in tr)==1+g
                ex[0x19]=0x80;ex[0x17]=0x40;ex[0x18]=255;ex[0x2a]=ex[0xc5d]=interp(e3p1,baro)
                if g:
                    ex[0xf0]=ex[0xc5d]=interp(e3p2,baro);ex[0xf2]=8;ex[0x1a:0x22]=ex[0x22:0x2a]=r[e3copy:e3copy+8]
            else:s3=0
            chk(c,ex,mode,'E3-return-or-skip');h3=sha256(c.mem[B:END]).hexdigest()
            tr,s4=advance(c,event)
            assert [(p,a,x) for p,a,x in tr if p==charge_lookup]==[(charge_lookup,b,charge_table)]
            assert [(p,a) for p,a,x in tr if p==charge_site]==[(charge_site,b)]
            prev=(old+3)%256;closed=prev if prev<92 else min(92,(raw+6)%256);above=max(0,raw-closed);charge=max(211,interp(charge_pts,b)-(0 if g else 4));newbaro=baro if g or baro>=128 else 240
            word(ex,0x452+6*g,1250);ex[0xdb9-8*g]=charge;ex[0xc03]=0;word(ex,0xc04,65535);ex[0xc02]|=16
            ex[0x42f+6*g]=128 if g else 5;ex[0x434+6*g]=100;ex[0xa70+4*g]=ex[0xa72+4*g]=raw;ex[0xb]=closed;ex[0xa75+4*g]=above;ex[0xc30]|=128 if above else 0;ex[0xc]=newbaro;ex[0xc5d]=interp(charge_pts,b)
            chk(c,ex,mode,'TPS/BARO');h4=sha256(c.mem[B:END]).hexdigest()
            tr,s5=advance(c,dt)
            assert [(p,a,x) for p,a,x in tr if p==lp]==[(lp,et,event_table)] and sum(p==hook for p,_,_ in tr)==1
            off=8*g;word(ex,0xd90-off,0xd00);word(ex,0xd92-off,0x7300)
            for a0 in (0xd82,0xd84,0xd8a,0xd8c):word(ex,a0-off,0xffff)
            for a0 in (0xd80,0xd88):word(ex,a0-off,0x8000)
            if f:ex[0xea]=cr&3
            if et>=88:ex[0x774]|=16
            ex[0x7c4]=ex[0xc5d]=interp(event_pts,et)
            chk(c,ex,mode,'event');h5=sha256(c.mem[B:END]).hexdigest()
            tr,s6=advance(c,end)
            assert sum(p==0x1001c for p,_,_ in tr)==1 and sum(p==0xc08e for p,_,_ in tr)==1
            y=interp(dt_pts,battery);ex[0xc5d]=y;word(ex,0x80a,y*8)
            chk(c,ex,mode,'deadtime-return');assert c.d==y*8;h6=sha256(c.mem[B:END]).hexdigest()
            row=f'PASS {n} {seed:02X} {marker:04X} {mode:02X} {v} {s1} {s2} {s3} {s4} {s5} {s6} {end:05X} {h1} {h2} {h3} {h4} {h5} {h6}'
            print(row);out.update((row+'\n').encode());counts.update(cases=1,steps=c.steps,joins=4+int(take),checkpoints=6,lookups=nc+aux_count+3+int(take)*(1+g),call_gate=int(take),skip=int(not take),temp_steps=s1,aux_steps=s2,e3_steps=s3,tps_steps=s4,event_steps=s5,deadtime_steps=s6)
            # Continue original execution from the confirmed CalcDeadTime return.
            counts.update(observe(n,r,c,f'{seed:02X}-{marker:04X}-{mode:02X}-{v}'))
    prior={'AI':(112806,'7a967832914f630a9c01158bb2a950df9e89cc17a5777a6cf3ddede60e461942'),'AJ':(112278,'9b57af632720ce41caed1b84c6945fa760b5b7766fdf8da756f9791cec5f2228'),'F':(113574,'a5fa83228f5fd9b0707c2d475dabd60c200c9941172c40556746f66b6e97d45a'),'G':(135750,'d626e0a5ac1ee71c51ea03c68b6985c5569ac56799a41b14ae9decd552a70e00')}
    assert (counts['steps'],out.hexdigest())==prior[n],('prefix regression',n,counts['steps'],out.hexdigest())
    print('ROM TOTAL',n,json.dumps(counts,sort_keys=True),out.hexdigest());return counts

def main():
    print('Python',sys.version.split()[0]);print('MODE offline temperature through original CrankFuel return; no EEPROM or hardware')
    extra_pins={"b04_late_join.py":"db5570cce0b07e1877dab8c170fbd84ff3824473","b04_crankfuel_join_observer.py":"b03947f4326ac186af9f1f0e6d9906ebd8c5c021","b04_crankfuel_preflight.py":"5c8333e2aaaffacb3b5c3cadf9b4bd3b96c1c4ac","b04_crankfuel_producer_oracle.py":"84ae014a6d21c3eff26b4b6f9bcfd6ab8669d097","b04_crankfuel_lookup2d_native.py":"abe65ec5f73e0264aa75f3b1a4226c386c96ad84","b04_lookup3d_native.py":"c53d8d35a1e539cc943c57fa3e8a1da18a39b116","b04_crankfuel_tail_native.py":"44b31fecb283e77c95703c8385dd6b51c371d37f"}
    for n,h in {**PINS,**extra_pins}.items():
        b=Path(__file__).with_name(n).read_bytes();assert sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==h;print('PIN',n,h)
    images={}
    for p in sorted(Path(sys.argv[1]).iterdir()):
        if p.is_file() and p.stat().st_size==262144:
            r=p.read_bytes();h=sha256(r).hexdigest()
            if h in ROMS:assert ROMS[h] not in images;images[ROMS[h]]=r;print('ROM',ROMS[h],h)
    assert set(images)==set(ROMS.values());total=Counter()
    for n,r in sorted(images.items()):total.update(run(n,r))
    assert total['cases']==total['crankfuel_cases']==1024
    assert total['crankfuel_calc']+total['crankfuel_early_zero']+total['crankfuel_early_retain']==1024
    print('TOTAL',json.dumps(total,sort_keys=True));print('JOIN_SCRIPT_PASS')
if __name__=='__main__':main()
