#!/usr/bin/env python3
"""Synthetic reset-vector BERR terminal routing, not a debugger or physical bus."""
from pathlib import Path
from dataclasses import asdict
from collections import Counter
from itertools import product
import argparse, json, sys
import run_reset as reset
import run_entry as entry

ID='CPU16-G05-RESET-BDM-TERMINAL-01-20261212'
ROOT=Path(__file__).resolve().parent
PINS={'run_reset.py':'3e31af153ced9bf53c126a551d4caac0191ae1abd60d197599b5a33cbd978a9d','run_entry.py':'7efb805b96f741ff216e908b1f7a9b6043f2487b3ec4d848c91ccd479f44de50'}
def ck(ok,label):
    if not ok:raise AssertionError(label)
for name,h in PINS.items():ck(entry.sha((ROOT/name).read_bytes())==h,('pin',name))
for name,pin in entry.PINS.items():
    b=(ROOT/name).read_bytes();ck((entry.blob(b),entry.sha(b))==pin,('core',name))
from cpu16sim import CPU,Halt
from cpu16frames import RawFrameCPU
class VectorBerr(Exception):pass

def terminal(r,enabled):
    if type(enabled) is not bool or type(r) is not reset.Reset:raise ValueError('normalized state required')
    if r.phase=='blocked' and r.reason=='reset_vector_fault_unqualified':
        return 'BDM' if enabled else 'HALT'
    if r.phase=='blocked':return 'host_blocked'
    return r.phase

class Fixture:
    def __init__(self,c,kind):
        self.c=c;self.r=reset.assertion(1,kind,c.ccr(),65535);self.enabled=None;self.phase='asserted';self.events=[]
        c.set_ccr(self.r.ccr);c.set_k(0);c.sk=0;c.steps=0;c.suspended=None;c._lpstop_ip=None
        self.log('assert')
    def state(self):
        c=self.c
        return dict(reset=asdict(self.r),phase=self.phase,enabled=self.enabled,core_bdm=c.bdm_enabled,
                    pc=entry.pc(c),sp=entry.sp(c),ccr=c.ccr(),k=c.k(),iz=c.iz,steps=c.steps,suspended=c.suspended,
                    registers=[c.d,c.e,c.ix,c.iy],trace=list(c.trace),reads=sorted(c.reads),writes=sorted(c.writes),memory=entry.sha(c.mem))
    def log(self,event,**kw):self.events.append(dict(event=event,state=self.state(),**kw))
    def release(self,pins):
        if self.phase!='asserted' or type(pins) is not tuple or len(pins)!=2 or any(type(p) is not int or p not in (0,1) for p in pins):raise ValueError('release')
        self.r=reset.release(self.r);self.enabled=0 in pins;self.c.bdm_enabled=self.enabled;self.phase='vectors';self.log('release',pins=pins)
    def vector(self,a):
        if self.phase!='vectors' or type(a) is not int or a!=reset.ADDR[len(self.r.words)]:raise ValueError('ordered vector')
        try:w=self.c.rw(a)
        except VectorBerr:w=None;self.r=reset.read(self.r,a,fault=True)
        else:self.r=reset.read(self.r,a,w)
        self.phase=terminal(self.r,self.enabled)
        if self.phase in ('BDM','HALT'):self.c.suspended=self.phase
        self.log('vector',address=a,word=w)
    def commit(self):
        if self.phase!='ready':raise ValueError('projection')
        p=reset.projection(self.r);c=self.c;c.set_k(p['k']);c.set20('S',p['sp']);c.iz=p['iz'];c.set_ccr(p['ccr']);c.jump(p['pc']);self.phase='committed';self.log('commit')
    def step(self):
        if self.phase!='committed' or self.r.known!=65535:raise ValueError('dispatch')
        self.c.step(entry.pc(self.c));ck(self.c.ins.mn=='NOP','opcode');self.log('step')
    def reject(self,fn,label,exc=ValueError):
        before=self.state()
        try:fn()
        except exc:pass
        else:raise AssertionError(('accepted',label))
        ck(self.state()==before,('mutation',label));self.log('reject',reason=label)

def qualify():
    rows=[]
    for cls in (CPU,RawFrameCPU):
        class Traced(cls):
            def __init__(self):super().__init__(b'');self.trace=[];self.fail=None
            def rw(self,a):
                if a==self.fail:self.trace.append(['read_fault',a,None]);raise VectorBerr()
                w=super().rw(a);self.trace.append(['read',a,w]);return w
        for kind,pins,name in product(('warm','por'),product(range(2),repeat=2),('fault0','fault2','fault4','fault6','reserved','odd_pc','odd_sp','valid')):
            enabled=pins!=(1,1);c=Traced();c.bdm_enabled=not enabled;c.jump(0x1fffc);c.set_ccr(0x5501);c.set20('S',0x90000);c.d=0x1234;c.e=0xabcd;c.ix=0x3456;c.iy=0x789a
            words=[0xa92,0x1000,0x2000,0x3456]
            if name=='reserved':words[0]|=0xf000
            if name=='odd_pc':words[1]|=1
            if name=='odd_sp':words[2]|=1
            if name.startswith('fault'):c.fail=int(name[5:])
            for a,w in zip(reset.ADDR,words):c.mem[a:a+2]=w.to_bytes(2,'big')
            c.mem[0x21000:0x21002]=bytes.fromhex('274c')
            x=Fixture(c,kind);initial=x.state();x.reject(lambda:x.vector(0),'before_release');x.reject(x.step,'asserted_step');x.release(pins)
            ck(x.enabled==c.bdm_enabled==enabled,'sample latch');x.reject(lambda:x.release(tuple(1-p for p in pins)),'resample');x.reject(lambda:x.vector(2),'out_of_order')
            for a in reset.ADDR:
                x.vector(a)
                if x.phase!='vectors':break
            if name.startswith('fault'):
                n=c.fail//2;expected='BDM' if enabled else 'HALT'
                ck(x.phase==c.suspended==expected and tuple(x.r.words)==tuple(words[:n]),'fault routing')
                ck(c.trace==[['read',a,w] for a,w in zip(reset.ADDR[:n],words)]+[['read_fault',c.fail,None]],'trace prefix')
                x.reject(lambda:x.vector(c.fail),'terminal_read');x.reject(x.commit,'terminal_projection');x.reject(x.step,'terminal_dispatch');x.reject(lambda:c.step(entry.pc(c)),'core_suspended',Halt)
            elif name!='valid':
                ck(x.phase=='host_blocked' and c.suspended is None,'not hardware BERR');x.reject(x.commit,'host_blocked_projection');x.reject(x.step,'host_blocked_dispatch')
            else:
                ck(x.phase=='ready' and c.suspended is None,'valid vectors');x.commit();ck(entry.pc(c)==0x21000 and entry.sp(c)==0x92000 and c.k()==10 and c.iz==0x3456,'projection');x.reject(x.commit,'duplicate_commit')
                if kind=='warm':x.step();ck(entry.pc(c)==0x21002 and c.steps==1,'first NOP')
                else:x.reject(x.step,'unknown_por')
            final=x.state();ck(final['memory']==initial['memory'] and not c.writes and final['registers']==initial['registers'],'read-only fixture')
            rows.append(dict(cpu=cls.__name__,kind=kind,pins=pins,case=name,initial=initial,events=x.events,final=final))
    totals=dict(Counter(e['event'] for r in rows for e in r['events']));totals.update(cases=len(rows),outcomes=dict(Counter(r['final']['phase'] for r in rows)))
    ck(totals['outcomes']==dict(BDM=48,HALT=16,host_blocked=48,committed=16),'outcomes');ck(totals['cases']==128 and totals['vector']==416 and totals['step']==8,'counts')
    pairs={}
    for r in rows:
        key=(r['kind'],r['pins'],r['case']);v={k:x for k,x in r.items() if k!='cpu'}
        if key in pairs:ck(pairs[key]==v,'pair')
        else:pairs[key]=v
    ck(len(pairs)==64,'pair count');return rows,totals
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--report',type=Path,required=True);a=p.parse_args();a.report.mkdir(parents=True,exist_ok=True);target=a.report/'native.json';ck(not target.exists(),'refuse overwrite')
    rows,totals=qualify();r=dict(id=ID,status='PASS',runnerSha256=entry.sha(Path(__file__).read_bytes()),firmwareRevision=entry.REV,corePins=entry.PINS,pins=PINS,python=sys.version,totals=totals,cases=rows,newISAForms=0,physicalBusCycles=None,physicalClt=None,rom=None)
    target.write_text(json.dumps(r,indent=2)+'\n');print(ID,'PASS',totals)
