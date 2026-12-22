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


