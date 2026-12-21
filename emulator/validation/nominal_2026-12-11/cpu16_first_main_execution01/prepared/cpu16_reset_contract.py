"""Pure CPU16 post-reset architectural reference; NOT an emulator or bus model.
CPU16RM Rev. 1, sections 3.2.4, 9.7.1.1, figure 9-3, printed pp. 9-9/9-10.
"""
from dataclasses import dataclass, asdict

CCR_RESET_KNOWN = 0x80FF  # S, IP, SM, PK after vector load
CCR_RESET_VALUE = 0x80E0  # S=1, IP=7, SM=0; PK supplied by vector
CCR_RETAINED = 0x7F00    # MV,H,EV,N,Z,V,C
VECTOR_WORD_ADDRESSES = (0, 2, 4, 6)
UNSPECIFIED = ('A', 'B', 'E', 'IX', 'IY', 'AM', 'HR', 'IR', 'XMSK', 'YMSK', 'SL')

@dataclass(frozen=True)
class KnownCCR:
    value: int
    known_mask: int
    def __post_init__(self):
        for n in (self.value, self.known_mask):
            if type(n) is not int or not 0 <= n <= 0xFFFF:
                raise ValueError('CCR must be a 16-bit integer')
        if self.value & ~self.known_mask:
            raise ValueError('unknown bits cannot have a claimed value')

@dataclass(frozen=True)
class ResetState:
    kind: str
    pk: int
    pc: int
    sk: int
    sp: int
    zk: int
    iz: int
    xk: int
    yk: int
    ek: int
    ccr: KnownCCR
    bdm_enabled: bool
    first_fetch: int
    stack_address: int
    direct_page: int
    vector_word_addresses: tuple
    unspecified_registers: tuple
    nominal_clt: None = None
    observed_clt: None = None
    physical_clt: None = None

    def to_dict(self):
        return asdict(self)


def reset_reference(vector: bytes, *, kind: str, bkpt: tuple,
                    previous_ccr: KnownCCR | None = None) -> ResetState:
    """Post-vector state, not a model of reset assertion or actual memory reads.

    Fixture policy: reserved nibble zero; word-aligned initial PC. Odd SP is
    accepted. BKPT are sampled logical levels, not waveforms. Warm reset
    retains only the previously known status bits; no fabricated POR flags.
    Other register values and RAM/peripheral policies are left unspecified.
    """
    if type(vector) is not bytes or len(vector) != 8:
        raise ValueError('fixture requires exactly 8 vector bytes')
    if kind not in ('power_on', 'warm'):
        raise ValueError('unsupported reset kind')
    if type(bkpt) is not tuple or len(bkpt) != 2 or any(type(b) is not int or b not in (0, 1) for b in bkpt):
        raise ValueError('two explicit logical BKPT levels required')
    if kind == 'power_on' and previous_ccr is not None:
        raise ValueError('power-on status cannot inherit pre-reset CCR')
    if kind == 'warm' and not isinstance(previous_ccr, KnownCCR):
        raise ValueError('warm reset requires explicit previous CCR knowledge')
    ext, pc, sp, iz = (int.from_bytes(vector[i:i+2], 'big') for i in VECTOR_WORD_ADDRESSES)
    if ext & 0xF000:
        raise ValueError('reserved vector nibble outside fixture scope')
    if pc & 1:
        raise ValueError('odd reset PC outside fixture scope')
    pk, sk, zk = ext & 15, (ext >> 4) & 15, (ext >> 8) & 15
    value, mask = CCR_RESET_VALUE | pk, CCR_RESET_KNOWN
    if previous_ccr is not None:
        value |= previous_ccr.value & CCR_RETAINED
        mask |= previous_ccr.known_mask & CCR_RETAINED
    return ResetState(kind, pk, pc, sk, sp, zk, iz, 0, 0, 0,
                      KnownCCR(value, mask), 0 in bkpt,
                      pk * 65536 + pc, sk * 65536 + sp, zk * 65536 + iz,
                      VECTOR_WORD_ADDRESSES, UNSPECIFIED)
