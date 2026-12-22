import itertools,json,sys
from collections import Counter
from dataclasses import replace
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path[:0]=[str(root/'core'),str(root/'dependencies')]
from cpu16 import decode
from cpu16frames import RawFrameCPU
from mmio_routing import Region,Kind,AddressMap,RouteError
from mmio_integration import RoutedDataMixin,RegisterFixture
import run_mmio_clock_binding as ledger
from audit import Audited,Receipt,verify
from hardened import AdmissionError,ReentryError
ledger.DUR={'37FE':10,'274C':2,'2777':12}
counts=Counter()
def ck(ok,msg):
    if not ok:raise AssertionError(msg)
    counts['assertions']+=1
class Routed(RoutedDataMixin,RawFrameCPU):pass
class Device(RegisterFixture):
    def write(self,o,w,v):
        super().write(o,w,v)
        if self.fail:raise RouteError('device_fault')
def make(mode,stack):
    c=Routed(b'');c.mem[0x1000:0x1008]=bytes.fromhex('37fe40004010274c');c.mem[0x3000:0x3004]=bytes.fromhex('274c2777');c.mem[0x2000:0x2002]=bytes.fromhex('274c');c.mem[0:8]=bytes.fromhex('0000200092003456');c.jump(0x1000);c.set20('S',0x9000);c.set_ccr(0)
    src=RegisterFixture([0x80]);dst=Device([0x33]);dst.fail=mode=='device';one=frozenset({1});two=frozenset({2});none=frozenset()
    c.bind_data_bus(AddressMap((Region('vectors',0,8,Kind.RAM,two,none,True),Region('src',0x4000,0x4001,Kind.MMIO,one,none,False),Region('dst',0x4010,0x4011,Kind.MMIO,one,none if mode=='route' else one,False),Region('low',0x8ffe,0x9000,Kind.RAM,two,none if stack=='second' else two,True),Region('high',0x9000,0x9002,Kind.RAM,two,none if stack=='first' else two,True))),{'src':src,'dst':dst})
    timer=RegisterFixture([253]);return Audited(c,lambda s:ledger.Ledger(c,s,decode,timer,2))
def rejected(fn,code):
    try:fn()
    except AdmissionError as e:ck(str(e)==code,'guard code')
    else:raise AssertionError('accepted')
for mode,stack,kind,changed in itertools.product(('ok','route','device'),('none','first','second'),('warm','por'),(False,True)):
    x=make(mode,stack);old=x.active;ck(x.cycle(0x3000,False)==('step','denied'),'denial');ck(x.cycle(0x3000)==('step','completed' if mode=='ok' else 'access_fault'),'move')
    if mode=='ok':
        for s in (False,True,True):x.sample(0x40,s)
        try:r=x.cycle(0x3000)
        except RouteError:ck(stack!='none','entry fault');counts['entry_faults']+=1
        else:
            ck(stack=='none' and r==('irq',7),'entry');ck(x.cycle(0x3000)==('step','completed'),'handler');ck(x.cycle(0x3000)==('step','completed'),'return');counts['entries']+=1
    else:counts['mmio_faults']+=1
    prior=x.receipts;head=verify(prior);old_rows=[r.payload for r in prior]
    if changed:x.cpu.mem[0x4567]^=1
    r=x.reset(kind);ck(r.phase=='ready','reset');last=x.receipts[-1].read();ck(last['reset']['recoveryInputChanged']==changed and last['inputChanged']==changed,'provenance');ck(last['reset']['phase']=='ready' and len(last['trace'])==4,'vectors');ck(last['retired']==0,'reset not retirement')
    if kind=='warm':ck(x.cycle(0x3000)==('step','completed'),'warm');counts['warm']+=1
    else:rejected(lambda:x.cycle(0x3000),'unknown_ccr');counts['por']+=1
    chain=x.receipts;ck(verify(chain[:len(prior)])==head and [r.payload for r in chain[:len(prior)]]==old_rows,'prefix exact');ck(verify(chain)==chain[-1].sha256,'chain')
    receipts=[r.read() for r in chain];ck(sum(r['retired'] for r in receipts)==x.total,'retirement conservation');ck(sum(row['outcome']=='completed' for r in receipts for row in r['dispatchRows'])==x.total,'row conservation');ck(all(r['retired']==0 for r in receipts if r['operation']!='cycle' or not r['dispatchRows']),'noninstruction credit');ck(all(r['after']['absoluteClt'] is None for r in receipts),'absolute unknown')
    # Detached reads and later mutable ledger history changes cannot rewrite prior receipt bytes.
    copy=chain[0].read();copy['before']['total']=999;old.rows[0]['code']='changed';old.known+=99;ck(verify(chain)==chain[-1].sha256 and chain[0].read()['before']['total']==0,'detached receipt');counts['scenarios']+=1;counts['receipts']+=len(chain);counts['completed']+=x.total
    for bad in (chain[:-1],chain[1:],(replace(chain[0],payload=chain[0].payload+b' '),)+chain[1:]):
        try:verify(bad,chain[-1].sha256)
        except ValueError:counts['chain_rejections']+=1
        else:raise AssertionError('modified chain accepted')
# Nested callback rejection must not produce a fictitious public operation receipt.
for swallowed in (False,True):
    x=make('ok','none');dev=x.cpu.data_bus.devices['dst'];write=dev.write
    def hook(o,w,v):
        write(o,w,v);prior=x.receipts
        try:x.reset('warm')
        except ReentryError:
            ck(x.receipts==prior,'nested journal unchanged')
            if not swallowed:raise
        else:raise AssertionError('nested accepted')
    dev.write=hook
    ck(x.cycle(0x3000)==('step','completed' if swallowed else 'internal_fault'),'outer result')
    ck(len(x.receipts)==1 and x.receipts[0].read()['retired']==int(swallowed),'single outer receipt');counts['callback_cases']+=1
# Record failed vector prefix and later successful reset without rewriting prior receipt.
for address in (0,2,4,6):
    x=make('ok','none');c=x.cpu;original=c.data_bus.address_map;two=frozenset({2});none=frozenset()
    rs=tuple(r for r in original.regions if r.name!='vectors')+tuple(Region('v'+str(a),a,a+2,Kind.RAM,two,none,True) for a in range(0,8,2) if a!=address)
    c.data_bus.address_map=AddressMap(rs);ck(x.reset('warm').phase=='blocked','blocked');prior=x.receipts[0];p=prior.read();ck(p['reset']['phase']=='blocked' and len(p['trace'])==address//2 and p['inputChanged'],'blocked prefix')
    c.data_bus.address_map=original;ck(x.reset('warm').phase=='ready','recovery');ck(x.receipts[0]==prior and verify(x.receipts)==x.receipts[-1].sha256,'blocked history');counts['vector_cases']+=1
# Out-of-band modification on a running epoch seals rather than dispatches.
x=make('ok','none');x.cpu.mem[0x4567]^=1;rejected(lambda:x.cycle(0x3000),'integrity');p=x.receipts[-1].read();ck(p['inputChanged'] and p['after']['state']=='fault' and p['retired']==0 and not p['dispatchRows'],'integrity receipt');counts['integrity_cases']+=1
print(json.dumps(dict(status='PASS',counts=dict(counts),newISAForms=0,observedClt=None,physicalClt=None),sort_keys=True))
