#!/usr/bin/env python3
"""Exact corrected core, startup TCC phase reset attribution only."""
import sys,json,hashlib,runpy
from pathlib import Path
root=Path(sys.argv[1]).resolve()
m=runpy.run_path('run_07_fuelmonitor19_clr.py',run_name='metadata')
for p,h in m['PINS'].items():assert m['blob']((root/p).read_bytes())==h
image=(root/'05269854.bin').read_bytes();assert m['sha'](image)==m['ROM']
sys.path.insert(0,str(root/'tools'))
from crank_cam_fixture import Bench,Timeline,edges_from_profile,labels,DEFAULT_PROFILE
from cpu16 import decode
eq=labels('05269854');F=m['FSYS'];profile=json.loads(Path(DEFAULT_PROFILE).read_bytes())
timeline=Timeline([(0,800),(40*720,800)],F);pins,edges=edges_from_profile(profile,1,1,0,timeline,500,40)
writes=[];calls=[]
class Trace(Bench):
    active=False;cur=None
    def step(self,pc):
        self.cur=pc
        if self.active and pc in (0x1675c,0x168a6,0x168a8,0x16a3e):
            calls.append(dict(clock=self.clk,pc=pc,counter=self.ram_word(0x10b)))
        super().step(pc);self.cur=None
    def wb(self,a,v):
        a&=0xfffff
        if self.active and a in (0xf810b,0xf810c):
            before=self.ram_word(0x10b);super().wb(a,v)
            writes.append(dict(clock=self.clk,pc=self.cur,address=a,value=v&255,before=before,after=self.ram_word(0x10b)))
        else:super().wb(a,v)
c=Trace(image,eq,pins,edges,timeline,500,{},F);c.div_policy='halt'
assert c.boot(F//2)==0xd0ae;c.active=True
assert not c.run(c.t0+int(0.22*F));assert not c.div_overflows and not c.cam_err_events
assert bytes(c.mem[:len(image)])==image
# Independently verify word continuity, actual writes and selected stock writer decode.
assert all(a['after']==b['before'] for a,b in zip(writes,writes[1:]))
decodes={hex(p):str(decode(image,p)) for p in sorted({w['pc'] for w in writes})}
resets=[w for w in writes if w['pc'] in (0x508a,0x5130)]
assert len(resets)==4 and [w['address'] for w in resets]==[0xf810b,0xf810c]*2 and all(w['value']==0 for w in resets)
assert all(w['after']==0 for w in resets[1::2])
# Interleave writes and call snapshots using nondecreasing model clocks; no claim for untraced writers.
out=dict(status='NATIVE_TCC_STARTUP_COUNTER_RESET_SCOPED_PASS',source_commit=m['BASE'],source_pins=m['PINS'],rom_sha256=m['ROM'],boot=c.t0,end=c.clk,writes=writes,calls=calls,writer_decodes=decodes,reset_pairs=2,physical='DEFERRED',additive_global_coverage=0)
Path(sys.argv[2]).write_text(json.dumps(out,indent=2),encoding='utf-8')
print('PASS',len(writes),'writes',len(calls),'TCC observations',len(resets),'reset bytes',flush=True)
