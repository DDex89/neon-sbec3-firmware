#!/usr/bin/env python3
"""Serialized synthetic IARB-to-IACK ownership contract, not bus timing."""
from dataclasses import dataclass, asdict
from pathlib import Path
from collections import Counter
import argparse, hashlib, json, sys
import run_iarb as iarb
import run_iack as iack

ID = 'CPU16-G05-IARB-IACK-OWNERSHIP-01-20261212'
PINS = {'run_iarb.py':'d3dbf081d2ab610efcbc4339840bf4909c83520f5a7f5c49c5cd59842ab72379',
        'run_iack.py':'560d14f54270c844806728afdc9e169a91a0183c0c5577cfbd8c9f8f390479f4'}
for name, digest in PINS.items():
    if hashlib.sha256((Path(__file__).resolve().parent/name).read_bytes()).hexdigest()!=digest:
        raise ValueError('dependency pin: '+name)

@dataclass(frozen=True)
class Offer:
    session: object
    revision: int
    decision: iarb.Decision

class Ownership:
    def __init__(self, level, modules):
        self._session = object()
        self._revision = 0
        self._decision = iarb.select(level, modules)
        self._modules = modules
        self._state = iack.begin(level)
        self._origin = None
    def offer(self):
        return Offer(self._session, self._revision, self._decision)
    def snapshot(self):
        return dict(revision=self._revision, modules=[asdict(m) for m in self._modules],
                    decision=asdict(self._decision), state=asdict(self._state), origin=self._origin)
    def refresh(self, modules):
        if self._state.phase!='await_iack': raise ValueError('terminal acknowledge')
        decision=iarb.select(self._state.level,modules)
        self._modules=modules;self._decision=decision;self._revision+=1
    def respond(self, offer, origin, kind, number=None):
        if self._state.phase!='await_iack' or type(offer) is not Offer or offer!=self.offer():
            raise ValueError('stale, foreign or terminal offer')
        d=self._decision
        if kind=='pending':
            if origin is not None:raise ValueError('pending origin')
            next_state=iack.acknowledge(self._state,kind,number)
            if next_state is not self._state:raise AssertionError('pending mutation')
            return
        if d.outcome=='owner':
            if kind in ('device','avec'):
                if type(origin) is not str or origin!=d.owner:raise ValueError('wrong module')
            elif kind=='berr':
                if origin is not None:raise ValueError('BERR is a normalized bus outcome')
            else:raise ValueError('response kind')
        elif d.outcome=='zero_no_contention':
            if kind!='berr' or origin is not None:raise ValueError('zero contention: spurious only')
        else:raise ValueError('unqualified contention')
        next_state=iack.acknowledge(self._state,kind,number)
        self._state=next_state;self._origin=origin
    def fetch(self, **kw):
        self._state=iack.fetch(self._state,**kw)


def qualify():
    counts=Counter();rows=[]
    def ck(ok,key):
        if not ok:raise AssertionError(key)
        counts[key]+=1
    def reject(x,fn,key):
        before=x.snapshot();token=x.offer()
        try:fn()
        except ValueError:pass
        else:raise AssertionError('accepted '+key)
        ck(x.snapshot()==before and x.offer()==token,key)
    def run(level,kind,number,word):
        modules=(iarb.Module('A',level,2,True),iarb.Module('B',level,12,True),
                 iarb.Module('C',level%7+1,15,True))
        x=Ownership(level,modules);o=x.offer();before=x.snapshot()
        ck(o.decision.owner=='B','owner')
        x.respond(o,None,'pending');ck(x.snapshot()==before,'pending')
        origin=None if kind=='berr' else 'B'
        for wrong in ('A','C','unknown'):
            reject(x,lambda:x.respond(o,wrong,kind,number),'wrong_origin')
        reject(x,lambda:x.respond(Ownership(level,modules).offer(),origin,kind,number),'foreign')
        reject(x,lambda:x.respond(o,'B','pending'),'pending_origin')
        reject(x,lambda:x.respond(o,origin,'device',True),'invalid_response')
        x.refresh(modules[::-1]);reject(x,lambda:x.respond(o,origin,kind,number),'stale_order')
        old=x.offer();changed=(modules[0],iarb.Module('B',level,12,False),modules[2])
        x.refresh(changed);ck(x.offer().decision.owner=='A','withdrawal_owner')
        reject(x,lambda:x.respond(old,origin,kind,number),'stale_withdrawal')
        x.refresh(modules);o=x.offer()
        reject(x,lambda:x.refresh((modules[0],modules[0])),'invalid_refresh')
        reject(x,lambda:x.fetch(space='data',address=0,width=2,outcome='word',word=0),'early_fetch')
        x.respond(o,origin,kind,number);ack=x.snapshot()
        vector=number if kind=='device' else 16+level if kind=='avec' else 24
        allowed=kind!='device' or vector==15 or vector>=56
        ck((ack['state']['vector'],ack['state']['address'],ack['state']['logical_iack'],ack['origin'])==(vector,vector*2,1,origin),'terminal')
        ck(ack['modules']==before['modules'],'requests_preserved')
        reject(x,lambda:x.respond(o,origin,kind,number),'duplicate_response')
        reject(x,lambda:x.refresh(modules),'terminal_refresh')
        if allowed:
            x.fetch(space='data',address=2*vector,width=2,outcome='fault' if word is None else 'word',word=word)
            s=x.snapshot()['state'];ready=word is not None and word%2==0
            ck((s['phase'],s['handler'],s['logical_fetch'])==('ready' if ready else 'blocked',word if ready else None,1),'fetch')
        else:ck(ack['state']['phase']=='blocked','reserved')
        reject(x,lambda:x.fetch(space='data',address=2*vector,width=2,outcome='word',word=0),'closed_fetch')
        rows.append(dict(level=level,kind=kind,number=number,word=word,ack=ack,final=x.snapshot()))
    for l in range(1,8):
        for kind,number in [('device',15),('device',56),('device',255),('device',55),('avec',None),('berr',None)]:
            for word in (0x3000,0x3001,None):run(l,kind,number,word)
        for values,outcome in [((0,0),'zero_no_contention'),((0,1),'mixed_zero_blocked'),((1,1),'duplicate_positive_blocked'),((),'empty_unqualified')]:
            modules=tuple(iarb.Module(n,l,v,True) for n,v in zip('AB',values))
            x=Ownership(l,modules);o=x.offer()
            ck(o.decision.outcome==outcome,'blocked_class')
            reject(x,lambda:x.respond(o,'A','device',56),'no_owner_response')
            reject(x,lambda:x.respond(o,None,'avec'),'no_owner_response')
            if outcome=='zero_no_contention':
                x.respond(o,None,'berr');s=x.snapshot()['state']
                ck((s['vector'],s['address'],s['logical_iack'])==(24,48,1),'zero_spurious')
                reject(x,lambda:x.respond(o,None,'berr'),'duplicate_response')
            else:reject(x,lambda:x.respond(o,None,'berr'),'unqualified_spurious')
            rows.append(dict(level=l,kind=outcome,final=x.snapshot()))
    ck(len(rows)==154,'matrix_size')
    return counts,rows

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    a.report.mkdir(parents=True,exist_ok=True);target=a.report/'unit.json'
    if target.exists():raise ValueError('refuse overwrite')
    counts,rows=qualify()
    r=dict(id=ID,status='CONTRACT_UNIT_PASS',checks=dict(counts),assertions=sum(counts.values()),
           cases=len(rows),rows=rows,pins=PINS,runnerSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
           python=sys.version,newCPUExecutions=0,newISAForms=0,physicalIackCount=0,nominalClt=None,observedClt=None,physicalClt=None,rom=None)
    target.write_text(json.dumps(r,indent=2)+'\n')
    print(ID,'PASS',r['assertions'],r['cases'],dict(counts))
