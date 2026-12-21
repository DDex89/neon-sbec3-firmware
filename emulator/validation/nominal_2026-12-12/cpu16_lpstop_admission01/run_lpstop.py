#!/usr/bin/env python3
"""CPU16 LPSTOP: logical SIM wake admission, not clock restart or CPU execution."""
from dataclasses import dataclass, replace
from itertools import product
from collections import Counter
from pathlib import Path
import argparse, hashlib, json, sys

ID='CPU16-G05-LPSTOP-ADMISSION-01-20261212'

def uint(v,n):
    if type(v) is not int or not 0<=v<=n:raise ValueError('invalid integer')
    return v

@dataclass(frozen=True)
class State:
    stopped:bool
    saved_ip:int|None

def enter(ccr):
    uint(ccr,65535)
    return State(False,None) if ccr&0x8000 else State(True,(ccr>>5)&7)

def decide(s,qualified,irq7=False,*,live_ccr=0):
    uint(live_ccr,65535) # diagnostic input only; the saved IP determines wake
    if type(s) is not State or type(s.stopped) is not bool or (s.stopped and s.saved_ip is None) or (not s.stopped and s.saved_ip is not None):raise ValueError('invalid stop state')
    uint(qualified,126)
    if qualified&1 or type(irq7) is not bool:raise ValueError('normalized request required')
    if not s.stopped:return ('not_stopped',None)
    ip=uint(s.saved_ip,7)
    # IRQ7 domain and interaction with maskable requests are not qualified here.
    if irq7:return ('irq7_deferred',None)
    eligible=tuple(n for n in range(1,7) if qualified&(1<<n) and n>ip)
    return ('wake_admitted',max(eligible)) if eligible else ('remain_stopped',None)

def qualify():
    checks=Counter();outcomes=Counter()
    def ck(ok,key):
        if not ok:raise AssertionError(key)
        checks[key]+=1
    for sbit,ip,flags in product(range(2),range(8),(0,0x7f10)):
        s=enter((sbit<<15)|(ip<<5)|flags)
        ck(s==State(not bool(sbit),None if sbit else ip),'stop_entry')
    for ip,mask in product(range(8),range(64)):
        s=enter(ip<<5);bits=mask<<1
        above=[n for n in range(6,0,-1) if n>ip and mask&(1<<(n-1))]
        expected=('wake_admitted',above[0]) if above else ('remain_stopped',None)
        ck(decide(s,bits)==expected,'maskable_matrix')
        outcomes[expected[0]]+=1
        for live in range(8):
            # CPU CCR is a separate domain: never recapture while stopped.
            ccr=live<<5
            ck(decide(s,bits,live_ccr=ccr)==expected and s.saved_ip==ip,'saved_ip_invariance')
        ck(decide(s,bits,True)==('irq7_deferred',None),'irq7_deferred')
        ck(decide(enter(0x8000|(ip<<5)),bits)==('not_stopped',None),'nop_not_wake')
        ck(decide(s,0)==('remain_stopped',None),'withdrawn_request')
    for fn in (lambda:enter(True),lambda:enter(-1),lambda:enter(65536),lambda:decide(State(True,None),0),lambda:decide(State(False,0),0),lambda:decide(State(True,8),0),lambda:decide(State(True,0),1),lambda:decide(State(True,0),128),lambda:decide(State(True,0),True),lambda:decide(State(True,0),0,1)):
        try:fn()
        except ValueError:ck(True,'invalid')
        else:raise AssertionError('invalid accepted')
    return dict(checks),dict(outcomes)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    a.report.mkdir(parents=True,exist_ok=True);target=a.report/'unit.json'
    if target.exists():raise ValueError('refuse overwrite')
    checks,outcomes=qualify()
    r=dict(id=ID,status='CONTRACT_UNIT_PASS',checks=checks,outcomes=outcomes,assertions=sum(checks.values()),runnerSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),python=sys.version,newCPUExecutions=0,newISAForms=0,physicalWakeCount=0)
    target.write_text(json.dumps(r,indent=2)+'\n');print(ID,'PASS',r['assertions'],checks,outcomes)
