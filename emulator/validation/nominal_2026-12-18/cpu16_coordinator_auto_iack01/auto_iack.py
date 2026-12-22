"""Explicit, serialized automatic IACK selection for the synthetic timer bank.

No hardware response timing, autonomous vector fetch, or implicit timer clock.
"""
from dataclasses import dataclass, asdict
from timer_mmio import TimerMMIO, AdmissionError
from iarb_contract_excerpt import select

@dataclass(frozen=True)
class Response:
    module: str
    kind: str
    number: int | None = None

@dataclass(frozen=True)
class Attempt:
    epoch: int
    ticket_revision: int
    level: int
    owner_revision: int
    contention: str
    selected: str | None
    origin: str | None
    kind: str
    number: int | None
    phase: str
    logical_iack: int

class AutoIACK(TimerMMIO):
    def __init__(self,cpu,make_ledger,bank,responses,reset_registers='clear'):
        names={s.name for s in bank.specs}
        if (type(responses) is not tuple or len(responses)!=len(names) or
            any(type(r) is not Response or type(r.module) is not str or
                type(r.kind) is not str or r.kind not in ('avec','device','berr','pending') or
                (type(r.number) is not int or not 0<=r.number<=255
                 if r.kind=='device' else r.number is not None)
                for r in responses) or {r.module for r in responses}!=names):
            raise ValueError('exact response configuration')
        self.responses=responses
        self.attempts=()
        super().__init__(cpu,make_ledger,bank,reset_registers)
    def _fingerprint(self):
        return super()._fingerprint()+(self.responses,self.attempts)
    def _summary(self):
        return dict(super()._summary(),
                    autoResponses=[asdict(r) for r in self.responses],
                    automaticAttempts=len(self.attempts),
                    lastAutomaticAttempt=None if not self.attempts else asdict(self.attempts[-1]))
    def acknowledge(self,t,offer,origin,kind,number=None):
        # The configured response adapter is the only public completion path.
        return self._op(self._manual_denied)
    def _manual_denied(self):
        raise AdmissionError('automatic IACK owns response')
    def auto_acknowledge(self,t):
        return self._op(self._auto_respond,t)
    def _auto_respond(self,t):
        self._require(t,'await_iack')
        offer=self.owner.offer()
        d=offer.decision
        if (self.modules!=self.bank.modules() or d!=select(t.level,self.modules)
            or self.owner._state!=self.tx):
            self._seal('fault')
            raise AdmissionError('automatic IACK snapshot mismatch')
        if d.outcome=='owner':
            r=next(r for r in self.responses if r.module==d.owner)
            kind,number=r.kind,r.number
            origin=d.owner if kind in ('avec','device') else None
        elif d.outcome=='zero_no_contention':
            # Existing logical zero-contention contract permits spurious only.
            kind,number,origin='berr',None,None
        else:
            # Never guess a responder, force a BERR, or silently clear contention.
            raise AdmissionError('automatic IACK unresolved contention: '+d.outcome)
        tx=super()._respond(t,offer,origin,kind,number)
        self.attempts+=(Attempt(t.epoch,t.revision,t.level,offer.revision,d.outcome,
                               d.owner,origin,kind,number,tx.phase,tx.logical_iack),)
        return tx
