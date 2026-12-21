"""Additive, synthetic CPU16 reset-vector ingress; not electrical reset.
No changes to legacy reset_regs(), no bus timing or peripheral policy.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class IngressReceipt:
    first_fetch: int
    ccr_value: int
    ccr_known_mask: int
    concrete_ccr: int
    vector_reads: tuple


def reset_ingress(cpu, *, kind, bkpt, prior_known_mask=None, unknown_ccr=None):
    """Initialize the pinned functional core from synthetic vector at 0..7.

    The caller owns memory mapping and all unspecified register values. On POR
    a concrete representative of unknown CCR bits must be explicit. Warm reset
    can reuse the concrete live CCR, without upgrading unknown bits to known.
    Read logging describes model data accesses, not electrical transactions.
    The receipt's knowledge mask describes entry only, not later instructions.
    """
    if kind == 'warm':
        if type(prior_known_mask) is not int or not 0 <= prior_known_mask <= 0xffff:
            raise ValueError('warm reset requires prior_known_mask')
        prior = cpu.ccr()
        if unknown_ccr is not None:
            raise ValueError('warm reset uses existing concrete CCR')
        representative = prior
    elif kind == 'power_on':
        if prior_known_mask is not None or type(unknown_ccr) is not int or not 0 <= unknown_ccr <= 0xffff:
            raise ValueError('POR requires explicit concrete representative and no prior mask')
        representative = unknown_ccr
    else:
        raise ValueError('unsupported reset kind')
    # Validate before touching the core or its logs. This is a flat-memory fixture.
    vector = bytes(cpu.mem[:8])
    if len(vector) != 8 or type(bkpt) is not tuple or len(bkpt) != 2 or any(type(b) is not int or b not in (0, 1) for b in bkpt):
        raise ValueError('invalid vector or BKPT sample')
    extension = int.from_bytes(vector[:2], 'big')
    if extension & 0xf000 or vector[3] & 1:
        raise ValueError('reserved nibble or odd PC outside fixture scope')
    # Independently construct the ingress state; the oracle is used by tests.
    mask = 0x80ff | ((prior_known_mask & 0x7f00) if kind == 'warm' else 0)
    concrete = 0x80e0 | (extension & 15) | (representative & 0x7f00)
    value = concrete & mask
    cpu.reads.clear(); cpu.writes.clear()
    words = tuple(cpu.rw(a) for a in (0, 2, 4, 6))
    if b''.join(w.to_bytes(2, 'big') for w in words) != vector:
        raise RuntimeError('unstable reset vector outside flat-memory fixture')
    ext, pc, sp, iz = words
    cpu.zk, cpu.sk, cpu.pk = (ext >> 8) & 15, (ext >> 4) & 15, ext & 15
    cpu.pc, cpu.sp, cpu.iz = pc, sp, iz
    cpu.xk = cpu.yk = cpu.ek = 0
    cpu.set_ccr(concrete)
    cpu.bdm_enabled = (0 in bkpt)
    cpu.suspended = None
    cpu._lpstop_ip = None
    cpu.steps = 0
    if hasattr(cpu, 'ins'):
        del cpu.ins
    return IngressReceipt(cpu.pk << 16 | cpu.pc, value,
                          mask, cpu.ccr(), words)
