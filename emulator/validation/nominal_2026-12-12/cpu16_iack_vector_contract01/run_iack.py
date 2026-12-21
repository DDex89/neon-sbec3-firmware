#!/usr/bin/env python3
"""CPU16RM logical IACK outcomes and vector fetch; no bus or CPU execution."""
from dataclasses import dataclass, replace, asdict
from itertools import product
from pathlib import Path
import argparse, hashlib, json, sys

ID = 'CPU16-G05-IACK-VECTOR-CONTRACT-01-20261212'

def integer(value, lo, hi):
    return type(value) is int and lo <= value <= hi

def vector_address(number):
    if not integer(number, 0, 255):
        raise ValueError('8-bit vector required')
    return number * 2

def vector_class(number):
    vector_address(number)
    if number < 4: return 'reset_words'
    if number < 9: return 'other_exception'
    if number == 0x0f: return 'uninitialized'
    if 0x11 <= number <= 0x17: return 'autovector'
    if number == 0x18: return 'spurious'
    if number >= 0x38: return 'user'
    return 'reserved'

@dataclass(frozen=True)
class State:
    level: int
    phase: str = 'await_iack'
    source: str | None = None
    vector: int | None = None
    address: int | None = None
    handler: int | None = None
    reason: str | None = None
    logical_iack: int = 0
    logical_fetch: int = 0

def begin(level):
    if not integer(level, 1, 7): raise ValueError('IRQ level 1..7 required')
    return State(level)

def acknowledge(s, kind, number=None):
    if s.phase != 'await_iack': raise ValueError('IACK phase required')
    if kind == 'pending' and number is None: return s
    if kind == 'device':
        if not integer(number, 0, 255): raise ValueError('invalid device vector')
        vector = number
    elif kind in ('avec', 'berr') and number is None:
        vector = 0x10 + s.level if kind == 'avec' else 0x18
    else: raise ValueError('invalid normalized IACK response')
    # Restrict device-supplied numbers to assignable/uninitialized vectors.
    # This is host admission, not a claim about silicon handling reserved values.
    allowed = kind != 'device' or vector_class(vector) in ('user', 'uninitialized')
    return replace(s, phase='await_fetch' if allowed else 'blocked', source=kind,
                   vector=vector, address=vector_address(vector), logical_iack=1,
                   reason=None if allowed else 'device_vector_out_of_scope')

def fetch(s, *, space, address, width, outcome, word=None):
    if s.phase != 'await_fetch': raise ValueError('vector fetch phase required')
    if space != 'data' or not integer(address,0,0x1fe) or address != s.address or type(width) is not int or width != 2:
        raise ValueError('exact bank-zero data word required')
    if outcome == 'fault' and word is None:
        return replace(s,phase='blocked',reason='vector_fetch_fault_unqualified',logical_fetch=1)
    if outcome != 'word' or not integer(word,0,0xffff): raise ValueError('invalid normalized fetch response')
    if word & 1:
        return replace(s,phase='blocked',reason='odd_handler_out_of_scope',logical_fetch=1)
    return replace(s,phase='ready',handler=word,logical_fetch=1)

def qualify():
    counts={}
    def ck(ok,k):
        if not ok: raise AssertionError(k)
        counts[k]=counts.get(k,0)+1
    def reject(fn,k):
        try: fn()
        except ValueError: ck(True,k)
        else: ck(False,k)
    expected=['reset_words']*4+['other_exception']*5+['reserved']*6+['uninitialized','reserved']+['autovector']*7+['spurious']+['reserved']*31+['user']*200
    for n in range(256):
        ck(vector_address(n)==n<<1 and vector_class(n)==expected[n],'vector_map')
    for level in range(1,8):
        s=begin(level)
        ck(acknowledge(s,'pending') is s,'pending')
        for kind,n in [('device',n) for n in range(256)]+[('avec',None),('berr',None)]:
            a=acknowledge(s,kind,n)
            v=n if kind=='device' else (16+level if kind=='avec' else 24)
            ok=kind!='device' or v==15 or v>=56
            ck((a.level,a.source,a.vector,a.address,a.logical_iack,a.logical_fetch,a.handler)==(level,kind,v,2*v,1,0,None),'ack_matrix')
            ck(a.phase==('await_fetch' if ok else 'blocked') and a.reason==(None if ok else 'device_vector_out_of_scope'),'admission')
            reject(lambda:acknowledge(a,kind,n),'duplicate_ack')
            if not ok:
                reject(lambda:fetch(a,space='data',address=2*v,width=2,outcome='word',word=0),'blocked_fetch')
                continue
            def read(word=None,outcome='word',**kw):
                args=dict(space='data',address=2*v,width=2,outcome=outcome,word=word);args.update(kw)
                return fetch(a,**args)
            for w in (0,2,0x1234,0xfffe,1,0xffff):
                b=read(w)
                ck((b.phase,b.handler,b.reason,b.logical_fetch,b.logical_iack)==(('blocked',None,'odd_handler_out_of_scope',1,1) if w&1 else ('ready',w,None,1,1)),'fetch_word')
                reject(lambda:fetch(b,space='data',address=2*v,width=2,outcome='word',word=0),'duplicate_fetch')
            b=read(outcome='fault')
            ck((b.phase,b.reason,b.handler,b.logical_fetch)==('blocked','vector_fetch_fault_unqualified',None,1),'fetch_fault')
            for kw in ({'space':'program'},{'space':'cpu'},{'address':2*v+2},{'width':1},{'width':True},{'word':-1},{'word':65536},{'word':True},{'outcome':'pending'},{'outcome':'fault','word':2}):
                reject(lambda:read(**kw),'bad_fetch')
            ck(a==acknowledge(s,kind,n) and s==begin(level),'immutable')
        reject(lambda:fetch(s,space='data',address=0,width=2,outcome='word',word=0),'fetch_before_ack')
        for kind,n in [('device',None),('device',True),('device',-1),('device',256),('avec',1),('berr',1),('pending',1),('unknown',None)]:
            reject(lambda:acknowledge(s,kind,n),'bad_ack')
    for n in (-1,0,8,True,None,1.0): reject(lambda:begin(n),'bad_level')
    for n in (-1,256,True,None,1.0): reject(lambda:vector_address(n),'bad_vector')
    return counts

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    a.report.mkdir(parents=True,exist_ok=True)
    if (a.report/'unit.json').exists(): raise ValueError('refuse overwrite')
    counts=qualify()
    report=dict(id=ID,status='CONTRACT_UNIT_PASS',counts=counts,assertions=sum(counts.values()),runnerSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),python=sys.version,newCPUExecutions=0,newISAForms=0,physicalIackCount=0,nominalClt=None,observedClt=None,physicalClt=None,limits=['normalized exclusive response','already selected level and caller-established stack/IP phase','device vector admission is host policy','no timeout inference','fetch fault and odd handler blocked without hardware exception claim','no IARB, physical bus, wake, or stock ROM'])
    (a.report/'unit.json').write_text(json.dumps(report,indent=2)+'\n')
    print(ID,'PASS',json.dumps(counts,sort_keys=True),'assertions',report['assertions'])
