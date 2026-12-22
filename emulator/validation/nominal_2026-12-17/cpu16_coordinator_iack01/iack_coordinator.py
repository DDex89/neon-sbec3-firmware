"""Serialized logical IACK adapter. One configured origin per IRQ level; no IARB."""
from dataclasses import dataclass, replace
from hardened import Hardened, AdmissionError, Offer, nmi, FaultSession
from coordinator import Coordinator
from mmio_routing import RouteError
import iack_contract_excerpt as iack

@dataclass(frozen=True)
class Ticket:
    epoch: int
    revision: int
    level: int
    origin: str

class VectorCoordinator(Hardened):
    def __init__(self,cpu,make_ledger,origins):
        self.origins=tuple(sorted(origins.items()))
        if any(type(k) is not int or not 1<=k<=7 or type(v) is not str or not v for k,v in self.origins):
            raise ValueError('origin mapping')
        self.ticket=None;self.tx=None;self.transactions=()
        super().__init__(cpu,make_ledger)
    def _fingerprint(self):
        return super()._fingerprint()+(self.origins,self.ticket,self.tx,self.transactions)
    def _verify(self):
        if self.state in ('await_iack','await_fetch'):
            try:valid=self._fingerprint()==self._expected
            except Exception:
                self._seal('fault');raise
            if not valid:
                self._seal('fault');raise AdmissionError('integrity')
        else:super()._verify()
    def cycle(self,admitted=True):return self._op(self._cycle_vector,admitted)
    def accept(self,o):return self._op(self._start,o)
    def acknowledge(self,t,origin,kind,number=None):return self._op(self._ack,t,origin,kind,number)
    def fetch(self,t):return self._op(self._fetch,t)
    def reset(self,kind):return self._op(self._reset_vector,kind,verify=False)
    def _cycle_vector(self,admitted):
        self._guard()
        if type(admitted) is not bool:raise TypeError('admitted')
        o=self._offer()
        if admitted and o.level is not None:return ('irq',self._start(o))
        return super()._cycle(None,admitted)
    def _start(self,o):
        self._guard()
        if type(o) is not Offer or o.owner is not self.identity:raise AdmissionError('foreign')
        if o.epoch!=self.epoch:raise AdmissionError('epoch')
        if o!=self._offer():raise AdmissionError('stale')
        if o.level is None:raise AdmissionError('empty')
        origin=dict(self.origins).get(o.level)
        if origin is None:raise AdmissionError('unbound level')
        if self.ticket is not None:self.transactions+=((self.ticket,self.tx,self.state,'superseded'),)
        self.tx=iack.begin(o.level);c=self.cpu
        if o.level==7:self.n=nmi.accept_mock(self.n,epoch=str(self.epoch),window=self.window)
        self._seal('entry');self.ticket=Ticket(self.epoch,self.revision,o.level,origin)
        try:
            c._push_return(((c.pk<<16)|c.pc)+6)
            c.set_ccr((c.ccr()&0xff10)|(o.level<<5))
            self.n=replace(self.n,ip=o.level);self.window='higher_exception';self.state='await_iack'
        except Exception:
            self._seal('fault');raise
        return self.ticket
    def _require(self,t,phase):
        if t is not self.ticket or t is None or t.epoch!=self.epoch:raise AdmissionError('ticket')
        if self.state!=phase or self.tx.phase!=phase:raise AdmissionError('phase')
    def _ack(self,t,origin,kind,number):
        self._require(t,'await_iack')
        if type(origin) is not str or origin!=t.origin:raise AdmissionError('origin')
        self.tx=iack.acknowledge(self.tx,kind,number)
        if self.tx.phase=='blocked':self._seal('fault')
        else:self.state=self.tx.phase
        return self.tx
    def _fetch(self,t):
        self._require(t,'await_fetch');c=self.cpu;a=self.tx.address
        try:
            try:w=c.rw(a)
            except RouteError:self.tx=iack.fetch(self.tx,space='data',address=a,width=2,outcome='fault')
            else:self.tx=iack.fetch(self.tx,space='data',address=a,width=2,outcome='word',word=w)
            if self.tx.phase=='blocked':self._seal('fault')
            else:
                c.jump(self.tx.handler);self.window='first_handler_instruction'
                self.active=self.make_ledger(FaultSession(c));self.state='running'
        except Exception:
            self._seal('fault');raise
        return self.tx
    def _reset_vector(self,kind):
        if kind not in ('warm','por'):raise ValueError('reset kind')
        if self.ticket is not None:self.transactions+=((self.ticket,self.tx,self.state,'reset'),)
        self.ticket=self.tx=None
        return Coordinator.reset(self,kind)
