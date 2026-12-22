"""G05 serialized running-boundary host prototype; no IACK or measured timing."""
from dataclasses import dataclass, replace
import irq_recognition as mask
import irq7_contract_excerpt as nmi
import run_reset as reset
from mmio_fault import FaultSession
from mmio_routing import RouteError

class AdmissionError(ValueError):
    pass

@dataclass(frozen=True)
class Offer:
    owner: object
    epoch: int
    revision: int
    level: int | None

class Coordinator:
    def __init__(self,cpu,make_ledger,known=0xffff):
        self.cpu=cpu; self.make_ledger=make_ledger; self.identity=object()
        self.epoch=0; self.revision=0; self.history=[]; self.total=0
        self.absolute=None; self.active=None; self.known=known; self.state='new'
        self._open()
    def _ip(self):
        return (self.cpu.ccr()>>5)&7 if self.known&0xe0==0xe0 else None
    def _open(self):
        self.m=mask.begin_epoch(str(self.epoch)); self.n=nmi.begin(str(self.epoch),self._ip())
        self.window='boundary'; self.state='running'; self.active=self.make_ledger(FaultSession(self.cpu))
    def _seal(self,state):
        if self.active is not None:self.history.append(self.active)
        self.active=None; self.state=state; self.absolute=None; self.revision+=1
    def _guard(self):
        if self.state!='running' or self.active is None:raise AdmissionError('closed')
        if self.known!=0xffff:raise AdmissionError('unknown_ccr')
        if self.cpu.suspended is not None:raise AdmissionError('suspended')
        s=self.active.session
        if s.latched or self.active.coordinate is None or s.boundary()!=s.expected or self._ip()!=self.n.ip:
            self._seal('fault');raise AdmissionError('boundary')
    def sample(self,bits,seven):
        if self.state!='running':raise AdmissionError('closed')
        m=mask.sample(self.m,epoch=str(self.epoch),index=self.m.sample_count,asserted=bits)
        n=nmi.sample(self.n,epoch=str(self.epoch),index=self.n.samples,asserted=seven)
        self.m,self.n=m,n;self.revision+=1
    def offer(self):
        if self.state!='running':return Offer(self.identity,self.epoch,self.revision,None)
        if self.m.completed!=self.n.retired or self.m.sample_count!=self.n.samples or self.m.post_mask_delay!=self.n.delay:raise AdmissionError('history')
        d=mask.recognize(self.m,epoch=str(self.epoch),ccr=self.cpu.ccr(),ccr_known=self.known,mode='running',window=self.window,fault_latched=False)
        e=nmi.decide(self.n,epoch=str(self.epoch),window=self.window)
        if d.effective_ip!=self.n.ip or tuple(b for b in d.blockers if b!='unknown_ip')!=tuple(e['blockers']):raise AdmissionError('history')
        levels=d.eligible+((7,) if e['eligible'] else ())
        return Offer(self.identity,self.epoch,self.revision,max(levels,default=None))
    def accept(self,o,handler):
        self._guard()
        if type(o) is not Offer or o.owner is not self.identity:raise AdmissionError('foreign')
        if o.epoch!=self.epoch:raise AdmissionError('epoch')
        if o!=self.offer():raise AdmissionError('stale')
        if o.level is None:raise AdmissionError('empty')
        if type(handler) is not int or not 0<=handler<=0xfffe or handler&1:raise AdmissionError('handler')
        c=self.cpu; level=o.level
        if level==7:self.n=nmi.accept_mock(self.n,epoch=str(self.epoch),window=self.window)
        self._seal('entry')
        try:
            if level==7:
                c._push_return(((c.pk<<16)|c.pc)+6);c.set_ccr((c.ccr()&0xff1f)|0xe0,pk=False);c.jump(handler)
            else:c.enter_accepted_irq(handler,level)
            self.n=replace(self.n,ip=level);self.window='first_handler_instruction'
            self.active=self.make_ledger(FaultSession(c));self.state='running'
        except Exception:
            self._seal('fault');raise
        return level
    def cycle(self,handler,admitted=True):
        self._guard()
        if type(admitted) is not bool:raise TypeError('admitted')
        try:
            o=self.offer()
            if admitted and o.level is not None:return ('irq',self.accept(o,handler))
            r=self.active.dispatch(admitted)
            if r['outcome']=='completed':
                mn=self.cpu.ins.mn;self.m=mask.retire(self.m,epoch=str(self.epoch),ordinal=self.m.completed+1,mnemonic=mn)
                self.n=nmi.retire(self.n,epoch=str(self.epoch),ordinal=self.n.retired+1,mnemonic=mn,ip_after=self._ip())
                self.total+=1;self.window='boundary';self.revision+=1
            elif r['outcome'] not in ('denied',):self._seal('fault')
            return ('step',r['outcome'])
        except AdmissionError:raise
        except Exception:
            self._seal('fault');raise
    def reset(self,kind):
        c=self.cpu;s=reset.assertion(self.epoch+1,kind,c.ccr(),self.known)
        self._seal('reset');self.epoch+=1;self.known=s.known
        try:
            c.set_ccr(s.ccr);c.set_k(0);c.sk=0;c.steps=0;c.suspended=None;c._lpstop_ip=None
            s=reset.release(s)
            for a in reset.ADDR:
                try:w=c.rw(a)
                except RouteError:s=reset.read(s,a,fault=True);break
                s=reset.read(s,a,w)
            if s.phase!='ready':self.state='blocked';return s
            p=reset.projection(s);c.set_k(p['k']);c.set20('S',p['sp']);c.iz=p['iz'];c.set_ccr(p['ccr']);c.jump(p['pc']);self.known=p['known'];self._open();return s
        except Exception:
            self._seal('fault');raise
