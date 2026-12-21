"""Audit the original timing assertion without rewriting the evidence."""
import json,sys,hashlib
from pathlib import Path
from run_group03_irq19 import schedule,SLOT,EXPECTED,require
d=json.loads(Path(sys.argv[1]).read_bytes())
require(d['runner']==hashlib.sha256(Path(__file__).with_name('run_group03_irq19.py').read_bytes()).hexdigest(),'runner')
queue=schedule()
require(d['schedule']==[list(x) for x in queue] and set(d['profiles'])==set(EXPECTED),'inputs')
for pn,r in d['profiles'].items():
    require([k for k,v in r['checks'].items() if not v]==['all_rx'],'original verdict')
    reads=r['reads']
    require(len(reads)==len(queue)==36 and [x[1] for x in reads]==[x[1] for x in queue],'values')
    latency=[t-u for (t,v),(u,w) in zip(reads,queue)]
    states=dict((s,t) for t,s in r['history'])
    require(queue[0][1]==247 and states[7]<=reads[0][0]<states[8] and queue[0][0]<=reads[0][0]<r['events'][0][0],'polled F7')
    rx=[t for t,ctrl,full in r['events'] if full and ctrl&32]
    require(len(rx)==35 and all(u<=e<=t<u+SLOT for e,(t,_),(u,_) in zip(rx,reads[1:],queue[1:])),'SCI timing')
    require([s for t,s in r['history'] if 41500000<t<43000000]==[13,14,13,14],'split recovery')
    print(pn,'PASS F7',latency[0],'max SCI',max(latency[1:]))
