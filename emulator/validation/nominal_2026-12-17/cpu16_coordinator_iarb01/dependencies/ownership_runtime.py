from dataclasses import dataclass, asdict
import iarb_contract_excerpt as iarb
import iack_contract_excerpt as iack

@dataclass(frozen=True)
class Offer:
    session: object
    revision: int
    decision: iarb.Decision

class Ownership:
    def __init__(self, level, modules):
        self._session = object()
        self._revision = 0
        self._decision = iarb.select(level, modules)
        self._modules = modules
        self._state = iack.begin(level)
        self._origin = None
    def offer(self):
        return Offer(self._session, self._revision, self._decision)
    def snapshot(self):
        return dict(revision=self._revision, modules=[asdict(m) for m in self._modules],
                    decision=asdict(self._decision), state=asdict(self._state), origin=self._origin)
    def refresh(self, modules):
        if self._state.phase!='await_iack': raise ValueError('terminal acknowledge')
        decision=iarb.select(self._state.level,modules)
        self._modules=modules;self._decision=decision;self._revision+=1
    def respond(self, offer, origin, kind, number=None):
        if self._state.phase!='await_iack' or type(offer) is not Offer or offer!=self.offer():
            raise ValueError('stale, foreign or terminal offer')
        d=self._decision
        if kind=='pending':
            if origin is not None:raise ValueError('pending origin')
            next_state=iack.acknowledge(self._state,kind,number)
            if next_state is not self._state:raise AssertionError('pending mutation')
            return
        if d.outcome=='owner':
            if kind in ('device','avec'):
                if type(origin) is not str or origin!=d.owner:raise ValueError('wrong module')
            elif kind=='berr':
                if origin is not None:raise ValueError('BERR is a normalized bus outcome')
            else:raise ValueError('response kind')
        elif d.outcome=='zero_no_contention':
            if kind!='berr' or origin is not None:raise ValueError('zero contention: spurious only')
        else:raise ValueError('unqualified contention')
        next_state=iack.acknowledge(self._state,kind,number)
        self._state=next_state;self._origin=origin
    def fetch(self, **kw):
        self._state=iack.fetch(self._state,**kw)


