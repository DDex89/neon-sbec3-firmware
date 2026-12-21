#!/usr/bin/env python3
"""Pure CPU16 reset projection, not a bus or production CPU reset."""
from dataclasses import dataclass, replace, asdict
from itertools import product
from collections import Counter
from pathlib import Path
import argparse, hashlib, json

ID = 'CPU16-G05-RESET-CONTRACT-01-20261212'
PRESERVE = 0x7f00
FIXED = 0x80e0
ADDR = (0, 2, 4, 6)


def uint(x, maximum):
    return type(x) is int and 0 <= x <= maximum


@dataclass(frozen=True)
class Reset:
    epoch: int
    kind: str
    ccr: int
    known: int
    phase: str = 'asserted'
    words: tuple = ()
    reason: str | None = None


def assertion(epoch, kind, old_ccr, old_known):
    if not uint(epoch, 2**63-1) or kind not in ('warm', 'por'):
        raise ValueError('reset identity')
    if not uint(old_ccr, 65535) or not uint(old_known, 65535):
        raise ValueError('CCR input')
    kept = (old_known & PRESERVE) if kind == 'warm' else 0
    # Unknown bits are canonical zero placeholders, not measured values.
    return Reset(epoch, kind, (old_ccr & kept) | FIXED, kept | 0x80ff)


def release(s):
    if s.phase != 'asserted':
        raise ValueError('release phase')
    return replace(s, phase='vectors')


def read(s, address, word=None, *, fault=False):
    if s.phase != 'vectors' or not uint(address, 6) or address != ADDR[len(s.words)]:
        raise ValueError('ordered reset vector required')
    if type(fault) is not bool:
        raise ValueError('fault type')
    if fault:
        if word is not None:
            raise ValueError('fault has no word')
        return replace(s, phase='blocked', reason='reset_vector_fault_unqualified')
    if not uint(word, 65535):
        raise ValueError('word required')
    words = s.words + (word,)
    if len(words) < 4:
        return replace(s, words=words)
    # Conservative fixture admission, not silicon reserved/alignment behavior.
    reason = ('reserved_nibble_unqualified' if words[0] & 0xf000 else
              'odd_pc_unqualified' if words[1] & 1 else
              'odd_sp_unqualified' if words[2] & 1 else None)
    return replace(s, words=words, phase='blocked' if reason else 'ready',
                   reason=reason, ccr=s.ccr if reason else (s.ccr & 0xfff0) | (words[0] & 15))


def projection(s):
    if s.phase != 'ready':
        raise ValueError('no admitted reset projection')
    k, pc, sp, iz = s.words
    return dict(pc=((k & 15)<<16)|pc, sp=(((k>>4)&15)<<16)|sp,
                iz=iz, k=(k>>8)&15, ccr=s.ccr, known=s.known)


def qualify():
    counts = Counter()
    def check(ok, name):
        if not ok: raise AssertionError(name)
        counts[name] += 1
    def reject(fn, name):
        try: fn()
        except ValueError: check(True, name)
        else: raise AssertionError('accepted '+name)
    def complete(s, words):
        s = release(s)
        for a,w in zip(ADDR,words): s = read(s,a,w)
        return s
    for z,sk,pk in product(range(16),repeat=3):
        s=complete(assertion(1,'warm',0x55ff,65535),((z<<8)|(sk<<4)|pk,0xfffe,0x1234,0xabcd))
        p=projection(s)
        check(p==dict(pc=pk*65536+65534,sp=sk*65536+4660,iz=43981,k=z,ccr=0xd5e0|pk,known=65535),'banks')
    for bits,pk in product(range(128),range(16)):
        s=complete(assertion(2,'warm',bits*256+255,65535),(pk,0,2,3))
        check(projection(s)['ccr']==(0x80e0+bits*256+pk),'warm_ccr')
    for pk in range(16):
        s=complete(assertion(3,'por',65535,65535),(pk,0,2,3))
        check((s.ccr,s.known)==(0x80e0|pk,0x80ff),'por_ccr')
    for bits,mask in product(range(128),repeat=2):
        s=assertion(4,'warm',bits*256,mask*256)
        check((s.ccr,s.known)==(0x80e0|((bits&mask)<<8),0x80ff|(mask<<8)),'partial_known')
    for n in range(4):
        s=release(assertion(5,'warm',0,65535))
        for a in ADDR[:n]: s=read(s,a,0)
        reject(lambda:projection(s),'premature_projection')
        for a in ADDR:
            if a!=ADDR[n]: reject(lambda a=a:read(s,a,0),'wrong_order')
        for w in (-1,65536,True,None): reject(lambda w=w:read(s,ADDR[n],w),'bad_word')
        blocked=read(s,ADDR[n],fault=True)
        check(blocked.phase=='blocked' and blocked.words==s.words and blocked.reason=='reset_vector_fault_unqualified','fault_prefix')
        reject(lambda:read(blocked,ADDR[n],0),'blocked_read')
        reject(lambda:projection(blocked),'blocked_projection')
        reject(lambda:read(s,ADDR[n],0,fault=True),'fault_payload')
    for words,reason in [((0xf000,0,0,0),'reserved_nibble_unqualified'),((0,1,0,0),'odd_pc_unqualified'),((0,0,1,0),'odd_sp_unqualified')]:
        s=complete(assertion(6,'warm',0,65535),words)
        check(s.phase=='blocked' and s.reason==reason,'host_admission')
        reject(lambda:projection(s),'blocked_projection')
    s=assertion(7,'warm',65535,65535)
    check(s.phase=='asserted' and s.words==() and s.ccr==0xffe0,'assertion')
    reject(lambda:read(s,0,0),'before_release')
    reject(lambda:release(release(s)),'duplicate_release')
    ready=complete(s,(0,0,0,0))
    reject(lambda:read(ready,0,0),'closed_read')
    for args in [(-1,'warm',0,0),(True,'warm',0,0),(0,'bad',0,0),(0,'por',-1,0),(0,'warm',0,65536)]:
        reject(lambda args=args:assertion(*args),'bad_input')
    return dict(counts),sum(counts.values())


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    a.report.mkdir(parents=True,exist_ok=True)
    counts,total=qualify()
    r=dict(id=ID,status='CONTRACT_UNIT_PASS',counts=counts,assertions=total,
           runnerSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),newCPUExecutions=0,newISAForms=0)
    (a.report/'unit.json').write_text(json.dumps(r,indent=2)+'\n')
    print(ID,'PASS',total,counts)
