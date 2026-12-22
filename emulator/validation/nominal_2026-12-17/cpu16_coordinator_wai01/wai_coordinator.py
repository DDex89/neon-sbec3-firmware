"""Serialized WAI wake atop unified audit; IRQ7 at IP7 deferred by policy."""
from unified_audit import UnifiedAudit
from coordinator import AdmissionError, Offer, mask, nmi

class WaiCoordinator(UnifiedAudit):
    def _summary(self):
        return dict(super()._summary(), suspended=self.cpu.suspended)

    def _guard(self):
        if self.cpu.suspended!='WAI':return super()._guard()
        if self.state!='running' or self.active is None:raise AdmissionError('closed')
        if self.known!=0xffff:raise AdmissionError('unknown_ccr')
        s=self.active.session
        if s.latched or self.active.coordinate is None or s.boundary()!=s.expected or self._ip()!=self.n.ip:
            self._seal('fault');raise AdmissionError('boundary')

    def _offer(self):
        if self.cpu.suspended!='WAI' or self.state!='running':return super()._offer()
        d=mask.recognize(self.m,epoch=str(self.epoch),ccr=self.cpu.ccr(),ccr_known=self.known,mode='WAI',window=self.window,fault_latched=False)
        e=nmi.decide(self.n,epoch=str(self.epoch),mode='WAI',window=self.window)
        if d.effective_ip!=self.n.ip or tuple(b for b in d.blockers if b!='unknown_ip')!=tuple(e['blockers']):
            self._seal('fault');raise AdmissionError('history')
        levels=d.eligible+((7,) if e['eligible'] else ())
        return Offer(self.identity,self.epoch,self.revision,max(levels,default=None))

    def _start(self,o):
        if self.cpu.suspended!='WAI':return super()._start(o)
        self._guard()
        if type(o) is not Offer or o.owner is not self.identity:raise AdmissionError('foreign')
        if o.epoch!=self.epoch:raise AdmissionError('epoch')
        if o!=self._offer():raise AdmissionError('stale')
        if o.level is None or o.level<=self._ip():raise AdmissionError('wake priority')
        # Parent constructs the frame from the already retired WAI next PC.
        # No instruction dispatch while suspended; clear only on actual entry.
        try:return super()._start(o)
        finally:
            if self.state!='running':self.cpu.suspended=None

    def _cycle_vector(self,admitted):
        if self.cpu.suspended!='WAI':return super()._cycle_vector(admitted)
        self._guard()
        if type(admitted) is not bool:raise TypeError('admitted')
        o=self._offer()
        if admitted and o.level is not None and o.level>self._ip():return ('irq',self._start(o))
        return ('wait','WAI')
