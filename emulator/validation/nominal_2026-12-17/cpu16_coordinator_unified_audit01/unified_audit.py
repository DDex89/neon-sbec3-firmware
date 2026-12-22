"""Detached diagnostic receipts for the serialized IARB/IACK coordinator."""
from dataclasses import asdict
from audit import Receipt, ZERO, encode, digest
from iarb_coordinator import IarbCoordinator
from hardened import ReentryError, AdmissionError

class AuditFailure(RuntimeError):
    pass

class UnifiedAudit(IarbCoordinator):
    def __init__(self,*args,**kw):
        self._receipts=();self.audit_failed=False
        super().__init__(*args,**kw)
    @property
    def receipts(self):return self._receipts
    def _summary(self):
        c=self.cpu;l=self.active
        return dict(epoch=self.epoch,revision=self.revision,state=self.state,
                    total=self.total,known=self.known,pc=c.pk<<16|c.pc,sp=c.sk<<16|c.sp,
                    ccr=c.ccr(),steps=c.steps,window=self.window,absoluteClt=self.absolute,
                    ticket=None if self.ticket is None else asdict(self.ticket),
                    transaction=None if self.tx is None else asdict(self.tx),
                    ownership=None if self.owner is None else self.owner.snapshot(),
                    modules=[asdict(m) for m in self.modules],archives=len(self.ownership_history),
                    trace=len(c.data_bus.trace),ledger=None if l is None else
                    dict(completed=l.completed,subtotal=l.known,coordinate=l.coordinate))
    def _append(self,value):
        payload=encode(value);prev=self._receipts[-1].sha256 if self._receipts else ZERO
        self._receipts+=(Receipt(payload,prev,digest(prev,payload)),)
    def _fail_audit(self):
        self.audit_failed=True;self._seal('audit_fault');self._busy=False
    def _op(self,fn,*args,verify=True):
        if self._busy:raise ReentryError('reentrant coordinator call')
        if self.audit_failed:raise AuditFailure('audit closed; new coordinator required')
        op=fn.__name__.lstrip('_');l=self.active;start=0 if l is None else len(l.rows)
        try:
            before=self._summary();changed=self._fingerprint()!=self._expected
        except Exception as exc:
            self._fail_audit();raise AuditFailure('audit preflight') from exc
        result=None;error=None;original=None
        try:
            result=super()._op(fn,*args,verify=verify)
        except Exception as exc:
            original=exc;error=dict(type=type(exc).__name__,message=str(exc))
        try:
            after=self._summary();response=None
            if op=='respond':
                response=dict(origin=args[2] if type(args[2]) is str else None,
                              kind=args[3] if type(args[3]) is str else None,
                              number=args[4] if type(args[4]) is int else None,
                              ticketCurrent=args[0] is self.ticket)
            self._append(dict(sequence=len(self._receipts),operation=op,before=before,after=after,
                         inputChanged=changed,error=error,response=response,
                         resetKind=args[0] if op=='reset_vector' and type(args[0]) is str else None,
                         resetPhase=result.phase if op=='reset_vector' and result is not None else None,
                         retired=after['total']-before['total'],
                         dispatchRows=[] if l is None else l.rows[start:],
                         trace=self.cpu.data_bus.trace[before['trace']:]))
        except Exception as exc:
            self._fail_audit()
            if original is not None:
                original.add_note('audit append failed; coordinator closed')
                raise original from exc
            raise AuditFailure('audit append failed; coordinator closed') from exc
        if original is not None:raise original
        return result
