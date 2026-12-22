"""Serialized owner guard around the G05 coordinator; not a thread-safe scheduler."""
import hashlib
import json
from dataclasses import replace
from coordinator import Coordinator, AdmissionError, Offer, mask, nmi, FaultSession

class ReentryError(RuntimeError):
    pass

class Hardened(Coordinator):
    REG = ('a','b','e','am','hr','ir','xmsk','ymsk','sl','ix','iy','iz',
           'xk','yk','zk','ek','sk','sp','pk','pc','n','z','v','c','h','_ccr_aux',
           'suspended','_lpstop_ip','steps','bdm_enabled','rom_size','ram_size')
    def __init__(self,cpu,make_ledger,known=0xffff):
        self._busy=False
        super().__init__(cpu,make_ledger,known)
        self._expected=self._fingerprint()

    @staticmethod
    def _ledger(l):
        s=l.session
        return (id(l),id(s),s.expected,s.latched,tuple(s.records),tuple(sorted(s.totals.items())),
                l.known,l.coordinate,l.completed,tuple(l.events),json.dumps(l.rows,sort_keys=True))

    def _fingerprint(self):
        c=self.cpu;b=c.data_bus
        return (tuple(getattr(c,k) for k in self.REG),hashlib.sha256(c.mem).digest(),
                frozenset(c.reads),frozenset(c.writes),id(b),id(b.memory),b.address_map,
                tuple(sorted((k,id(v)) for k,v in b.devices.items())),json.dumps(b.trace,sort_keys=True),
                self.epoch,self.revision,self.state,self.known,self.total,self.absolute,self.window,
                self.m,self.n,tuple(self._ledger(l) for l in self.history),
                None if self.active is None else self._ledger(self.active))

    def _verify(self):
        if self.state=='running':
            try:
                valid=self._fingerprint()==self._expected
                aligned=not (self.cpu.pc&1 or self.cpu.sp&1)
                coherent=(self.m.epoch==self.n.epoch==str(self.epoch) and
                          self.m.completed==self.n.retired and self.m.sample_count==self.n.samples and
                          self.m.post_mask_delay==self.n.delay)
            except Exception:
                self._seal('fault');raise
            if not (valid and aligned and coherent):
                self._seal('fault');raise AdmissionError('integrity')

    def _op(self,fn,*args,verify=True):
        if self._busy:raise ReentryError('reentrant coordinator call')
        self._busy=True
        try:
            if verify:self._verify()
            return fn(*args)
        finally:
            try:self._expected=self._fingerprint()
            finally:self._busy=False

    def sample(self,bits,seven):return self._op(super().sample,bits,seven)
    def offer(self):return self._op(self._offer)
    def accept(self,o,handler):return self._op(self._accept,o,handler)
    def cycle(self,handler,admitted=True):return self._op(self._cycle,handler,admitted)
    def reset(self,kind):
        # RESET is an explicit recovery operation, including after out-of-band repair.
        return self._op(super().reset,kind,verify=False)

    def _offer(self):
        try:return super().offer()
        except Exception:
            self._seal('fault');raise

    def _accept(self,o,handler):
        self._guard()
        if type(o) is not Offer or o.owner is not self.identity:raise AdmissionError('foreign')
        if o.epoch!=self.epoch:raise AdmissionError('epoch')
        if o!=self._offer():raise AdmissionError('stale')
        if o.level is None:raise AdmissionError('empty')
        if type(handler) is not int or not 0<=handler<=0xfffe or handler&1:raise AdmissionError('handler')
        c=self.cpu;level=o.level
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

    def _cycle(self,handler,admitted=True):
        self._guard()
        if type(admitted) is not bool:raise TypeError('admitted')
        try:
            o=self._offer()
            if admitted and o.level is not None:return ('irq',self._accept(o,handler))
            r=self.active.dispatch(admitted)
            if r['outcome']=='completed':
                mn=self.cpu.ins.mn;self.m=mask.retire(self.m,epoch=str(self.epoch),ordinal=self.m.completed+1,mnemonic=mn)
                self.n=nmi.retire(self.n,epoch=str(self.epoch),ordinal=self.n.retired+1,mnemonic=mn,ip_after=self._ip())
                self.total+=1;self.window='boundary';self.revision+=1
            elif r['outcome']!='denied':self._seal('fault')
            return ('step',r['outcome'])
        except AdmissionError:raise
        except Exception:
            self._seal('fault');raise
