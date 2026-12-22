"""New replacement host policy; not the missing historical implementation."""
from dataclasses import dataclass
from mmio_routing import RouteError

@dataclass(frozen=True)
class Decision:
    outcome: str
    code: str | None
    effects: str
    before: tuple
    after: tuple

class FaultSession:
    def __init__(self,cpu):
        self.cpu=cpu
        self.latched=False
        self.records=[]
        self.expected=self.boundary()
        self.totals={k:0 for k in ('decisions','attempts','completed','access_fault','internal_fault','denied','latched_denial','boundary_fault')}
    def boundary(self):
        c=self.cpu
        return ((c.pk<<16)|c.pc,c.steps,len(c.data_bus.trace))
    def finish(self,outcome,code,effects,before):
        r=Decision(outcome,code,effects,before,self.boundary())
        self.records.append(r)
        self.totals['decisions']+=1
        self.totals[outcome]+=1
        self.expected=r.after
        return r
    def step(self,*,admitted):
        if type(admitted) is not bool: raise TypeError('admitted must be bool')
        before=self.boundary()
        if self.latched:
            return self.finish('latched_denial','session_faulted','no_dispatch',before)
        if before!=self.expected:
            self.latched=True
            return self.finish('boundary_fault','external_boundary_change','no_dispatch',before)
        if not admitted:
            return self.finish('denied','admission_denied','no_dispatch',before)
        self.totals['attempts']+=1
        try:
            self.cpu.step(before[0])
        except RouteError as exc:
            self.latched=True
            return self.finish('access_fault',exc.code,'unknown_or_partial',before)
        except Exception as exc:
            self.latched=True
            self.finish('internal_fault',type(exc).__name__,'unknown_or_partial',before)
            raise
        return self.finish('completed',None,'completed',before)
