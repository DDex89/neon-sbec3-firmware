#!/usr/bin/env python3
"""Synthetic IRQ7 recognition contract, not exception entry or physical pin timing."""
from dataclasses import dataclass, replace, asdict
from itertools import product
import argparse, hashlib, json, sys
from pathlib import Path

ID = 'CPU16-G05-IRQ7-RECOGNITION-CONTRACT-01-20261212'
DELAY = frozenset(('ANDP','ORP','TAP','TDP'))
WINDOWS = ('boundary','in_instruction','higher_exception','first_handler_instruction')
MODES = ('running','WAI','LPSTOP','BGND')
def require(ok, msg):
    if not ok: raise AssertionError(msg)
def valid_ip(ip):
    if ip is not None and (type(ip) is not int or not 0 <= ip <= 7):
        raise ValueError('IP must be known 0..7 or None')
def epoch_check(s, epoch):
    if epoch != s.epoch: raise ValueError('stale epoch')

@dataclass(frozen=True)
class State:
    epoch: str
    ip: int | None
    samples: int = 0
    previous: bool | None = None
    armed: bool = False
    qualified: bool = False
    pending: bool = False
    retired: int = 0
    delay: bool = False
    acknowledged: int = 0

def begin(epoch, ip, previous=None):
    valid_ip(ip)
    if not isinstance(epoch,str) or not epoch.strip() or (previous is not None and previous.epoch == epoch):
        raise ValueError('fresh epoch required')
    return State(epoch,ip)

def sample(s, *, epoch, index, asserted):
    epoch_check(s,epoch)
    if type(index) is not int or index != s.samples or type(asserted) is not bool:
        raise ValueError('consecutive normalized sample required')
    if not asserted:
        return replace(s,samples=index+1,previous=False,armed=True,qualified=False,pending=False)
    qualified = s.previous is True
    trigger = qualified and s.armed and not s.qualified
    return replace(s,samples=index+1,previous=True,qualified=qualified,
                   armed=s.armed and not trigger,pending=s.pending or trigger)

def retire(s, *, epoch, ordinal, mnemonic, ip_after):
    epoch_check(s,epoch); valid_ip(ip_after)
    if type(ordinal) is not int or ordinal != s.retired+1:
        raise ValueError('completed retirement ordinal')
    if not isinstance(mnemonic,str) or not mnemonic or not mnemonic.isascii() or not mnemonic.isalnum() or mnemonic != mnemonic.upper():
        raise ValueError('canonical mnemonic')
    # Only observed, known IP transitions at completed boundaries.
    # Ambiguous transitions during debounce are outside the contract.
    trigger = s.qualified and s.ip == 7 and ip_after is not None and ip_after < 7
    return replace(s,ip=ip_after,retired=ordinal,delay=mnemonic in DELAY,
                   pending=s.pending or trigger)

def decide(s, *, epoch, mode='running', window='boundary', fault=False):
    if mode not in MODES or window not in WINDOWS or type(fault) is not bool:
        raise ValueError('invalid context')
    blockers=[]
    if epoch != s.epoch: blockers.append('stale_epoch')
    if fault: blockers.append('fault_latched')
    if window != 'boundary': blockers.append(window)
    if s.delay: blockers.append('post_mask_delay')
    if mode == 'BGND': blockers.append('BGND')
    # LPSTOP IRQ7 clock-domain/wakeup behavior intentionally not inferred.
    if mode == 'LPSTOP': blockers.append('lpstop_unqualified')
    return dict(eligible=bool(s.pending and s.qualified and not blockers),
                blockers=blockers,pending=s.pending,qualified=s.qualified,
                ip=s.ip,nominalClt=None,observedClt=None,physicalClt=None)

def accept_mock(s, *, epoch, mode='running', window='boundary', fault=False):
    """Consume one host eligibility token; NOT CPU IACK, no IP modification."""
    if not decide(s,epoch=epoch,mode=mode,window=window,fault=fault)['eligible']:
        raise ValueError('no eligible IRQ7 token')
    return replace(s,pending=False,acknowledged=s.acknowledged+1)

def qualify():
    counts={}
    def ck(ok, group, detail):
        require(ok,(group,detail));counts[group]=counts.get(group,0)+1
    def feed(s, seq):
        for a in seq:s=sample(s,epoch=s.epoch,index=s.samples,asserted=bool(a))
        return s
    def d(s,**kw):return decide(s,epoch=s.epoch,**kw)
    def ready(ip):return feed(begin('a',ip),(0,1,1))
    def retired(s,m,ip):return retire(s,epoch=s.epoch,ordinal=s.retired+1,mnemonic=m,ip_after=ip)
    def ack(s):return accept_mock(s,epoch=s.epoch)
    def reject(fn,group):
        try:fn()
        except ValueError:ck(True,group,'rejected')
        else:ck(False,group,'accepted invalid input')

    # Independent oracle: after the most recent inactive observation,
    # an uninterrupted run of >=2 active observations qualifies an edge.
    # No claim about a line already active at reset.
    for n in range(9):
        for seq in product((0,1),repeat=n):
            for ip in (*range(8),None):
                s=feed(begin('a',ip),seq)
                trailing=0
                for a in reversed(seq):
                    if not a:break
                    trailing+=1
                expected=0 in seq and trailing>=2
                ck(d(s)['eligible']==expected,'sample_sequences',(seq,ip))
    for before,after in product((*range(8),None),repeat=2):
        s=ack(ready(before))
        t=retired(s,'RTI',after)
        ck(d(t)['eligible']==(before==7 and after is not None and after<7),'ip_transitions',(before,after))
        t=retired(feed(s,(0,)),'RTI',after)
        ck(not d(t)['eligible'],'released_ip_transitions',(before,after))
    for ip in (*range(8),None):
        s=ack(ready(ip))
        t=feed(s,(1,1,1,1))
        ck(not d(t)['eligible'],'hold_no_repeat',ip)
        ck(d(feed(t,(0,1,1)))['eligible'],'release_reassert',ip)
        ck(not d(feed(ready(ip),(0,)))['eligible'],'withdraw_before_ack',ip)
        ck(not d(feed(begin('a',ip),(1,1,1)))['eligible'],'unknown_reset_baseline',ip)
        reject(lambda:ack(t),'double_accept')
    for m in DELAY:
        s=retired(ack(ready(7)),m,0)
        ck(s.pending and not d(s)['eligible'],'delay',m)
        ck(not d(feed(s,(1,1)))['eligible'],'delay_samples',m)
        ck(d(retired(s,'NOP',0))['eligible'],'delay_release',m)
        ck(not d(retired(s,'ORP',0))['eligible'],'delay_chain',m)
        ck(not d(s,fault=True)['eligible'] and s.retired==1,'fault_no_retire',m)
    for mode,window,fault in product(MODES,WINDOWS,(False,True)):
        s=ready(7); before=s
        t=d(s,mode=mode,window=window,fault=fault)
        expected=mode in ('running','WAI') and window=='boundary' and not fault
        ck(t['eligible']==expected and s==before,'context_matrix',(mode,window,fault))
        if not expected:reject(lambda:accept_mock(s,epoch='a',mode=mode,window=window,fault=fault),'blocked_accept')
    s=ready(7)
    ck(not decide(s,epoch='stale')['eligible'],'stale_decision',0)
    t=begin('b',7,s)
    ck(not d(t)['eligible'] and t.samples==t.retired==t.acknowledged==0,'fresh_epoch',0)
    for fn in (lambda:begin('a',7,s),lambda:sample(s,epoch='b',index=3,asserted=True),
               lambda:sample(s,epoch='a',index=4,asserted=True),lambda:sample(s,epoch='a',index=3,asserted=1),
               lambda:retire(s,epoch='a',ordinal=2,mnemonic='NOP',ip_after=7),
               lambda:retire(s,epoch='a',ordinal=1,mnemonic='nop',ip_after=7),
               lambda:retire(s,epoch='a',ordinal=1,mnemonic='NOP',ip_after=8),
               lambda:accept_mock(s,epoch='b'),lambda:decide(s,epoch='a',fault=0)):
        reject(fn,'invalid_input')
    ck(all(d(s)[k] is None for k in ('nominalClt','observedClt','physicalClt')),'null_timing',0)
    return counts

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    a.report.mkdir(parents=True,exist_ok=True)
    counts=qualify()
    result=dict(id=ID,status='CONTRACT_UNIT_PASS',counts=counts,assertions=sum(counts.values()),
                runnerSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                python=sys.version,reference='CPU16RM sections 5.11, 9.7.1.4, 9.7.2',
                newCPUExecutions=0,newISAForms=0,nominalClt=None,observedClt=None,physicalClt=None,
                limits=['known inactive baseline','single host token; no physical IACK','LPSTOP excluded',
                        'IP change during debounce excluded','no arbitration, entry, or hardware timing'])
    (a.report/'unit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(ID,'PASS',json.dumps(counts,sort_keys=True), 'assertions',result['assertions'])
