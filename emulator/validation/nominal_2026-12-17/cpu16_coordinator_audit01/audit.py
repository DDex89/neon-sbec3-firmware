"""Diagnostic immutable operation receipts for the serialized G05 prototype."""
import hashlib,json
from dataclasses import dataclass
from hardened import Hardened

ZERO='0'*64

def encode(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8')

def digest(previous,payload):
    return hashlib.sha256(bytes.fromhex(previous)+payload).hexdigest()

@dataclass(frozen=True)
class Receipt:
    payload: bytes
    previous: str
    sha256: str

    def read(self):return json.loads(self.payload)

def verify(receipts,expected_head=None):
    prev=ZERO
    for i,r in enumerate(receipts):
        if type(r) is not Receipt or r.previous!=prev or digest(prev,r.payload)!=r.sha256:
            raise ValueError('receipt chain')
        if r.read()['sequence']!=i:raise ValueError('sequence')
        prev=r.sha256
    if expected_head is not None and prev!=expected_head:raise ValueError('head')
    return prev

class Audited(Hardened):
    def __init__(self,*args,**kwargs):
        self._receipts=()
        super().__init__(*args,**kwargs)
    @property
    def receipts(self):return self._receipts
    def _summary(self):
        c=self.cpu;l=self.active
        return dict(epoch=self.epoch,revision=self.revision,state=self.state,known=self.known,
                    total=self.total,pc=c.pk<<16|c.pc,sp=c.sk<<16|c.sp,steps=c.steps,ccr=c.ccr(),
                    history=len(self.history),trace=len(c.data_bus.trace),absoluteClt=self.absolute,
                    ledger=None if l is None else dict(completed=l.completed,subtotal=l.known,coordinate=l.coordinate))
    def _op(self,fn,*args,verify=True):
        # A nested public call must not acquire ownership or append an outer receipt.
        if self._busy:return super()._op(fn,*args,verify=verify)
        before=self._summary();l=self.active;start=0 if l is None else len(l.rows)
        first_trace=before['trace'];op=fn.__name__.lstrip('_')
        # RESET deliberately allows out-of-band repair; record whether the input was changed.
        try:changed=self._fingerprint()!=self._expected
        except Exception:changed=None
        result=None;error=None
        try:
            result=super()._op(fn,*args,verify=verify)
            return result
        except Exception as exc:
            error=dict(type=type(exc).__name__,message=str(exc));raise
        finally:
            after=self._summary();rows=[] if l is None else l.rows[start:]
            value=dict(sequence=len(self._receipts),operation=op,before=before,after=after,
                       inputChanged=changed,error=error,retired=after['total']-before['total'],
                       dispatchRows=rows,trace=self.cpu.data_bus.trace[first_trace:],
                       reset=None,result=None)
            if op=='reset':
                value['reset']=dict(kind=args[0],phase=None if result is None else result.phase,
                                    words=None if result is None else list(result.words),
                                    recoveryInputChanged=changed)
            elif op=='cycle' and result is not None:value['result']=list(result)
            elif op=='accept' and result is not None:value['result']=result
            elif op=='offer' and result is not None:value['result']=result.level
            payload=encode(value);prev=self._receipts[-1].sha256 if self._receipts else ZERO
            self._receipts+=(Receipt(payload,prev,digest(prev,payload)),)
