"""Run from directory containing routed.py, g/ (G04 gate.zip extracted),
native/core (g05.zip), build/05032017AA.bin. Python scheduled.py warm -624.
"""
import hashlib,sys,pathlib,json,io,contextlib
from routed import Routed

class Scheduled(Routed):
    """Fixed profile instruction clock. Equal levels prefer QSPI by fixture policy."""
    def arm(self, now, latency):
        self.tick=now+1024
        self.period=1024
        self.latency=latency
        self.due=None
        self.pit_pending=self.q_pending=False

    def start(self, now):
        if not self.busy or self.due is not None:
            raise ValueError('invalid schedule')
        self.due=now+self.latency
        self.latency=32
        self.q_pending=False
        return self.due

    def advance(self, now):
        if now>=self.tick:
            self.tick+=self.period*(1+(now-self.tick)//self.period)
            self.pit_pending=bool(self.word(0xffa24))
        if self.due is None or now<self.due:
            return False
        self.complete()
        self.due=None
        self.q_pending=True
        return True

    def accept(self, mask):
        q=self.irq('qspi') if self.q_pending and self.mem[0xffc1c]&128 else None
        p=self.irq('pit') if self.pit_pending else None
        if q and q[0]>mask and (not p or q[0]>=p[0]):
            self.q_pending=False
            return 'qspi'
        if p and p[0]>mask:
            self.pit_pending=False
            return 'pit'
        return None

assert __debug__
mode,delta=sys.argv[1:]
assert mode in ('warm','cold')
base=pathlib.Path('g')
sys.path.insert(0,str(base.resolve()))
raw=(base/'gate.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='cdfe4df688a52707aa945b102d2af2ae79ae1fe309303f07846ccec9e78f2d61'
s=raw.decode()
s=s[:s.index('        import os')]+'''        t["due"]=anchor+int(delta)
'''+s[s.index("    if t and t['due']"):]
def patch(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
patch('self.live=True','''self.bus=Routed()
        for addr in (0xffa22,0xffa23,0xffa24,0xffa25,0xffc04,0xffc05,0xffc1c,0xffc1d):
            self.bus.write(addr,self.mem[addr])
        self.bus.commanded=bool(self.adc_commands)
        self.live=True''')
patch('return 128 if self.done else 0','''assert self.bus.done==self.done
                return self.bus.read(a)''')
patch('return self.samples[ch]','''assert self.samples[ch]==self.bus.read(a)
                return self.bus.read(a)
            if a==0xff70f:
                b=super().rb(a)
                self.bus.mem[a]=self.mem[a]
                assert self.bus.read(a)==b
                return self.bus.read(a)''')
patch('if not self.live:return','''if not self.live:return
        if a in (0xffc1c,0xffc1d,0xffc1f,0xffa22,0xffa23,0xffa24,0xffa25,0xffc04,0xffc05):
            self.bus.write(a,v&255)
        if a==0xff70d:
            self.bus.write(0xffa19,self.mem[0xffa19])
            self.bus.write(a,v&255,self.codes)''')
patch('assert sel==0x8f04','self.bus.write(a,v)\n                assert sel==0x8f04')
patch('else:self.sync+=1;self.done=True','else:self.sync+=1;self.done=True;self.bus.done=True')
patch("t['complete']=c.steps;c.done=True","t['complete']=c.steps;c.done=True;c.bus.complete()")
patch("and c.done and","and c.bus.irq('qspi') and")
patch('c.enter_accepted_irq(handlers[kind],3)',"""level,vector=c.bus.irq(kind)
        handler=int.from_bytes(im[2*vector:2*vector+2],'big')
        assert level==3 and handler==handlers[kind]
        c.enter_accepted_irq(handler,level)""")
# First transfer latency calibrated from warm/cold G04 baseline launch steps.
patch('boot=c.steps;c.setup()',"""boot=c.steps;c.setup()
c.bus.arm(boot,(85619 if mode=='cold' else 85509)+int(delta))""")
patch('tick=boot+1024;pending=False;active=None','active=None')
patch('due=None if hold else self.steps+(1024 if qmode==\'late\' else 32)','due=self.bus.start(self.steps)')
s=s[:s.index('    if c.steps==anchor')]+"""    if c.bus.advance(c.steps):
        t['complete']=c.steps;c.done=True
"""+s[s.index('    if p==main and not active:'):]
s=s[:s.index('    if c.steps>=tick:')]+"""    kind=None if active else c.bus.accept((c.ccr()>>5)&7)
    if kind:
        ready=kind=='qspi'
"""+s[s.index('        active=dict(kind=kind'):]
patch('        else:pending=False','')
sys.argv=['gate.py','.','native','05032017AA',mode,'ramp','drop_first']
out=io.StringIO()
with contextlib.redirect_stdout(out):
    exec(compile(s,'gate.py','exec'),dict(__file__=str(base/'gate.py'),Routed=Scheduled,delta=delta))
result=json.loads(out.getvalue())
assert result==json.loads((base/(mode+delta+'.json')).read_bytes())
print(mode,delta,result['steps'],len(result['events']),len(result['tx']),flush=True)
