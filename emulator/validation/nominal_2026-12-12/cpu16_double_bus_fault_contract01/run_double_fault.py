#!/usr/bin/env python3
"""Normalized CPU16 BERR lifecycle; no bus timing or CPU execution."""
from dataclasses import dataclass, replace, asdict
from itertools import product
from collections import Counter
from pathlib import Path
import argparse, hashlib, json, sys

ID = 'CPU16-G05-DOUBLE-BUS-FAULT-CONTRACT-01-20261212'

@dataclass(frozen=True)
class State:
    epoch: int
    bdm: bool
    phase: str = 'normal'
    pending: bool = False
    completed: int = 0
    accepted: int = 0
    cause: str | None = None


def begin(bdm):
    if type(bdm) is not bool:
        raise ValueError('normalized BDM enable required')
    return State(0, bdm)


def transition(s, event):
    # Events are observations at qualified logical boundaries, not bus cycles.
    if event in ('reset_enabled', 'reset_disabled'):
        return State(s.epoch + 1, event == 'reset_enabled', 'reset_first')
    if s.phase in ('BDM', 'HALT'):
        raise ValueError('terminal: explicit reset required by fixture')
    if event == 'completed_clean' and s.phase == 'normal' and not s.pending:
        return replace(s, completed=s.completed + 1)
    if event == 'completed_with_berr' and s.phase == 'normal' and not s.pending:
        return replace(s, pending=True, completed=s.completed + 1)
    if event == 'accept_berr' and s.phase == 'normal' and s.pending:
        return replace(s, phase='berr_first', pending=False, accepted=s.accepted + 1)
    if event == 'before_first_berr' and s.phase in ('berr_first', 'reset_first'):
        return replace(s, phase='BDM' if s.bdm else 'HALT', cause=s.phase)
    if event == 'first_clean' and s.phase in ('berr_first', 'reset_first'):
        return replace(s, phase='normal', completed=s.completed + 1)
    raise ValueError('unqualified transition')


def group_completed(s, faults):
    # Only an externally qualified completed ordinary instruction.
    if type(faults) is not tuple or not faults or any(type(f) is not bool for f in faults):
        raise ValueError('nonempty normalized observation tuple required')
    return transition(s, 'completed_with_berr' if any(faults) else 'completed_clean')


def qualify():
    checks = Counter(); outcomes = Counter(); matrix = []
    def ck(ok, name):
        if not ok:
            raise AssertionError(name)
        checks[name] += 1
    def deny(fn, name):
        try:
            fn()
        except ValueError:
            ck(True, name)
        else:
            raise AssertionError(name)
    # An independent finite-state oracle: pending and first-instruction windows
    # encoded as distinct symbols rather than boolean latch implementation.
    table = {
        ('N', 'completed_clean'): ('N', 1, 0),
        ('N', 'completed_with_berr'): ('P', 1, 0),
        ('P', 'accept_berr'): ('E', 0, 1),
        ('E', 'first_clean'): ('N', 1, 0),
        ('R', 'first_clean'): ('N', 1, 0),
        ('E', 'before_first_berr'): ('T', 0, 0),
        ('R', 'before_first_berr'): ('T', 0, 0),
    }
    alphabet = ('completed_clean', 'completed_with_berr', 'accept_berr',
                'before_first_berr', 'first_clean', 'reset_enabled', 'reset_disabled')
    # Enumerate every five-event sequence, including rejected transitions.
    for bdm in (False, True):
        for seq in product(alphabet, repeat=5):
            s = begin(bdm); mode = 'N'; en = bdm; epoch = n = a = 0; cause = None
            for event in seq:
                old = s
                if event.startswith('reset_'):
                    mode = 'R'; en = event == 'reset_enabled'; epoch += 1; n = a = 0; cause = None
                    s = transition(s, event)
                elif (mode, event) in table:
                    nextmode, dn, da = table[mode, event]
                    if nextmode == 'T':
                        cause = 'berr_first' if mode == 'E' else 'reset_first'
                    mode = nextmode; n += dn; a += da
                    s = transition(s, event)
                else:
                    deny(lambda: transition(s, event), 'rejected_transition')
                    ck(s == old, 'rejected_state')
                phase = {'N':'normal','P':'normal','R':'reset_first','E':'berr_first',
                         'T':'BDM' if en else 'HALT'}[mode]
                ck(s == State(epoch, en, phase, mode == 'P', n, a, cause), 'oracle_state')
            outcomes[s.phase + ('_pending' if s.pending else '')] += 1
    # Multiple faults belonging to one completed ordinary instruction are
    # coalesced, not interpreted as consecutive exception-entry faults.
    for bdm in (False, True):
        for length in range(1, 9):
            for bits in product((False, True), repeat=length):
                s = begin(bdm); q = group_completed(s, bits)
                ck(q == State(0, bdm, pending=True in bits, completed=1), 'instruction_group')
                if True in bits:
                    p = transition(q, 'accept_berr')
                    ck(p.phase == 'berr_first' and p.accepted == 1, 'one_exception')
                    for fault in (False, True):
                        t = transition(p, 'before_first_berr' if fault else 'first_clean')
                        ck(t.phase == (('BDM' if bdm else 'HALT') if fault else 'normal'), 'first_handler_boundary')
                        if not fault:
                            u = group_completed(t, (True, True))
                            ck(u.pending and u.accepted == 1 and u.phase == 'normal', 'new_fault_after_handler')
    for faults in ((), [], (1,), (None,), True):
        deny(lambda: group_completed(begin(False), faults), 'bad_group')
    for bdm in (False, True):
        for events in [('completed_with_berr','accept_berr','before_first_berr'),
                       ('reset_enabled' if bdm else 'reset_disabled','before_first_berr'),
                       ('completed_with_berr','accept_berr','first_clean','completed_with_berr','accept_berr'),
                       ('reset_enabled' if bdm else 'reset_disabled','first_clean','completed_with_berr','accept_berr')]:
            s = begin(bdm); states = [asdict(s)]
            for event in events:
                s = transition(s, event); states.append(asdict(s))
            matrix.append(dict(bdm=bdm, events=events, states=states))
    return dict(checks), dict(outcomes), matrix

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--report', type=Path, required=True); a = p.parse_args()
    a.report.mkdir(parents=True, exist_ok=True); target = a.report / 'unit.json'
    if target.exists(): raise ValueError('refuse overwrite')
    checks, outcomes, matrix = qualify()
    r = dict(id=ID, status='CONTRACT_UNIT_PASS', runnerSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), python=sys.version,
             sequences=2*7**5, checks=checks, assertions=sum(checks.values()), outcomes=outcomes, examples=matrix,
             newCPUExecutions=0, newISAForms=0, physicalBusCycles=None)
    target.write_text(json.dumps(r, indent=2)+'\n'); print(ID, 'PASS', r['assertions'], checks, outcomes)
