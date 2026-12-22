"""Opt-in explicit timer samples during logical IACK/fetch wait.

Accepted IRQ level is fixed. Refresh same transaction ownership only before
acknowledge; thereafter keep its owner/vector frozen while live requests evolve.
This is a serialized synthetic policy, not physical CPU16 timing.
"""
from dataclasses import dataclass, asdict
from auto_iack import AutoIACK
from coordinator import AdmissionError, mask, nmi

@dataclass(frozen=True)
class PendingTick:
    epoch: int
    ticket_revision: int
    level: int
    phase: str
    tick: int
    flags: int
    enabled: int
    bits: int
    seven: bool
    owner_revision_before: int
    owner_revision_after: int
    owner_before: str | None
    owner_after: str | None
    vector: int | None

class PendingClock(AutoIACK):
    def __init__(self,*args,**kw):
        self.pending_ticks=()
        super().__init__(*args,**kw)
    def _fingerprint(self):
        return super()._fingerprint()+(self.pending_ticks,)
    def _summary(self):
        return dict(super()._summary(),pendingTicks=len(self.pending_ticks),
                    lastPendingTick=None if not self.pending_ticks else asdict(self.pending_ticks[-1]),
                    maskSamples=self.m.sample_count,irq7Samples=self.n.samples,
                    maskQualified=self.m.qualified,irq7Qualified=self.n.qualified,
                    irq7Pending=self.n.pending)
    def checked_auto_acknowledge(self,t,observed_offer):
        """Optional host lease check; configuration, not caller, supplies response."""
        return self._op(self._checked_auto_respond,t,observed_offer)
    def _checked_auto_respond(self,t,observed_offer):
        self._require(t,'await_iack')
        current=self.owner.offer()
        if type(observed_offer) is not type(current) or observed_offer!=current:
            raise AdmissionError('stale/foreign ownership offer')
        return super()._auto_respond(t)
    def _tick(self):
        if self.state=='running':return super()._tick()
        if self.state not in ('await_iack','await_fetch'):
            raise AdmissionError('timer phase')
        t=self.ticket;phase=self.state
        self._require(t,phase)
        if (self.active is not None or self.window!='higher_exception' or
            self.owner is None or self.owner._state!=self.tx or
            self.modules!=self.bank.modules() or self.m.epoch!=str(self.epoch) or
            self.n.epoch!=str(self.epoch) or self.m.sample_count!=self.n.samples or
            self.m.completed!=self.n.retired or self.m.post_mask_delay!=self.n.delay or
            self._ip()!=self.n.ip):
            self._seal('fault');raise AdmissionError('pending clock coherence')
        b=self.bank;before=self.owner.offer();tx=self.tx
        try:
            now=b.tick_count+1
            expired=tuple(now%s.period==0 for s in b.specs)
            b.flags|=sum(1<<i for i,v in enumerate(expired) if v)
            b.expirations=tuple(n+int(v) for n,v in zip(b.expirations,expired))
            b.tick_count=now
            modules=b.modules()
            if self.modules!=modules:
                if phase=='await_iack':
                    # Canonical refresh uses the existing accepted level only.
                    super()._configure(modules)
                else:
                    # No further arbitration of a completed ACK.
                    self.modules=modules
                    self.revision+=1
            bits,seven=b.lines()
            # Explicit normalized sample, never an instruction retirement.
            m=mask.sample(self.m,epoch=str(self.epoch),index=self.m.sample_count,asserted=bits)
            n=nmi.sample(self.n,epoch=str(self.epoch),index=self.n.samples,asserted=seven)
            self.m,self.n=m,n
            self.revision+=1
            after=self.owner.offer()
            if self.ticket is not t or self.tx!=tx or self.owner._state!=tx or self.state!=phase:
                raise AdmissionError('pending transaction mutated')
            self.pending_ticks+=(PendingTick(t.epoch,t.revision,t.level,phase,now,b.flags,b.enabled,
                 bits,seven,before.revision,after.revision,before.decision.owner,after.decision.owner,tx.vector),)
        except Exception:
            self._seal('fault');raise
        return now
