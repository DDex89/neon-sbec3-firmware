#!/usr/bin/env python3
"""Two explicit reset episodes after WAI/LPSTOP, synthetic serialized host policy."""
from dataclasses import asdict, dataclass
from itertools import product
from collections import Counter
from pathlib import Path
import argparse, hashlib, json, sys, tempfile
import run_reset as reset
import run_entry as entry

ID='CPU16-G05-RESET-EPOCHS-01-20261212'
PINS={'run_reset.py':'3e31af153ced9bf53c126a551d4caac0191ae1abd60d197599b5a33cbd978a9d',
      'run_entry.py':'7efb805b96f741ff216e908b1f7a9b6043f2487b3ec4d848c91ccd479f44de50'}
def sha(b):return hashlib.sha256(b).hexdigest()
def ck(ok,msg):
    if not ok:raise AssertionError(msg)
for n,h in PINS.items():ck(sha(Path(__file__).with_name(n).read_bytes())==h,('pin',n))

@dataclass(frozen=True)
class Token:
    identity:object
    epoch:int
    revision:int

class Cycle:
    def __init__(self):
        self.identity=object();self.epoch=0;self.revision=0
        self.current=None;self.committed=False;self.history=[]
    def state(self):
        return dict(epoch=self.epoch,revision=self.revision,committed=self.committed,
                    reset=None if self.current is None else asdict(self.current),
                    history=[asdict(s) for s in self.history])
    def token(self):return Token(self.identity,self.epoch,self.revision)
    def guard(self,t):
        if type(t) is not Token or t!=self.token() or self.current is None:raise ValueError('stale or foreign reset token')
    def begin(self,kind,ccr):
        if self.current is not None and self.current.phase=='asserted':raise ValueError('assertion already held')
        known=65535 if self.current is None else self.current.known
        s=reset.assertion(self.epoch+1,kind,ccr,known)
        if self.current is not None:self.history.append(self.current)
        self.current=s;self.epoch+=1;self.revision+=1;self.committed=False
    def release(self,t):
        self.guard(t);self.current=reset.release(self.current);self.revision+=1
    def word(self,t,address,value=None,fault=False):
        self.guard(t);self.current=reset.read(self.current,address,value,fault=fault);self.revision+=1
    def commit(self,t):
        self.guard(t)
        if self.committed:raise ValueError('projection already committed')
        p=reset.projection(self.current);self.committed=True;self.revision+=1;return p
    def allow_step(self):
        return self.committed and self.current.phase=='ready' and self.current.known==65535

def reject(fn,read,label):
    before=read()
    try:fn()
    except ValueError:pass
    else:raise AssertionError(('unexpected admission',label))
    ck(read()==before,('rejection mutation',label))

def preflight():
    counts=Counter();rows=[];words=(0x0a92,0x1000,0x2000,0x3456)
    def denied(g,fn,k):reject(fn,g.state,k);counts[k]+=1
    for first,second,path in product(('warm','por'),('warm','por'),('partial','blocked','ready')):
        g=Cycle();g.begin(first,0x5501);t=g.token()
        denied(g,lambda:g.begin(second,0),'held_assertion')
        denied(g,lambda:g.word(t,0,words[0]),'pre_release')
        g.release(t);denied(g,lambda:g.release(t),'stale_release')
        n=4 if path=='ready' else 2
        for i in range(n):g.word(g.token(),2*i,words[i]);counts['word']+=1
        if path=='blocked':g.word(g.token(),4,fault=True);counts['fault']+=1
        if path=='ready':g.commit(g.token());counts['commit']+=1
        else:denied(g,lambda:g.commit(g.token()),'premature_commit')
        old=g.token();archived=g.current;g.begin(second,g.current.ccr)
        ck(g.epoch==2 and g.current.words==() and g.history==[archived],'epoch/archive');counts['epoch']+=1
        denied(g,lambda:g.release(old),'old_epoch')
        denied(g,lambda:g.release(Cycle().token()),'foreign_epoch')
        g.release(g.token())
        for i,w in enumerate(words):g.word(g.token(),2*i,w);counts['word']+=1
        p=g.commit(g.token());counts['commit']+=1
        expected_known=65535 if first==second=='warm' else 0x80ff
        ck(p==dict(pc=0x21000,sp=0x92000,iz=0x3456,k=10,ccr=(0xd5e2 if expected_known==65535 else 0x80e2),known=expected_known),'projection oracle')
        ck(g.allow_step()==(expected_known==65535),'known gate');counts['known_gate']+=1
        denied(g,lambda:g.commit(g.token()),'duplicate_commit')
        rows.append(dict(first=first,second=second,path=path,final=g.state(),projection=p))
    ck(len(rows)==12,'preflight matrix')
    return dict(counts),rows

class VectorFault(Exception):pass

class Fixture:
    def __init__(self,c):self.c=c;self.g=Cycle();self.events=[]
    def state(self):
        c=self.c
        return dict(cycle=self.g.state(),pc=entry.pc(c),sp=entry.sp(c),ccr=c.ccr(),k=c.k(),iz=c.iz,
                    steps=c.steps,suspended=c.suspended,saved_ip=c._lpstop_ip,
                    registers=[c.d,c.e,c.ix,c.iy],trace=list(c.trace),reads=sorted(c.reads),writes=sorted(c.writes),memory=sha(c.mem))
    def log(self,e,**kw):self.events.append(dict(event=e,state=self.state(),**kw))
    def denied(self,fn,label):reject(fn,self.state,label);self.log('reject',reason=label)
    def begin(self,kind):
        c=self.c;self.g.begin(kind,c.ccr());c.set_ccr(self.g.current.ccr);c.set_k(0);c.sk=0
        c.suspended=None;c._lpstop_ip=None;c.steps=0;self.log('assert',kind=kind)
    def release(self,t):self.g.release(t);self.log('release')
    def vector(self,t,address):
        self.g.guard(t);s=self.g.current
        if s.phase!='vectors' or type(address) is not int or address!=reset.ADDR[len(s.words)]:raise ValueError('vector order')
        try:w=self.c.rw(address)
        except VectorFault:self.g.word(t,address,fault=True);self.log('vector',address=address,word=None);return
        self.g.word(t,address,w);self.log('vector',address=address,word=w)
    def commit(self,t):
        p=self.g.commit(t);c=self.c;c.set_k(p['k']);c.set20('S',p['sp']);c.iz=p['iz'];c.set_ccr(p['ccr']);c.jump(p['pc']);self.log('commit')
    def step(self):
        if not self.g.allow_step():raise ValueError('unknown or incomplete reset projection')
        self.c.step(entry.pc(self.c));ck(self.c.ins.mn=='NOP','NOP');self.log('step')

def qualify(report):
    from cpu16sim import CPU
    from cpu16frames import RawFrameCPU
    rows=[];words=(0x0a92,0x1000,0x2000,0x3456)
    for cls in (CPU,RawFrameCPU):
        class Traced(cls):
            def __init__(self):super().__init__(b'');self.trace=[];self.fail_address=None
            def ww(self,a,v):super().ww(a,v);self.trace.append(['write',a,v&65535])
            def rw(self,a):
                if a==self.fail_address:self.trace.append(['read_fault',a,None]);raise VectorFault()
                v=super().rw(a);self.trace.append(['read',a,v]);return v
        for mode,first,second,path in product(('WAI','LPSTOP'),('warm','por'),('warm','por'),('partial','blocked','ready')):
            c=Traced();c.jump(0x1fffc);c.set_ccr(0x5501);c.set20('S',0x90000);c.set_k(0x1234);c.d=0x1234;c.e=0xabcd;c.ix=0x3456;c.iy=0x789a
            c.mem[0x1fffc:0x1fffe]=bytes.fromhex('27f3' if mode=='WAI' else '27f1');c.mem[0x21000:0x21004]=bytes.fromhex('274c274c')
            for a,w in zip(reset.ADDR,words):c.mem[a:a+2]=w.to_bytes(2,'big')
            x=Fixture(c);initial=x.state();c.step(entry.pc(c));ck(c.ins.mn==mode and c.suspended==mode and c.steps==1 and c.trace==[],'real suspended opcode');x.log('suspend',mode=mode)
            x.begin(first);ck(c.suspended is None and c._lpstop_ip is None and c.steps==0,'reset clears sleep');x.denied(x.step,'before_release')
            t=x.g.token();x.release(t);x.denied(lambda:x.release(t),'old_revision')
            trace=[];n=4 if path=='ready' else 2
            for a,w in zip(reset.ADDR[:n],words):x.vector(x.g.token(),a);trace.append(['read',a,w])
            if path=='blocked':
                c.fail_address=4;x.vector(x.g.token(),4);trace.append(['read_fault',4,None]);c.fail_address=None
            if path=='ready':
                x.commit(x.g.token());ck(entry.pc(c)==0x21000 and entry.sp(c)==0x92000 and c.k()==10 and c.iz==0x3456,'first projection')
                if first=='warm':x.step();ck(c.steps==1 and entry.pc(c)==0x21002,'first epoch NOP')
                else:x.denied(x.step,'unknown_first_por')
            else:x.denied(lambda:x.commit(x.g.token()),'incomplete_first');x.denied(x.step,'first_not_ready')
            old=x.g.token();oldstate=x.g.current;x.begin(second)
            ck(x.g.history==[oldstate] and x.g.epoch==2 and not x.g.current.words and c.steps==0,'second epoch')
            x.denied(lambda:x.release(old),'stale_epoch');x.denied(lambda:x.vector(old,0),'stale_vector');x.denied(lambda:x.commit(old),'stale_commit')
            x.release(x.g.token())
            for a,w in zip(reset.ADDR,words):x.vector(x.g.token(),a);trace.append(['read',a,w])
            x.commit(x.g.token());known=65535 if first==second=='warm' else 0x80ff
            ck((entry.pc(c),entry.sp(c),c.k(),c.iz,c.ccr(),x.g.current.known)==(0x21000,0x92000,10,0x3456,0xd5e2 if known==65535 else 0x80e2,known),'second projection')
            x.denied(lambda:x.commit(x.g.token()),'duplicate_commit')
            if known==65535:x.step();ck(c.steps==1 and entry.pc(c)==0x21002,'second NOP')
            else:x.denied(x.step,'unknown_flags_preserved')
            final=x.state();ck(c.trace==trace and not c.writes and final['memory']==initial['memory'] and final['registers']==initial['registers'],'read only reset fixture')
            rows.append(dict(cpu=cls.__name__,mode=mode,first=first,second=second,path=path,initial=initial,events=x.events,final=final))
            (report/'partial.json').write_text(json.dumps(rows)+'\n');print('PASS',cls.__name__,mode,first,second,path,flush=True)
    counts=Counter(e['event'] for r in rows for e in r['events']);counts['cases']=len(rows)
    expected=dict(cases=48,suspend=48,assert_=96,release=96,vector=336,commit=64,step=20)
    expected['assert']=expected.pop('assert_');ck(all(counts[k]==v for k,v in expected.items()),('totals',counts,expected))
    pairs={}
    for r in rows:
        key=tuple(r[k] for k in ('mode','first','second','path'));v={k:x for k,x in r.items() if k!='cpu'}
        if key in pairs:ck(pairs[key]==v,('core pair',key))
        else:pairs[key]=v
    ck(len(pairs)==24,'pair count');return rows,dict(counts)

def main():
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True);g.add_argument('--preflight',action='store_true');g.add_argument('--core-dir',type=Path)
    p.add_argument('--report',type=Path,required=True);a=p.parse_args();a.report.mkdir(parents=True,exist_ok=True)
    checks,matrix=preflight();r=dict(id=ID,status='PREFLIGHT_PASS',runnerSha256=sha(Path(__file__).read_bytes()),pins=PINS,checks=checks,assertions=sum(checks.values()),matrix=matrix,newCPUExecutions=0,newISAForms=0)
    (a.report/'preflight.json').write_text(json.dumps(r,indent=2)+'\n');print('PREFLIGHT PASS',r['assertions'],checks)
    if a.preflight:return
    ck(not (a.report/'native.json').exists(),'refuse overwrite')
    with tempfile.TemporaryDirectory(prefix='cpu16_reset_epochs_') as t:
        for name,pin in entry.PINS.items():
            b=(a.core_dir/name).read_bytes();ck((entry.blob(b),sha(b))==pin,('core pin',name));(Path(t)/name).write_bytes(b)
        sys.path.insert(0,t);rows,totals=qualify(a.report)
        for name in ('cpu16','cpu16sim','cpu16frames'):ck(Path(sys.modules[name].__file__).resolve().parent==Path(t).resolve(),'import pin')
    r=dict(id=ID,status='PASS',firmwareRevision=entry.REV,corePins=entry.PINS,pins=PINS,runnerSha256=sha(Path(__file__).read_bytes()),python=sys.version,totals=totals,cases=rows,newISAForms=0,physicalWakeCount=0,nominalClt=None,observedClt=None,physicalClt=None,rom=None)
    (a.report/'native.json').write_text(json.dumps(r,indent=2)+'\n');(a.report/'partial.json').unlink();print(ID,'PASS',totals)
if __name__=='__main__':main()
