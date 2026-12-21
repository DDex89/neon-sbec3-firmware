#!/usr/bin/env python3
"""Synthetic same-level IARB ownership; no device or bus implementation."""
from dataclasses import dataclass, asdict
from itertools import product, permutations
from pathlib import Path
import argparse, hashlib, json, sys
from collections import Counter

ID = 'CPU16-G05-IARB-CONTRACT-01-20261212'

@dataclass(frozen=True)
class Module:
    name: str
    level: int
    iarb: int
    asserted: bool

@dataclass(frozen=True)
class Decision:
    outcome: str
    owner: str | None
    contenders: tuple


def integer(v, lo, hi):
    return type(v) is int and lo <= v <= hi


def select(level, modules):
    if not integer(level, 1, 7) or type(modules) is not tuple:
        raise ValueError('level or immutable tuple required')
    names = set()
    for m in modules:
        if (type(m) is not Module or type(m.name) is not str or not m.name.strip()
                or m.name in names or not integer(m.level, 1, 7)
                or not integer(m.iarb, 0, 15) or type(m.asserted) is not bool):
            raise ValueError('invalid module snapshot')
        names.add(m.name)
    eligible = tuple(sorted((m for m in modules if m.asserted and m.level == level),
                            key=lambda m: m.name))
    ids = tuple(m.name for m in eligible)
    if not eligible:
        return Decision('empty_unqualified', None, ids)
    values = [m.iarb for m in eligible]
    if not any(values):
        return Decision('zero_no_contention', None, ids)
    positive = [v for v in values if v]
    if len(set(positive)) != len(positive):
        return Decision('duplicate_positive_blocked', None, ids)
    if 0 in values:
        return Decision('mixed_zero_blocked', None, ids)
    return Decision('owner', max(eligible, key=lambda m: m.iarb).name, ids)


def qualify():
    checks, outcomes = Counter(), Counter()
    matrix = []
    def ck(ok, key):
        if not ok:
            raise AssertionError(key)
        checks[key] += 1
    def test(level, modules, outcome, owner, group):
        before = repr(modules)
        q = select(level, modules)
        expected = tuple(sorted(m.name for m in modules if m.asserted and m.level == level))
        ck(q == Decision(outcome, owner, expected), group)
        ck(repr(modules) == before, 'immutable')
        return q
    for level in range(1, 8):
        for a,b in product(range(16), repeat=2):
            modules = (Module('A',level,a,True), Module('B',level,b,True))
            if a == b:
                outcome,owner = ('zero_no_contention' if a == 0 else 'duplicate_positive_blocked'),None
            elif a*b == 0:
                outcome,owner = 'mixed_zero_blocked',None
            else:
                outcome,owner = 'owner','A' if a>b else 'B'
            q = test(level,modules,outcome,owner,'pair')
            ck(select(level,modules[::-1]) == q,'pair_order')
            outcomes['pair:'+outcome] += 1
            matrix.append(dict(level=level,iarb=[a,b],decision=asdict(q)))
        for a in range(16):
            outcome,owner = ('owner','A') if a else ('zero_no_contention',None)
            q=test(level,(Module('A',level,a,True),),outcome,owner,'single')
            outcomes['single:'+outcome] += 1
            matrix.append(dict(level=level,iarb=[a],decision=asdict(q)))
        other = level%7+1
        for a,b,c in product((0,1,8,15),repeat=3):
            modules=(Module('A',level,a,True),Module('B',other,b,True),Module('C',level,c,False))
            q=test(level,modules,'owner' if a else 'zero_no_contention','A' if a else None,'filter')
            for order in permutations(modules):
                ck(select(level,order)==q,'filter_order')
        test(level,(),'empty_unqualified',None,'empty')
        test(level,(Module('A',other,15,True),Module('B',level,15,False)),
             'empty_unqualified',None,'withdrawn')
        for values,outcome,owner in (((1,8,15),'owner','C'),((1,1,15),'duplicate_positive_blocked',None),
                                     ((0,1,15),'mixed_zero_blocked',None),((0,0,0),'zero_no_contention',None),
                                     ((0,1,1),'duplicate_positive_blocked',None)):
            modules=tuple(Module(n,level,v,True) for n,v in zip('ABC',values))
            for order in permutations(modules):
                test(level,order,outcome,owner,'three_modules')
    valid=Module('A',1,1,True)
    bad=[(0,()),(8,()),(True,()),(1,[]),(1,(None,)),(1,(valid,valid)),
         (1,(Module('',1,1,True),)),(1,(Module(' ',1,1,True),)),
         (1,(Module('A',0,1,True),)),(1,(Module('A',8,1,True),)),
         (1,(Module('A',True,1,True),)),(1,(Module('A',1,-1,True),)),
         (1,(Module('A',1,16,True),)),(1,(Module('A',1,True,True),)),
         (1,(Module('A',1,1,1),))]
    for level,modules in bad:
        try:select(level,modules)
        except ValueError:ck(True,'invalid')
        else:raise AssertionError('accepted invalid snapshot')
    ck(dict(outcomes)=={'pair:zero_no_contention':7,'pair:mixed_zero_blocked':210,
        'pair:duplicate_positive_blocked':105,'pair:owner':1470,
        'single:zero_no_contention':7,'single:owner':105},'matrix_totals')
    ck(len(matrix)==1904,'matrix_size')
    return checks,outcomes,matrix


def main():
    p=argparse.ArgumentParser();p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    a.report.mkdir(parents=True,exist_ok=True)
    target=a.report/'unit.json'
    if target.exists():raise ValueError('refuse overwrite')
    checks,outcomes,matrix=qualify()
    r=dict(id=ID,status='CONTRACT_UNIT_PASS',checks=dict(checks),assertions=sum(checks.values()),
           outcomes=dict(outcomes),matrix=matrix,runnerSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
           python=sys.version,newCPUExecutions=0,newISAForms=0,physicalIackCount=0,
           nominalClt=None,observedClt=None,physicalClt=None,rom=None)
    target.write_text(json.dumps(r,indent=2)+'\n')
    print(ID,'PASS',r['assertions'],dict(checks),dict(outcomes))

if __name__=='__main__':main()
