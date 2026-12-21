"""Synthetic first-Main boundary contract, not a hardware/peripheral model."""
from dataclasses import dataclass
import re

@dataclass(frozen=True)
class Boundary:
    pc: int
    expected_pc: int
    ccr: int
    known_mask: int
    suspended: str | None
    retired: int
    expected_retired: int
    stack_frame_injected: bool
    epoch: str

@dataclass(frozen=True)
class PeripheralReceipt:
    name: str
    epoch: str
    status: str  # ready, unknown, failed
    evidence_sha256: str | None = None


def assess(boundary, *, required_ccr_mask, required_peripherals, receipts,
           peripheral_requirements_declared):
    """Separate entry reached from permission to run a declared Main fixture.

    A receipt is a claim by its producer, not independent hardware proof.
    No default readiness, reset values, time or interrupt arbitration.
    Explicit empty requirements are permitted only for CPU-only fixtures.
    """
    b=boundary
    for n in (b.pc,b.expected_pc):
        if type(n) is not int or not 0<=n<=0xfffff or n&1: raise ValueError('PC')
    for n in (b.ccr,b.known_mask,required_ccr_mask):
        if type(n) is not int or not 0<=n<=0xffff: raise ValueError('CCR')
    for n in (b.retired,b.expected_retired):
        if type(n) is not int or n<0: raise ValueError('retirement count')
    if type(b.stack_frame_injected) is not bool or type(peripheral_requirements_declared) is not bool: raise ValueError('boolean')
    if not isinstance(b.epoch,str) or not b.epoch: raise ValueError('epoch')
    req=tuple(required_peripherals)
    if any(not isinstance(n,str) or not n for n in req) or len(set(req))!=len(req): raise ValueError('requirements')
    by={}
    for r in receipts:
        if not isinstance(r,PeripheralReceipt) or not r.name or r.name in by or r.status not in ('ready','unknown','failed'): raise ValueError('receipt')
        if r.status=='ready' and (not isinstance(r.evidence_sha256,str) or not re.fullmatch('[0-9a-f]{64}',r.evidence_sha256)): raise ValueError('ready without evidence')
        by[r.name]=r
    blockers=[]
    if b.pc!=b.expected_pc: blockers.append('wrong_entry')
    if b.suspended is not None: blockers.append('suspended')
    if b.retired!=b.expected_retired: blockers.append('retirement_mismatch')
    if b.stack_frame_injected: blockers.append('synthetic_return_frame')
    if (b.ccr&15)!=(b.pc>>16) or b.known_mask&15!=15: blockers.append('pc_ccr_inconsistent')
    reached=not blockers
    if required_ccr_mask&~b.known_mask: blockers.append('required_ccr_unknown')
    if not peripheral_requirements_declared: blockers.append('peripheral_requirements_undeclared')
    for name in sorted(req):
        r=by.get(name)
        if r is None: blockers.append('missing:'+name)
        elif r.epoch!=b.epoch: blockers.append('stale:'+name)
        elif r.status!='ready': blockers.append(r.status+':'+name)
    return {'entryReached':reached,'mainAdmitted':not blockers,'blockers':blockers,
            'nominalClt':None,'observedClt':None,'physicalClt':None}
