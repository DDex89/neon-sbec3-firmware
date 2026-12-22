"""Synthetic byte timer register bank, independent of CPU reference CLT."""
from dataclasses import asdict, dataclass
from lowpower_coordinator import LowPower
from coordinator import Coordinator, AdmissionError
from iarb_contract_excerpt import Module, select
from mmio_routing import Kind, RouteError

STATUS, ENABLE, CLEAR = range(3)

@dataclass(frozen=True)
class TimerSpec:
    name: str
    level: int
    iarb: int
    period: int

class TimerBank:
    """STATUS=RO sticky flags, ENABLE=RW mask, CLEAR=WO W1C; bits by spec order."""
    def __init__(self, specs):
        if type(specs) is not tuple or not 1 <= len(specs) <= 8 or any(
            type(s) is not TimerSpec or type(s.period) is not int or s.period < 1
            for s in specs):
            raise ValueError('specs')
        select(1, tuple(Module(s.name,s.level,s.iarb,False) for s in specs))
        self.specs=specs
        self.mask=(1<<len(specs))-1
        self.tick_count=0
        self.flags=self.enabled=0
        self.expirations=(0,)*len(specs)
        self.owner=None
    def snapshot(self):
        return (self.specs,self.mask,self.tick_count,self.flags,self.enabled,self.expirations,id(self.owner))
    def modules(self):
        return tuple(Module(s.name,s.level,s.iarb,bool(self.flags & self.enabled & (1<<i)))
                     for i,s in enumerate(self.specs))
    def lines(self):
        levels={m.level for m in self.modules() if m.asserted}
        return (sum(1<<l for l in levels if l<7),7 in levels)
    def _access(self,width):
        if self.owner is None or not self.owner._dispatching:
            raise RouteError('timer_outside_dispatch')
        if width!=1:raise RouteError('timer_width')
    def read(self,offset,width):
        self._access(width)
        if offset==STATUS:return self.flags
        if offset==ENABLE:return self.enabled
        raise RouteError('timer_read_permission')
    def write(self,offset,width,value):
        self._access(width)
        if offset not in (ENABLE,CLEAR):raise RouteError('timer_write_permission')
        if type(value) is not int or value<0 or value&~self.mask:
            raise RouteError('timer_reserved_bits')
        if offset==ENABLE:self.enabled=value
        else:self.flags&=~value

class TimerMMIO(LowPower):
    def __init__(self,cpu,make_ledger,bank,reset_registers='clear'):
        if type(bank) is not TimerBank or bank.owner is not None or bank.tick_count or bank.flags or bank.enabled:
            raise ValueError('fresh bank required')
        if reset_registers not in ('clear','retain'):raise ValueError('reset register policy')
        regions=[r for r in cpu.data_bus.address_map.regions if cpu.data_bus.devices.get(r.name) is bank]
        if len(regions)!=1 or regions[0].kind is not Kind.MMIO or regions[0].stop-regions[0].start!=3 or regions[0].read_widths!=frozenset({1}) or regions[0].write_widths!=frozenset({1}):
            raise ValueError('timer mapping')
        self.bank=bank
        self.reset_registers=reset_registers
        self._dispatching=False
        self.write_samples=0
        bank.owner=self
        super().__init__(cpu,make_ledger,bank.modules())
    def _fingerprint(self):
        return super()._fingerprint()+(id(self.bank),self.bank.snapshot(),self.reset_registers,self.write_samples,self._dispatching)
    def _summary(self):
        b=self.bank
        return dict(super()._summary(),timerTick=b.tick_count,timerStatus=b.flags,
                    timerEnable=b.enabled,timerExpirations=list(b.expirations),
                    timerSpecs=[asdict(s) for s in b.specs],writeSamples=self.write_samples,
                    resetRegisters=self.reset_registers)
    def sample(self,bits,seven):return self._op(self._external)
    def configure(self,modules):return self._op(self._external)
    def _external(self):raise AdmissionError('timer bank owns requests')
    def _publish(self,sample):
        modules=self.bank.modules()
        if self.modules!=modules:super()._configure(modules)
        if sample:Coordinator.sample(self,*self.bank.lines())
    def tick(self):return self._op(self._tick)
    def _tick(self):
        if self.state!='running':raise AdmissionError('timer phase')
        b=self.bank
        now=b.tick_count+1
        expired=tuple(now%s.period==0 for s in b.specs)
        b.flags|=sum(1<<i for i,v in enumerate(expired) if v)
        b.expirations=tuple(n+int(v) for n,v in zip(b.expirations,expired))
        b.tick_count=now
        try:self._publish(True)
        except Exception:
            self._seal('fault');raise
        return now
    def _cycle_vector(self,admitted):
        before=self.bank.lines()
        self._dispatching=True
        try:
            out=super()._cycle_vector(admitted)
            if out==('step','completed') and self.state=='running':
                changed=before!=self.bank.lines()
                try:self._publish(changed)
                except Exception:
                    self._seal('fault');raise
                self.write_samples+=int(changed)
            elif self.modules!=self.bank.modules():
                # A traced device effect may survive a fault; do not create a sample
                # or re-open the failed CPU boundary.
                if self.state!='running':self.modules=self.bank.modules()
                else:
                    self._seal('fault');raise AdmissionError('unretired timer change')
            return out
        except Exception:
            if self.modules!=self.bank.modules():
                self.modules=self.bank.modules()
                self._seal('fault')
            raise
        finally:self._dispatching=False
    def _reset_vector(self,kind):
        before=self.epoch
        try:return super()._reset_vector(kind)
        finally:
            if self.epoch!=before:
                if self.reset_registers=='clear':
                    self.bank.flags=self.bank.enabled=0
                self.modules=self.bank.modules()
