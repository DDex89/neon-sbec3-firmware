#!/usr/bin/env python3
"""Offline synthetic BERR exception lifecycle, externally qualified observations."""
import json,sys
from pathlib import Path
from dataclasses import asdict
from itertools import product
from collections import Counter
import run_entry as e
import run_double_fault as d
import run_reset as r
ROOT=Path(__file__).resolve().parent
PINS={'run_double_fault.py':'495001ef3d52ee552d2185b29756d0896860aaf8a39d99c0f05389078044304e','run_entry.py':'7efb805b96f741ff216e908b1f7a9b6043f2487b3ec4d848c91ccd479f44de50','run_reset.py':'3e31af153ced9bf53c126a551d4caac0191ae1abd60d197599b5a33cbd978a9d'}
def ck(ok,msg):
    if not ok:raise AssertionError(msg)
for n,h in PINS.items():ck(e.sha((ROOT/n).read_bytes())==h,n)
for n,p in e.PINS.items():
    b=(ROOT/n).read_bytes();ck((e.blob(b),e.sha(b))==p,n)
from cpu16sim import CPU,Halt
from cpu16frames import RawFrameCPU
class SyntheticBerr(Exception):pass

def run():
    rows=[]
    for cls in (CPU,RawFrameCPU):
        class Traced(cls):
            def __init__(self,bdm):super().__init__(b'',bdm_enabled=bdm);self.trace=[];self.fault=False
            def ww(self,a,v):super().ww(a,v);self.trace.append(['write',a,v&65535])
            def rw(self,a):
                if self.fault and a==10:self.trace.append(['read_fault',a,None]);raise SyntheticBerr()
                w=super().rw(a);self.trace.append(['read',a,w]);return w
        cases=[(b,i,n) for b,i,n in product((False,True),range(8),('vector_fault','pre_first','return','second_exception'))]
        cases += [(b,7,n) for b,n in product((False,True),('reset_pre_first','reset_then_berr'))]
        for bdm,ip,name in cases:
            c=Traced(bdm);c.jump(0x1fffa);c.set_ccr(0x1101|(ip<<5));c.set20('S',0x90000);c.d=0x1234;c.e=0xabcd
            c.mem[0x1fffa:0x1fffe]=bytes.fromhex('274c274c');c.mem[0x3000:0x3006]=bytes.fromhex('274c274c2777');c.mem[10:12]=b'\x30\x00'
            for a,w in zip(r.ADDR,(0xa92,0x1000,0x2000,0x3456)):c.mem[a:a+2]=w.to_bytes(2,'big')
            c.mem[0x21000:0x21004]=bytes.fromhex('274c274c');s=d.begin(bdm);events=[];frames=[]
            def state():return dict(logic=asdict(s),pc=e.pc(c),sp=e.sp(c),ccr=c.ccr(),steps=c.steps,suspended=c.suspended,registers=[c.d,c.e,c.ix,c.iy,c.iz,c.k()],memory=e.sha(c.mem),trace=list(c.trace),reads=sorted(c.reads),writes=sorted(c.writes))
            def log(event):events.append(dict(event=event,state=state()))
            def reject(fn,exc):
                before=state()
                try:fn()
                except exc:pass
                else:raise AssertionError('unexpected dispatch')
                ck(state()==before,'rejected mutation');log('reject')
            def step(event,mn='NOP'):
                nonlocal s
                q=d.transition(s,event);c.step(e.pc(c));ck(c.ins.mn==mn,'opcode');s=q;ck(c.steps==s.completed,'retirement');log(event)
            def terminal():
                nonlocal s
                s=d.transition(s,'before_first_berr');c.suspended=s.phase;log('terminal');reject(lambda:d.transition(s,'first_clean'),ValueError);reject(lambda:c.step(e.pc(c)),Halt)
            def accept(fail=False):
                nonlocal s
                p,sp,ccr=e.pc(c),e.sp(c),c.ccr();raw=(p+6)&0xfffff;word=(ccr&0xfff0)|(raw>>16)
                s=d.transition(s,'accept_berr');c._push_return(raw);c.set_ccr(ccr&0xfff0);frames.append((p,sp,ccr));ck(c.trace[-2:]==[['write',sp,raw&65535],['write',sp-2,word]],'stack');log('frame')
                c.fault=fail
                try:h=c.rw(10)
                except SyntheticBerr:terminal();return
                ck(h==0x3000,'fixture vector');c.jump(h);ck(c.ccr()==ccr&0xfff0,'IP preserved');log('vector')
            def return_frame():
                p,sp,ccr=frames.pop();step('completed_clean','RTI');ck((e.pc(c),e.sp(c),c.ccr())==(p,sp,ccr),'RTI restoration')
            initial=state()
            if name.startswith('reset_'):
                # Warm projection only; previous reset-vector fault matrix not repeated.
                q=r.release(r.assertion(1,'warm',c.ccr(),65535))
                for a in r.ADDR:q=r.read(q,a,c.rw(a))
                p=r.projection(q);c.set_k(p['k']);c.set20('S',p['sp']);c.iz=p['iz'];c.set_ccr(p['ccr']);c.jump(p['pc']);s=d.transition(s,'reset_enabled' if bdm else 'reset_disabled');log('reset_ready')
                if name=='reset_pre_first':terminal()
                else:
                    step('first_clean');step('completed_with_berr');accept();step('first_clean');step('completed_clean');return_frame()
            else:
                # A real clean NOP retires, then attach a supplied qualified BERR observation.
                # No bus fault is claimed for that NOP itself.
                step('completed_with_berr');accept(name=='vector_fault')
                if name=='pre_first':terminal()
                elif name=='return':step('first_clean');step('completed_clean');return_frame()
                elif name=='second_exception':
                    step('first_clean');step('completed_with_berr');accept();step('first_clean');step('completed_clean');return_frame();return_frame()
            ck(c.steps==s.completed,'final count');ck(c.suspended==s.phase if s.phase in ('BDM','HALT') else c.suspended is None,'terminal projection')
            rows.append(dict(cpu=cls.__name__,bdm=bdm,ip=ip,case=name,initial=initial,events=events,final=state()))
    pairs={}
    for row in rows:
        key=(row['bdm'],row['ip'],row['case']);v={k:x for k,x in row.items() if k!='cpu'}
        if key in pairs:ck(pairs[key]==v,'core pair')
        else:pairs[key]=v
    totals=dict(Counter(x['event'] for row in rows for x in row['events']));totals.update(cases=len(rows),pairs=len(pairs),events=sum(len(x['events']) for x in rows),outcomes=dict(Counter(x['final']['logic']['phase'] for x in rows)))
    ck(len(rows)==136 and len(pairs)==68,'matrix')
    return rows,totals
if __name__=='__main__':
    rows,totals=run();report=dict(id='CPU16-G05-DOUBLE-BUS-FAULT-CPU01',status='PASS',firmwareRevision=e.REV,runnerSha256=e.sha(Path(__file__).read_bytes()),pins=PINS,corePins=e.PINS,python=sys.version,totals=totals,cases=rows,newISAForms=0,physicalBusCycles=None,rom=None)
    p=ROOT/'report';p.mkdir(exist_ok=True);(p/'native.json').write_text(json.dumps(report,indent=2)+'\n');print(totals)
