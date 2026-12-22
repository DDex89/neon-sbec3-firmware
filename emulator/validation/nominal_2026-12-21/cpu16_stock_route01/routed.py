"""G05 opt-in 05032017AA fixture. Python 3, pass G04 inner gate.zip.
Trace-driven MMIO only. Host schedules completion, IRQ acceptance and ADC inputs.
No automatic arbitration, physical timing or production map admission.
"""
import hashlib, json, sys, zipfile
from collections import Counter

class Routed:
    def __init__(self):
        self.mem = {}
        self.samples = [128]*8
        self.commanded = False
        self.busy = self.done = False

    def write(self, a, v, codes=None):
        if not 0 <= v <= 255:
            raise ValueError(v)
        if a == 0xff70d:
            self.samples = [128]*8 if self.mem[0xffa19]&224 else list(codes)
            self.commanded = True
        elif a == 0xffc1a and v&128:
            if self.busy or self.word(0xffc1c) != 0x8f04:
                raise ValueError('invalid start')
            self.busy, self.done = True, False
        elif a == 0xffc1f and not v&128:
            self.done = False
        elif a == 0xffc1d and not self.mem[0xffc1c]&128:
            self.busy = self.done = False
        self.mem[a] = v

    def complete(self):
        if not self.busy or self.done:
            raise ValueError('unexpected completion')
        self.done = True

    def read(self, a):
        if a == 0xffc1f:
            return 128 if self.done else 0
        if a == 0xff70f:
            return self.mem.get(a,0) | int(self.commanded)
        if 0xff711 <= a <= 0xff71f and a&1:
            return self.samples[(a-0xff711)//2]
        return self.mem[a]

    def word(self, a):
        return self.read(a)*256+self.read(a+1)

    def irq(self, kind):
        if kind == 'pit':
            p = self.word(0xffa22)
            return (p>>8&7,p&255) if self.word(0xffa24) else None
        if kind != 'qspi':
            raise KeyError(kind)
        return (self.read(0xffc04)&7,self.read(0xffc05)|1) if self.done else None

def replay(d, counts):
    assert d['rom']=='05032017AA'
    r = Routed()
    p,t,l,v = d['regs']
    for a,b in zip((0xffa22,0xffa23,0xffa24,0xffa25,0xffc04,0xffc05),
                   (p>>8,p&255,t>>8,t&255,l,v)):
        r.write(a,b)
    assert r.irq('pit')==(3,56) and t==7
    assert not r.read(0xff70f)
    patterns=[[64,100,150,128,80,176,32,112],[128,150,100,128,120,136,96,144],[192,180,76,128,160,96,192,176],[96,70,190,128,200,56,48,128]]
    index=0
    for _,_,mux,cmd,samples in d['latches']:
        r.write(0xffa19,mux)
        r.write(0xff70d,cmd,patterns[index%4])
        if not mux:
            reads=d['probes'][index][3]
            assert len(reads)>=8
            for i,(_,ch,value) in enumerate(reads[:8]):
                assert i==ch and r.read(0xff711+2*i)==value
            index+=1
        assert r.read(0xff70f)&1
        assert [r.read(0xff711+2*i) for i in range(8)]==samples
        counts['adc_latches']+=1
    assert index==len(d['probes'])==12
    for _,_,_,reads in d['probes']:
        for _,ch,value in reads[8:]:
            assert value==128
        counts['probes']+=1
    events=[]
    for i,x in enumerate(d['tx']):
        for j,k in enumerate(('start','complete','irq','clear','end','returned')):
            events.append((x[k],i,j))
        assert x['complete']==x['due']
    active=None
    for step,i,j in sorted(events):
        x=d['tx'][i]
        if j==0:
            counts['starts_in_irq']+=int(active is not None)
            r.write(0xffc1c,x['sel']>>8)
            r.write(0xffc1d,x['sel']&255)
            r.write(0xffc1a,128)
            assert not r.read(0xffc1f)
        elif j==1:
            r.complete()
        elif j==2:
            assert active is None and r.irq('qspi')==(3,255) and r.read(0xffc1f)==128
            active=i
        elif j==3:
            assert active==i
            r.write(0xffc1f,0)
            assert not r.read(0xffc1f) and not r.irq('qspi')
        elif j==4:
            r.write(0xffc1c,0)
            r.write(0xffc1d,0)
        else:
            assert active==i
            active=None
            counts['qspi']+=1
    assert not r.busy and active is None
    q=[]
    for e in d['events']:
        assert e['before']==e['after']
        if e['kind']=='qspi':
            q.append((e['step'],e['returned']))
        else:
            assert e['kind']=='pit'
            counts['pit']+=1
    assert q==[(x['irq'],x['returned']) for x in d['tx']]
    counts['runs']+=1

if __name__=='__main__':
    if not __debug__: raise RuntimeError('assertions required')
    data=open(sys.argv[1],'rb').read()
    assert hashlib.sha256(data).hexdigest()=='00de0cf9508b17c6abca3991d311a94d6eb13b8ba0b36b99b42eb63afc707090'
    counts=Counter()
    with zipfile.ZipFile(sys.argv[1]) as z:
        for n in z.namelist():
            if n.endswith('.json'):
                replay(json.loads(z.read(n)),counts)
    assert counts['runs']==44
    assert counts['starts_in_irq']==825
    r=Routed()
    for action in (r.complete, lambda:r.irq('bad'), lambda:r.read(0xff712)):
        try: action()
        except (ValueError,KeyError): pass
        else: raise AssertionError('invalid operation accepted')
    print(counts)
