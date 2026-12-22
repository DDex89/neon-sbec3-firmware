"""Opt-in synthetic delayed IACK and inclusive transaction deadline.

Explicit timer ticks only. Timeout seals the host transaction without inventing
BERR, a vector, or hardware CLT.
"""
from dataclasses import dataclass, asdict, replace
from auto_iack import Attempt
from pending_clock import PendingClock
from iarb_coordinator import IarbCoordinator
from iarb_contract_excerpt import select
from coordinator import AdmissionError

@dataclass(frozen=True)
class Delay:
    module: str
    ticks: int

@dataclass(frozen=True)
class Window:
    epoch: int
    ticket_revision: int
    entered: int
    deadline: int
    owner_revision: int
    selected: str | None
    selected_at: int

@dataclass(frozen=True)
class TimingEvent:
    kind: str
    tick: int
    window: Window

class DelayedIACK(PendingClock):
    def __init__(self,cpu,make_ledger,bank,responses,delays,timeout_ticks,reset_registers='clear'):
        names={s.name for s in bank.specs}
        if (type(delays) is not tuple or len(delays)!=len(names) or
            any(type(d) is not Delay or type(d.module) is not str or
                type(d.ticks) is not int or d.ticks<0 for d in delays) or
            {d.module for d in delays}!=names):
            raise ValueError('exact delay configuration')
        if type(timeout_ticks) is not int or timeout_ticks<0:raise ValueError('timeout ticks')
        self.delays=delays;self.timeout_ticks=timeout_ticks
        self.ack_window=None;self.timing_events=()
        super().__init__(cpu,make_ledger,bank,responses,reset_registers)
    def _fingerprint(self):
        return super()._fingerprint()+(self.delays,self.timeout_ticks,self.ack_window,self.timing_events)
    def _summary(self):
        return dict(super()._summary(),delays=[asdict(d) for d in self.delays],
                    timeoutTicks=self.timeout_ticks,
                    ackWindow=None if self.ack_window is None else asdict(self.ack_window),
                    timingEvents=len(self.timing_events),
                    lastTimingEvent=None if not self.timing_events else asdict(self.timing_events[-1]))
    def _event(self,kind):
        self.timing_events+=(TimingEvent(kind,self.bank.tick_count,self.ack_window),)
    def _start(self,o):
        prior=self.ticket
        try:return super()._start(o)
        finally:
            if self.ticket is not prior:
                self.ack_window=None
                if self.state=='await_iack':
                    t=self.ticket;offer=self.owner.offer();now=self.bank.tick_count
                    self.ack_window=Window(t.epoch,t.revision,now,now+self.timeout_ticks,
                                           offer.revision,offer.decision.owner,now)
                    self._event('entry')
    def _window(self,t):
        self._require(t,'await_iack')
        w=self.ack_window;offer=self.owner.offer()
        if (w is None or (w.epoch,w.ticket_revision)!=(t.epoch,t.revision) or
            (w.owner_revision,w.selected)!=(offer.revision,offer.decision.owner) or
            not w.entered<=w.selected_at<=self.bank.tick_count<=w.deadline or
            w.deadline!=w.entered+self.timeout_ticks or
            self.modules!=self.bank.modules() or
            offer.decision!=select(t.level,self.modules) or self.owner._state!=self.tx):
            self._seal('fault');raise AdmissionError('IACK timing window coherence')
        return w,offer
    def _tick(self):
        if self.state!='await_iack':return super()._tick()
        t=self.ticket;w,_=self._window(t)
        now=super()._tick()
        try:
            offer=self.owner.offer()
            if offer.revision!=w.owner_revision:
                self.ack_window=replace(w,owner_revision=offer.revision,
                     selected=offer.decision.owner,selected_at=now)
                self._event('refresh')
            # Deadline is inclusive: at exactly deadline an explicit ACK can
            # still complete; the following explicit tick seals any unresolved
            # transaction, including a configured permanent pending response.
            if now>w.deadline:
                self._event('timeout')
                self._seal('fault')
        except Exception:
            self._seal('fault');raise
        return now
    def _checked_auto_respond(self,t,observed_offer):
        # Parent implementation calls its own super and would bypass this
        # stage's delay. Both public response paths must use the same gate.
        self._require(t,'await_iack')
        current=self.owner.offer()
        if type(observed_offer) is not type(current) or observed_offer!=current:
            raise AdmissionError('stale/foreign ownership offer')
        return self._auto_respond(t)
    def _auto_respond(self,t):
        w,offer=self._window(t);d=offer.decision
        if d.outcome=='owner':
            response=next(r for r in self.responses if r.module==d.owner)
            delay=next(dly.ticks for dly in self.delays if dly.module==d.owner)
            if response.kind!='pending' and self.bank.tick_count-w.selected_at<delay:
                tx=IarbCoordinator._respond(self,t,offer,None,'pending',None)
                self.attempts+=(Attempt(t.epoch,t.revision,t.level,offer.revision,d.outcome,
                    d.owner,None,'pending',None,tx.phase,tx.logical_iack),)
                return tx
        tx=super()._auto_respond(t)
        if tx.phase!='await_iack':self._event('ack')
        return tx
    def _reset_vector(self,kind):
        before=self.epoch
        try:return super()._reset_vector(kind)
        finally:
            if self.epoch!=before and self.ack_window is not None:
                self._event('reset');self.ack_window=None
