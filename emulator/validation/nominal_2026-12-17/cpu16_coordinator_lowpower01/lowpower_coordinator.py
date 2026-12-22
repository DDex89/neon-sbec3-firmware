"""Scoped LPSTOP/BGND composition; no physical stop-clock or debug wake model."""
from wai_coordinator import WaiCoordinator
from coordinator import AdmissionError, Offer
from run_mmio_clock_binding import Ledger

class LowLedger(Ledger):
    def dispatch(self,admitted):
        c=self.cpu;s=self.session;before=s.boundary();start=len(c.data_bus.trace)
        ins=self.decode(c.mem,before[0]) if admitted and not s.latched and before==s.expected else None
        if ins is None or ins.key not in ('27F1','37A6'):
            return super().dispatch(admitted)
        key=ins.key;inhibited=bool(c.ccr()&0x8000)
        try:r=s.step(admitted=admitted)
        except RuntimeError:r=s.records[-1]
        entry=None
        if r.outcome=='completed':
            self.completed+=1
            if key=='27F1':
                entry=4 if inhibited else 20
                if inhibited:
                    old=self.known;self.known+=entry;self.coordinate=self.known
                    for t in range(old+1,self.known+1):
                        if t%self.period==0:
                            self.counter.data[0]=(self.counter.data[0]+1)&255;self.events.append(t)
                else:self.coordinate=None
            else:self.coordinate=None
        else:self.coordinate=None
        row=dict(outcome=r.outcome,code=r.code,knownSubtotal=self.known,coordinate=self.coordinate,
                 completed=self.completed,entryReferenceClt=entry,timingClass='entry_only' if key=='27F1' else 'not_applicable',
                 accesses=[dict(x,nominalAccessClt=None,observedAccessClt=None) for x in c.data_bus.trace[start:]],observedClt=None,physicalClt=None)
        self.rows.append(row);return row

class LowPower(WaiCoordinator):
    def _summary(self):return dict(super()._summary(),savedIp=self.cpu._lpstop_ip)
    def _guard(self):
        if self.cpu.suspended not in ('LPSTOP','BGND'):return super()._guard()
        if self.state!='running' or self.active is None:raise AdmissionError('closed')
        if self.known!=0xffff:raise AdmissionError('unknown_ccr')
        s=self.active.session
        if s.latched or s.boundary()!=s.expected or self._ip()!=self.n.ip:
            self._seal('fault');raise AdmissionError('boundary')
    def _offer(self):
        c=self.cpu
        if self.state!='running' or c.suspended not in ('LPSTOP','BGND'):return super()._offer()
        level=None
        # Prior LPSTOP admission policy: qualified IRQ7 defers the entire wake decision.
        if c.suspended=='LPSTOP' and not self.n.qualified and self.window=='boundary' and not self.m.post_mask_delay:
            if c._lpstop_ip!=self._ip():raise AdmissionError('saved IP mismatch')
            level=max((l for l in range(1,7) if self.m.qualified&(1<<l) and l>c._lpstop_ip),default=None)
        return Offer(self.identity,self.epoch,self.revision,level)
    def _start(self,o):
        mode=self.cpu.suspended
        if mode not in ('LPSTOP','BGND'):return super()._start(o)
        self._guard()
        if o!=self._offer() or o.level is None:raise AdmissionError('stop wake not admitted')
        try:return super()._start(o)
        finally:
            if self.state!='running':self.cpu.suspended=None;self.cpu._lpstop_ip=None
    def _cycle_vector(self,admitted):
        mode=self.cpu.suspended
        if mode in ('LPSTOP','BGND'):
            self._guard()
            if type(admitted) is not bool:raise TypeError('admitted')
            o=self._offer()
            if admitted and o.level is not None:return ('irq',self._start(o))
            return ('wait',mode)
        out=super()._cycle_vector(admitted)
        # BGND without BDM enters a synchronous exception. No qualified scalar
        # duration or debug exception continuation: retain effects and seal.
        if out==('step','completed') and self.cpu.ins.mn=='BGND' and self.cpu.suspended is None:
            self._seal('bgnd_boundary')
        return out
