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

