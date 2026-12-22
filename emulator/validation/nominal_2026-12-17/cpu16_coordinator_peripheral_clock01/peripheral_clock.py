"""Explicit synthetic peripheral ticks, separate from CPU reference CLT."""
from dataclasses import dataclass, replace, asdict
from lowpower_coordinator import LowPower
from coordinator import Coordinator, AdmissionError
from iarb_contract_excerpt import Module, select

@dataclass(frozen=True)
class Timer:
    name:str
    level:int
    iarb:int
    period:int
    asserted:bool=False
    expirations:int=0

class PeripheralClock(LowPower):
    def __init__(self,cpu,make_ledger,timers,reset_flags='clear'):
        if type(timers) is not tuple or not timers or any(type(t) is not Timer or type(t.period) is not int or t.period<1 or t.asserted is not False or type(t.expirations) is not int or t.expirations!=0 for t in timers):raise ValueError('timers')
        if reset_flags not in ('clear','retain'):raise ValueError('reset flags')
        self.timers=timers;self.tick_count=0;self.reset_flags=reset_flags
        super().__init__(cpu,make_ledger,self._modules())
    def _modules(self):return tuple(Module(t.name,t.level,t.iarb,t.asserted) for t in self.timers)
    def _fingerprint(self):return super()._fingerprint()+(self.timers,self.tick_count,self.reset_flags)
    def _summary(self):return dict(super()._summary(),peripheralTick=self.tick_count,timers=[asdict(t) for t in self.timers],resetFlags=self.reset_flags)
    def sample(self,bits,seven):return self._op(self._external)
    def configure(self,modules):return self._op(self._external)
    def _external(self):raise AdmissionError('clock owns requests')
    def tick(self,clear=()):return self._op(self._tick,clear)
    def _tick(self,clear):
        if self.state!='running':raise AdmissionError('clock phase')
        if type(clear) is not tuple or any(type(n) is not str for n in clear) or len(set(clear))!=len(clear) or not set(clear)<=set(t.name for t in self.timers):raise ValueError('clear names')
        now=self.tick_count+1
        timers=tuple(replace(t,asserted=(t.asserted and t.name not in clear) or now%t.period==0,expirations=t.expirations+int(now%t.period==0)) for t in self.timers)
        modules=tuple(Module(t.name,t.level,t.iarb,t.asserted) for t in timers);select(1,modules)
        bits=0;seven=False
        for t in timers:
            if t.asserted:
                if t.level==7:seven=True
                else:bits|=1<<t.level
        try:
            super()._configure(modules)
            Coordinator.sample(self,bits,seven)
            self.tick_count=now;self.timers=timers
        except Exception:
            self._seal('fault');raise
        return now
    def _reset_vector(self,kind):
        before=self.epoch
        try:return super()._reset_vector(kind)
        finally:
            if self.epoch!=before and self.reset_flags=='clear':
                self.timers=tuple(replace(t,asserted=False) for t in self.timers)
                self.modules=self._modules()
