"""Bind canonical IARB ownership to routed logical IACK; serialized host only."""
import json
from iack_coordinator import VectorCoordinator, AdmissionError, FaultSession, RouteError
from ownership_runtime import Ownership
from iarb_contract_excerpt import select

class IarbCoordinator(VectorCoordinator):
    def __init__(self,cpu,make_ledger,modules):
        select(1,modules)
        self.modules=modules;self.owner=None;self.ownership_history=()
        # Ticket origin is a channel label, never the selected module identity.
        super().__init__(cpu,make_ledger,{i:'iarb:'+str(i) for i in range(1,8)})
    def _fingerprint(self):
        o=self.owner
        return super()._fingerprint()+(self.modules,self.ownership_history,None if o is None else (o.offer(),json.dumps(o.snapshot(),sort_keys=True)))
    def configure(self,modules):return self._op(self._configure,modules)
    def _configure(self,modules):
        if self.state not in ('running','await_iack'):raise AdmissionError('phase')
        select(1,modules)
        if self.state=='await_iack':self.owner.refresh(modules)
        self.modules=modules
        # Invalidate previously selected CPU offers as well as ownership offers.
        self.revision+=1
    def owner_offer(self,t):return self._op(self._owner_offer,t)
    def _owner_offer(self,t):
        self._require(t,'await_iack');return self.owner.offer()
    def acknowledge(self,t,offer,origin,kind,number=None):
        return self._op(self._respond,t,offer,origin,kind,number)
    def _respond(self,t,offer,origin,kind,number):
        self._require(t,'await_iack')
        self.owner.respond(offer,origin,kind,number)
        self.tx=self.owner._state
        if self.tx.phase=='blocked':self._seal('fault')
        else:self.state=self.tx.phase
        return self.tx
    def _archive(self,t,o,state,reason):
        if t is not None:
            snapshot=None if o is None else json.dumps(o.snapshot(),sort_keys=True)
            self.ownership_history+=((t,snapshot,state,reason),)
    def _start(self,o):
        prior,owner,state=self.ticket,self.owner,self.state
        try:return super()._start(o)
        finally:
            if self.ticket is not prior:
                self._archive(prior,owner,state,'superseded')
                self.owner=Ownership(self.ticket.level,self.modules) if self.state=='await_iack' else None
    def _fetch(self,t):
        self._require(t,'await_fetch');c=self.cpu;a=self.tx.address
        try:
            try:w=c.rw(a)
            except RouteError:self.owner.fetch(space='data',address=a,width=2,outcome='fault')
            else:self.owner.fetch(space='data',address=a,width=2,outcome='word',word=w)
            self.tx=self.owner._state
            if self.tx.phase=='blocked':self._seal('fault')
            else:
                c.jump(self.tx.handler);self.window='first_handler_instruction'
                self.active=self.make_ledger(FaultSession(c));self.state='running'
        except Exception:
            self._seal('fault');raise
        return self.tx
    def _reset_vector(self,kind):
        if kind not in ('warm','por'):raise ValueError('reset kind')
        self._archive(self.ticket,self.owner,self.state,'reset');self.owner=None
        return super()._reset_vector(kind)
