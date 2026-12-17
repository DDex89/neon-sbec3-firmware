#!/usr/bin/env python3
"""07 ADC09: passive ADC command/status/result-byte provenance in the historical fixture.
No direct routine calls, no RAM seeds, no ROM edits, no simulated VSS.
"""
import csv, datetime, hashlib, json, os, platform, statistics, subprocess, sys, tempfile, traceback, zipfile
from collections import Counter
from pathlib import Path

BASE = "c1c27611af370f5a1e6a0342215c2caac6e066d6"
ROM_REV = "93e9658ba48077c5a859d703110e9eca15de09ad"
ROM_SHA = "aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38"
PN = "05269854"
PINS = {
    "tools/cpu16.py": "9da4a5068bda97cd35f7b0f7556c166edeee2085",
    "tools/cpu16sim.py": "6d3b53e241085d4f686af59a06cb5a3c05315d37",
    "tools/cpu16frames.py": "2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7",
    "tools/cpu16_isa.json": "7cc7427ae08bd042e4ec007aab8f3458257d5742",
    "tools/crank_cam_fixture.py": "095e72114092887429cb8c0abbbee068cd15514f",
    "src/05269854/bank0.asm": "a29905d26d99f79d36cf41ae991b0f764dea5b11",
    "src/05269854/bank1.asm": "d52ae25c07425b84b3b70d4dba4e6aa60cfc4d26",
    "src/05269854/00_equates.asm": "e510d3e87bda0bd149d810dd883fd147888086f1",
    "third_party/ecu-test-bench/NEON_420A_CANDIDATE_01.json": "47399df4e92b60eaaba2f3d7fe7594f48b8c7c9c",
}
FSYS = 16777216
SCHEDULE=[(0.0,224),(0.9,200),(1.8,232),(2.7,224)]
DURATION=3.6
FIELDS={"raw_vbat":0x337,"corrected_vbat":0x317,"coefficient":0x338}
SITES={0x12184:"VBAT_UPDATE_IN",0x0641c:"CONSUMER_IN",0x1675c:"TCC_CONTROL_IN"}
PUBLICATION=0x121b2
CONSUMER=0x0641c

def reference(raw,k):
    return min(255,(raw*(248+k)+128)//256) if k<=16 else raw

def check(ok, msg):
    if not ok: raise AssertionError(msg)

def sha(b): return hashlib.sha256(b).hexdigest()
def blob(b): return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()


class PassiveCapture:
    """Record actual register loads and selected result boundaries, not physical timing."""
    def __init__(self, sites):
        self.sites=sites
        self.pit=None
        self.dead=None
        self.pit_rows=[]
        self.dead_rows=[]
    def before(self, cpu, pc):
        if pc==self.sites['pit_in']:
            if self.pit is not None:
                check('raw' not in self.pit,'overlapping PIT observation after raw load')
                self.pit['poll_visits']+=1
            else:
                self.pit={'entry_clock':cpu.clk,'stage':cpu.stage,'poll_visits':1}
        elif pc==self.sites['pit_result']:
            check(self.pit is not None and 'raw' in self.pit and 'coefficient' in self.pit,'PIT operand observation incomplete')
            self.pit.update(result_a=cpu.a,result_clock=cpu.clk)
        elif pc==self.sites['dead_in']:
            check(self.dead is None,'overlapping CalcDeadTime observation')
            self.dead={'entry_clock':cpu.clk,'stage':cpu.stage}
        elif pc==self.sites['dead_lookup_return']:
            check(self.dead is not None and 'corrected_load' in self.dead,'CalcDeadTime lookup without observed input')
            self.dead.update(lookup_b=cpu.b,lookup_clock=cpu.clk)
        elif pc==self.sites['dead_store']:
            check(self.dead is not None and 'lookup_b' in self.dead,'CalcDeadTime store without observed lookup')
            self.dead.update(store_d=cpu.d,store_clock=cpu.clk)
    def after(self, cpu, pc):
        if pc==self.sites['pit_load']:
            check(self.pit is not None,'PIT load without entry')
            self.pit.update(raw=cpu.a,raw_clock=cpu.clk)
        elif pc==self.sites['pit_coeff']:
            check(self.pit is not None and 'raw' in self.pit,'PIT coefficient without raw load')
            self.pit.update(coefficient=cpu.b,coefficient_clock=cpu.clk)
        elif pc==self.sites['pit_result']:
            row=self.pit
            check(row is not None and 'result_a' in row,'PIT result without pre-state')
            row.update(result_x_high=(cpu.ix>>8)&255,exchange_clock=cpu.clk)
            row['reference']=reference(row['raw'],row['coefficient'])
            row['match']=row['result_a']==row['result_x_high']==row['reference']
            self.pit_rows.append(row)
            self.pit=None
        elif pc==self.sites['dead_in']:
            self.dead.update(corrected_load=cpu.a,load_clock=cpu.clk)
        elif pc==self.sites['dead_store']:
            row=self.dead
            check(row is not None and 'store_d' in row,'CalcDeadTime output without pre-state')
            row.update(stored_word=(cpu.ram_byte(0x589)<<8)|cpu.ram_byte(0x58a),return_clock=cpu.clk)
            row['reference']=row['lookup_b']*8
            row['match']=row['store_d']==row['stored_word']==row['reference']
            self.dead_rows.append(row)
            self.dead=None
    def report(self):
        return dict(sites=self.sites,pit=self.pit_rows,deadtime=self.dead_rows,
                    incomplete_pit=self.pit,incomplete_deadtime=self.dead,
                    scope='Actual selected model registers and RAM outputs; no acquisition identity, lookup-table qualification or physical inference.')


def capture_sites(image, decode):
    def sequence(start, mnemonics):
        pc=start; result=[]
        for expected in mnemonics.split():
            ins=decode(image,pc)
            check(ins is not None and ins.mn==expected,'observer decode mismatch at '+hex(pc))
            result.append(ins); pc+=ins.size
        return result
    p=sequence(0x0557e,'TST BPL LDAA STAA LDAB ADDB BCS MUL ADCA BRA CMPB BHI MUL ADCA BCC LDAA XGDX')
    d=sequence(0x0641c,'LDAA LDX JSR CLRA ASLD ASLD ASLD STD RTS')
    check(p[2].addr==0x05584 and p[3].addr==0x05588 and p[-1].addr==0x055a8,'PIT identity mismatch')
    def operand(ins, value):
        check(any(v==value for _,v in ins.vals),'operand mismatch at '+hex(ins.addr))
    operand(p[2],0x7717); operand(p[3],0x337); operand(p[4],0x338); operand(d[0],0x317); operand(d[7],0x589)
    check(p[4].addr==0x0558c and d[3].addr==0x06428 and d[7].addr==0x06430,'output boundary identity mismatch')
    return dict(pit_in=p[0].addr,pit_load=p[2].addr,pit_coeff=p[4].addr,pit_result=p[-1].addr,
                dead_in=d[0].addr,dead_lookup_return=d[3].addr,dead_store=d[7].addr)


def self_test():
    # Host-only fake observer events. These are not CPU steps or ECU scenarios.
    from types import SimpleNamespace
    sites=dict(zip(('pit_in','pit_load','pit_coeff','pit_result','dead_in','dead_lookup_return','dead_store'),range(1,8)))
    o=PassiveCapture(sites)
    c=SimpleNamespace(clk=0,stage=0,a=0,b=0,ix=0,d=0,ram_byte=lambda addr: {0x589:0x03,0x58a:0x20}[addr])
    checks=[]
    def verify(ok,label):
        check(ok,label);checks.append(label)
    for raw,k,expected in [(224,8,224),(200,8,200),(255,16,255),(128,0,124),(200,17,200)]:
        o.before(c,1); c.a=raw; o.after(c,2); c.b=k; o.after(c,3)
        c.a=expected;o.before(c,4);c.ix=expected<<8;o.after(c,4)
        verify(o.pit_rows[-1]['match'],'synthetic PIT '+str((raw,k)))
    o.before(c,5);c.a=224;o.after(c,5);c.b=100;o.before(c,6);c.d=800;o.before(c,7);o.after(c,7)
    verify(o.dead_rows[-1]['match'],'synthetic downstream word')
    o.before(c,1);c.a=224;o.after(c,2);c.b=8;o.after(c,3);c.a=223;o.before(c,4);c.ix=223<<8;o.after(c,4)
    verify(not o.pit_rows[-1]['match'],'wrong PIT result rejected by comparison')
    o.before(c,5);c.a=224;o.after(c,5);c.b=100;o.before(c,6);c.d=799;o.before(c,7);o.after(c,7)
    verify(not o.dead_rows[-1]['match'],'wrong downstream result rejected by comparison')
    o.before(c,1);verify(o.report()['incomplete_pit'] is not None,'incomplete tail retained')
    o.before(c,1);verify(o.pit['poll_visits']==2,'legitimate ADC polling repeat retained')
    c.a=224;o.after(c,2)
    try: o.before(c,1)
    except AssertionError: checks.append('overlap after raw load rejected')
    else: raise AssertionError('overlap accepted')
    print(json.dumps(dict(status='HOST_OBSERVER_SELF_TEST_PASS',checks=checks,passed=len(checks),cpu_steps=0,newNativeExecutions=0),indent=2))



ADC_BASE = 0xFF700
ADC_CMD = ADC_BASE + 0x0D
ADC_STATUS = (ADC_BASE + 0x0E, ADC_BASE + 0x0F)
MUX_PORT = 0xFFA41

class AdcBusObservation:
    """Passive command/read association only. The historical fixture has no conversion event."""
    def __init__(self):
        self.rows=[]
        self.generation=0
        self.command_clock=None
        self.status_clock=None
        self.pending=None

    def event(self,cpu,kind,**fields):
        self.rows.append(dict(seq=len(self.rows), clock=cpu.clk, pc=cpu.trace_pc,
            active=int(cpu.active), stage=cpu.stage, event=kind,
            command_id=self.generation or None, command_clock=self.command_clock,
            selected_mux=getattr(cpu,'adc_sel',0), port_mux=cpu.mem[MUX_PORT]&7,
            acquisition_id=None, acquisition_clock=None, completion_clock=None, **fields))

    def write(self,cpu,addr,value):
        if addr==ADC_CMD:
            self.generation+=1
            self.command_clock=cpu.clk
            self.status_clock=None
            self.event(cpu,'ADC_COMMAND_WRITE',addr=addr,value=value)
        elif addr==MUX_PORT:
            self.event(cpu,'MUX_PORT_WRITE',addr=addr,value=value)

    def begin_read(self,addr):
        check(self.pending is None,'nested ADC result bus read')
        self.pending={'addr':addr,'queries':[]}

    def query(self,cpu,ch,value):
        if self.pending is None:
            self.event(cpu,'UNBOUND_QUERY',channel=ch,value=value)
        else:
            self.pending['queries'].append(dict(channel=ch,value=value,clock=cpu.clk))

    def end_read(self,cpu,addr,value):
        p=self.pending
        self.pending=None
        check(p is not None and p['addr']==addr,'read context mismatch')
        self.event(cpu,'ADC_RESULT_READ',addr=addr,value=value,queries=p['queries'],
                   prior_ready_status_clock=self.status_clock)

    def status(self,cpu,addr,value):
        if addr==ADC_STATUS[0] and value&0x80:
            self.status_clock=cpu.clk
        self.event(cpu,'ADC_STATUS_READ',addr=addr,value=value)

    def report(self):
        counts=Counter(r['event'] for r in self.rows)
        reads=[r for r in self.rows if r['event']=='ADC_RESULT_READ']
        invalid=[]
        for r in reads:
            a=r['addr']; q=r['queries']; ch=(a-ADC_BASE-0x10)//2%8
            # Both result representations call adc_value, even the unused byte.
            data_byte=bool(a&1) if a<ADC_BASE+0x20 else not bool(a&1)
            if len(q)!=1 or q[0]['channel']!=ch or q[0]['clock']!=r['clock'] or r['value']!=(q[0]['value'] if data_byte else 0):
                invalid.append(r['seq'])
        statuses=[r for r in self.rows if r['event']=='ADC_STATUS_READ']
        status_mismatch=[r['seq'] for r in statuses if r['value']!=(0x80 if r['addr']==ADC_STATUS[0] else 0xff)]
        commands=[r for r in self.rows if r['event']=='ADC_COMMAND_WRITE']
        command_mismatch=[r['seq'] for r in commands if r['selected_mux']!=r['port_mux']]
        # Do not infer a conversion from a command. Check recorder ordering and count read-through variation.
        generation=None; command_clock=None; ready_clock=None; association_errors=[]
        values={}
        for r in self.rows:
            if r['event']=='ADC_COMMAND_WRITE':
                generation=(generation or 0)+1; command_clock=r['clock']; ready_clock=None
            if r['event']=='ADC_STATUS_READ' and r['addr']==ADC_STATUS[0] and r['value']&0x80:
                ready_clock=r['clock']
            if r['command_id']!=generation or r['command_clock']!=command_clock:
                association_errors.append(r['seq'])
            if r['event']=='ADC_RESULT_READ':
                if r['prior_ready_status_clock']!=ready_clock:
                    association_errors.append(r['seq'])
                if generation is not None and len(r['queries'])==1:
                    q=r['queries'][0]
                    values.setdefault((generation,q['channel'],r['selected_mux']),set()).add(q['value'])
        changing=[dict(command_id=k[0],channel=k[1],selected_mux=k[2],query_values=sorted(v)) for k,v in values.items() if len(v)>1]
        chronological=all(a['clock']<=b['clock'] and a['seq']+1==b['seq'] for a,b in zip(self.rows,self.rows[1:]))
        return dict(scope='Command-write association, not acquisition identity; status read is not conversion completion; no physical timing',
            chronological=chronological,association_errors=association_errors,changing_query_groups=changing,
            counts=dict(counts),result_reads=len(reads),valid_result_reads=len(reads)-len(invalid),invalid_read_sequences=invalid,
            status_mismatches=status_mismatch,command_mux_mismatches=command_mismatch,
            pre_command_reads=sum(r['command_id'] is None for r in reads),
            reads_without_prior_ready_status=sum(r['prior_ready_status_clock'] is None for r in reads),
            conversion_completion_events=0, acquisition_identity='UNMODELED',completion_clock='UNMODELED',
            pending_read=self.pending,rows=self.rows)


def adc_self_test():
    from types import SimpleNamespace
    c=SimpleNamespace(clk=1,trace_pc=0,active=True,stage=0,adc_sel=2,mem=bytearray(1<<20))
    c.mem[MUX_PORT]=2
    a=AdcBusObservation();checks=[]
    def verify(ok,label):
        check(ok,label);checks.append(label)
    def read(addr,ch,q,v):
        a.begin_read(addr);a.query(c,ch,q);a.end_read(c,addr,v)
    read(ADC_BASE+0x17,3,224,224)
    verify(a.report()['pre_command_reads']==1,'pre-command read kept unassociated')
    a.write(c,ADC_CMD,0x30)
    verify(a.generation==1 and a.command_clock==1,'command ID only')
    c.clk=3;a.status(c,ADC_STATUS[0],0x80)
    c.clk=4;read(ADC_BASE+0x17,3,224,224)
    verify(a.rows[-1]['prior_ready_status_clock']==3,'ready status observation retained')
    c.clk=5;read(ADC_BASE+0x17,3,200,200)
    verify(a.rows[-1]['command_id']==a.rows[-2]['command_id']==1 and a.rows[-1]['value']==200,'changed read within same command not rejected')
    read(ADC_BASE+0x16,3,200,0);read(ADC_BASE+0x26,3,200,200);read(ADC_BASE+0x27,3,200,0)
    verify(a.report()['valid_result_reads']==6,'both byte layouts')
    c.mem[MUX_PORT]=5;a.write(c,MUX_PORT,5)
    verify(a.rows[-1]['selected_mux']==2 and a.rows[-1]['port_mux']==5,'live mux separated from latched select')
    c.adc_sel=5;c.clk=6;a.write(c,ADC_CMD,0x30);read(ADC_BASE+0x17,3,200,200)
    verify(a.generation==2 and a.rows[-1]['prior_ready_status_clock'] is None,'new command clears status association')
    verify(not a.report()['command_mux_mismatches'],'command captures actual selected mux')
    read(ADC_BASE+0x17,3,200,201)
    verify(len(a.report()['invalid_read_sequences'])==1,'wrong byte detected')
    a.status(c,ADC_STATUS[0],0)
    verify(len(a.report()['status_mismatches'])==1,'unexpected status detected')
    a.query(c,3,200)
    verify(a.report()['counts']['UNBOUND_QUERY']==1,'unbound query retained')
    verify(all(r['acquisition_id'] is None and r['completion_clock'] is None for r in a.rows),'no fabricated conversion identity or clock')
    verify(a.report()['chronological'] and not a.report()['association_errors'],'command and status chronology')
    verify(a.report()['changing_query_groups']==[dict(command_id=1,channel=3,selected_mux=2,query_values=[200,224])],'within-command query variation retained')
    a.rows[-1]['command_id']=999
    verify(bool(a.report()['association_errors']),'wrong command association detected')
    print(json.dumps(dict(status='HOST_ADC_OBSERVER_SELF_TEST_PASS',checks=checks,passed=len(checks),cpu_steps=0,newNativeExecutions=0),indent=2))


def execute(t, gitdir, log, result):
    def emit(*x): print(*x,file=log,flush=True)
    def git(*args): return subprocess.check_output(["git","-C",str(gitdir),*args],stderr=log,timeout=180)
    check(git("cat-file","-t",BASE).strip()==b"commit","source commit unavailable")
    root=t/"stock"
    for name,pin in PINS.items():
        b=git("show",BASE+":"+name)
        check(blob(b)==pin,"blob mismatch "+name)
        f=root/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
        emit("PIN",name,pin,"PASS")
    roots=[Path.cwd()]
    image=None
    for r in roots:
        for d in (r,r/"roms",r/"build",r/"neon-sbec3-firmware"/"roms",r/"neon-sbec3-firmware"/"build",r/"recore-sbec3"/"references"/PN/"original"):
            for f in (d/(PN+".bin"),d/("P"+PN+".bin"),d/"flash.bin"):
                if f.is_file() and f.stat().st_size==131072:
                    b=f.read_bytes()
                    if sha(b)==ROM_SHA:
                        image=b;emit("local ROM",f);break
            if image is not None: break
        if image is not None: break
    if image is None:
        d=t/"rom-source";d.mkdir()
        subprocess.run(["git","init","-q",str(d)],check=True,stdout=log,stderr=log)
        subprocess.run(["git","-C",str(d),"fetch","--no-tags","--depth=1","https://github.com/DDex89/recore-sbec3.git",ROM_REV],check=True,stdout=log,stderr=log,timeout=180)
        check(subprocess.check_output(["git","-C",str(d),"rev-parse","FETCH_HEAD"]).decode().strip()==ROM_REV,"ROM revision")
        image=subprocess.check_output(["git","-C",str(d),"show",ROM_REV+":references/"+PN+"/original/flash.bin"],stderr=log)
    check(len(image)==131072 and sha(image)==ROM_SHA,"ROM identity")
    check(image[0x321]&0x20,"factory TCC option")
    emit("ROM",ROM_SHA,"PASS")
    sys.path.insert(0,str(root/"tools"))
    from crank_cam_fixture import Bench, Timeline, edges_from_profile, labels, DEFAULT_PROFILE, apply_image_profile
    from cpu16 import decode
    # Match the existing IAC/TCC ordinary fixture defaults; not --relays profile.
    profile=json.loads(Path(DEFAULT_PROFILE).read_bytes())
    eq=labels(PN)
    check(apply_image_profile(image,eq),"exact-image temperature profile")
    check(eq["CoolantRaw"]==0x314 and eq["AirTempRaw"]==0x312 and eq["IoCtl12"]==0x812,"thermal mapping")
    check(decode(image,PUBLICATION).mn=="STAA","publication opcode")
    check(decode(image,CONSUMER).mn=="LDAA","consumer opcode")
    cycles=32
    timeline=Timeline([(0,800),(cycles*720,800)],FSYS)
    pins,edges=edges_from_profile(profile,1,1,0,timeline,500,cycles)
    rows=[]
    capture=PassiveCapture(capture_sites(image,decode))
    adc_observer=AdcBusObservation()
    class Trace(Bench):
        active=False
        stage=0
        trace_pc=-1
        def voltage_fields(self):
            return tuple(self.ram_byte(a) for a in FIELDS.values())
        def observe_voltage(self,event,pc=-1,previous=None,value=-1):
            values=self.voltage_fields()
            rows.append(dict(seq=len(rows),clock=self.clk,event=event,active=int(self.active),
                pc=pc,stage=self.stage,requested_vbat=self.adc_in["BatteryVolts"],
                observed_value=value,acquisition_id="",acquisition_clock="",
                previous=json.dumps(previous) if previous is not None else "",
                **dict(zip(FIELDS,values))))
        def rb(self,a):
            a &= 0xfffff
            if ADC_BASE+0x10<=a<ADC_BASE+0x40:
                adc_observer.begin_read(a)
                v=super().rb(a)
                adc_observer.end_read(self,a,v)
                return v
            v=super().rb(a)
            if a in ADC_STATUS: adc_observer.status(self,a,v)
            return v
        def wb(self,a,v):
            a &= 0xfffff; v &= 255
            super().wb(a,v)
            if a in (ADC_CMD,MUX_PORT): adc_observer.write(self,a,v)
        def adc_value(self,ch):
            v=super().adc_value(ch)
            adc_observer.query(self,ch,v)
            if ch==3:
                self.observe_voltage("ADC_RESULT_QUERY",self.trace_pc,value=v)
            return v
        def step(self,pc):
            self.trace_pc=pc
            if self.active:
                elapsed=(self.clk-self.t0)/FSYS
                stage=max(i for i,(start,_) in enumerate(SCHEDULE) if elapsed>=start)
                if stage!=self.stage:
                    self.stage=stage
                    self.adc_in["BatteryVolts"]=SCHEDULE[stage][1]
                    self.observe_voltage("INPUT_CHANGE",pc)
                    print("STAGE",stage+1,"/4",self.adc_in["BatteryVolts"],flush=True)
                if pc in SITES:
                    self.observe_voltage(SITES[pc],pc)
            before=self.voltage_fields()
            if self.active: capture.before(self,pc)
            super().step(pc)
            if self.active: capture.after(self,pc)
            if before!=self.voltage_fields():
                self.observe_voltage("VBAT_STATE_CHANGE",pc,before)
            if self.active and pc==PUBLICATION:
                self.observe_voltage("MAIN_PUBLICATION",pc)
            if self.active and pc==CONSUMER:
                self.observe_voltage("CONSUMER_READ",pc,value=self.a)
    cpu=Trace(image,eq,pins,edges,timeline,500,{"CoolantC":25,"AirC":25,"MapRaw":77,"ThrottleRaw":40,"BatteryVolts":224},FSYS)
    cpu.div_policy="halt"
    try:
        cpu.observe_voltage("PREBOOT")
        result["nativeAttempted"]=True
        check(cpu.boot(FSYS//2)==0x0d0ae,"unexpected MAIN entry")
        cpu.active=True
        cpu.observe_voltage("BOOT")
        result["boot_clock"]=cpu.t0
        check(cpu.run(cpu.t0+round(DURATION*FSYS)) is False,"unexpected stop")
        cpu.observe_voltage("END")
        result["run_ok"]=True
    finally:
        if rows:
            with (t/"trace.csv").open("w",newline="") as f:
                w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
        (t/"vbat06_observations.json").write_text(json.dumps(capture.report(),indent=2))
        (t/"adc09_events.json").write_text(json.dumps(adc_observer.report(),indent=2))
        result.update(events=dict(Counter(r["event"] for r in rows)),
            cam_errors=cpu.cam_err_events,division_overflows=cpu.div_overflows)
        emit("EVENTS",result["events"])
    check(not cpu.div_overflows and cpu.cam_err_events==0,"fixture execution errors")
    check(bytes(cpu.mem[:len(image)])==image,"FLASH changed")
    check(all(x["clock"]<=y["clock"] for x,y in zip(rows,rows[1:])),"clock order")
    post=[r for r in rows if r["active"]]
    check(sum(r["event"]=="INPUT_CHANGE" for r in post)==len(SCHEDULE)-1,"input schedule")
    current=tuple(rows[0][k] for k in FIELDS)
    for row in rows[1:]:
        observed=tuple(row[k] for k in FIELDS)
        if row["event"]=="VBAT_STATE_CHANGE":
            check(tuple(json.loads(row["previous"]))==current and observed!=current,"change continuity")
            current=observed
        elif row["event"]!="ADC_RESULT_QUERY":
            check(observed==current,"state changed outside observed instruction")
    queries=[r for r in rows if r["event"]=="ADC_RESULT_QUERY"]
    pubs=[r for r in post if r["event"]=="MAIN_PUBLICATION"]
    reads=[r for r in post if r["event"]=="CONSUMER_READ"]
    query_match=sum(r["observed_value"]==r["requested_vbat"] for r in queries)
    pub_match=sum(r["corrected_vbat"]==reference(r["raw_vbat"],r["coefficient"]) for r in pubs)
    read_match=sum(r["observed_value"]==r["corrected_vbat"] for r in reads)
    stages=[]
    for i,(start,requested) in enumerate(SCHEDULE):
        sub=[r for r in post if r["stage"]==i]
        p=[r for r in sub if r["event"]=="MAIN_PUBLICATION"]
        d=[r for r in sub if r["event"]=="CONSUMER_READ"]
        q=[r for r in sub if r["event"]=="ADC_RESULT_QUERY"]
        check(len(p)>=3 and len(d)>=10 and q,"insufficient stage observations")
        settled=p[-3:]
        stages.append(dict(stage=i,requested=requested,queries=len(q),publications=len(p),consumer_reads=len(d),
            settled_raw=sorted(set(r["raw_vbat"] for r in settled)),
            settled_corrected=sorted(set(r["corrected_vbat"] for r in settled)),
            settled_coefficient=sorted(set(r["coefficient"] for r in settled)),
            consumer_last10=sorted(set(r["observed_value"] for r in d[-10:])),
            reference_matches=sum(r["corrected_vbat"]==reference(r["raw_vbat"],r["coefficient"]) for r in p)))
    result.update(pit_pairs=len(capture.pit_rows),deadtime_pairs=len(capture.dead_rows),
        pit_matches=sum(r["match"] for r in capture.pit_rows),deadtime_matches=sum(r["match"] for r in capture.dead_rows),
        pit_coefficients=sorted({r["coefficient"] for r in capture.pit_rows}),
        incomplete_pit=capture.pit is not None,incomplete_deadtime=capture.dead is not None)
    check(capture.pit_rows and capture.dead_rows,"missing new output observations")
    check(all(r["match"] for r in capture.pit_rows+capture.dead_rows),"new output comparison mismatch")
    result.update(schedule=SCHEDULE,duration_seconds=DURATION,stages=stages,
        adc_queries=len(queries),adc_query_matches=query_match,
        main_publications=len(pubs),same_snapshot_reference_matches=pub_match,
        actual_consumer_reads=len(reads),consumer_read_matches=read_match,
        dynamic_raw_agreement=all(s["settled_raw"]==[s["requested"]] for s in stages),
        acquisition_identity="UNKNOWN",physical_voltage="OPEN",physical="DEFERRED",
        additive_global_coverage=0)
    ar=adc_observer.report()
    result['adc09']={k:v for k,v in ar.items() if k!='rows'}
    check(ar['counts'].get('ADC_COMMAND_WRITE',0)>0 and ar['counts'].get('ADC_STATUS_READ',0)>0 and ar['result_reads']>0,'missing ADC bus observations')
    check(not ar['invalid_read_sequences'] and not ar['status_mismatches'] and not ar['command_mux_mismatches'] and not ar['pending_read'] and not ar['counts'].get('UNBOUND_QUERY',0),'ADC observation mismatch')
    check(ar['valid_result_reads']==ar['result_reads'],'result byte mismatch')
    check(ar['chronological'] and not ar['association_errors'],'command association order')
    q3=[(q['clock'],r['pc'],q['value']) for r in ar['rows'] if r['event']=='ADC_RESULT_READ' for q in r['queries'] if q['channel']==3]
    legacy=[(r['clock'],r['pc'],r['observed_value']) for r in queries]
    check(q3==legacy,'channel-3 query crosswalk mismatch')
    result['adc09']['channel3_legacy_query_matches']=len(q3)
    result['status']='NATIVE_ADC_COMMAND_READ_OBSERVATION_PASS'
    emit("PASS",result)

def desktop():
    if os.name=='nt':
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders') as key:
            return Path(os.path.expandvars(winreg.QueryValueEx(key,'Desktop')[0]))
    return Path.home()/'Desktop'


def find_source(work, roots, log):
    for root in roots:
        if not root.is_dir(): continue
        for base,dirs,files in os.walk(root,followlinks=False):
            here=Path(base)
            if '.git' in dirs or '.git' in files:
                proc=subprocess.run(['git','-C',str(here),'cat-file','-t',BASE],capture_output=True,timeout=15)
                if proc.returncode==0 and proc.stdout.strip()==b'commit': return here
            dirs[:]=[d for d in dirs if not d.startswith('.') and d not in ('node_modules','__pycache__')]
    source=work/'stock_git';source.mkdir()
    subprocess.run(['git','init','-q',str(source)],check=True,stdout=log,stderr=log)
    subprocess.run(['git','-C',str(source),'fetch','--depth=1','--no-tags','https://github.com/DDex89/neon-sbec3-firmware.git',BASE],check=True,timeout=180,stdout=log,stderr=log)
    check(subprocess.check_output(['git','-C',str(source),'rev-parse','FETCH_HEAD']).decode().strip()==BASE,'source commit identity')
    return source


def find_rom(roots):
    import io
    def exact(b): return len(b)==131072 and sha(b)==ROM_SHA
    def scan(z,depth=0):
        for i in z.infolist():
            if i.file_size==131072:
                b=z.read(i)
                if exact(b): return b
            if depth<2 and i.filename.lower().endswith('.zip') and i.file_size<100_000_000:
                try:
                    with zipfile.ZipFile(io.BytesIO(z.read(i))) as zz:
                        b=scan(zz,depth+1)
                        if b is not None:return b
                except (OSError,RuntimeError,zipfile.BadZipFile):pass
        return None
    seen=set()
    for root in roots:
        if not root.is_dir():continue
        for base,dirs,files in os.walk(root,followlinks=False):
            here=Path(base).resolve()
            if here in seen:dirs[:]=[];continue
            seen.add(here)
            dirs[:]=[d for d in dirs if not d.startswith('.') and d not in ('node_modules','__pycache__')]
            for name in files:
                f=here/name
                try:
                    if f.suffix.lower() in ('.bin','.rom') and f.stat().st_size==131072:
                        b=f.read_bytes()
                        if exact(b):return b
                    if f.suffix.lower()=='.zip' and any(k in name.lower() for k in ('rom','sbec','neon','repo','fcc','07_')):
                        with zipfile.ZipFile(f) as z:
                            b=scan(z)
                            if b is not None:return b
                except (OSError,RuntimeError,zipfile.BadZipFile):pass
    return None


def main():
    if sys.argv[1:]==['--self-test']:adc_self_test();return 0
    check(__debug__,'do not use -O')
    desk=desktop()
    check(desk.is_dir(),'Desktop unavailable')
    roots=[desk/'repo',Path.home()/'Downloads',desk]
    with tempfile.TemporaryDirectory(prefix='07_adc09_') as td:
        t=Path(td); old=Path.cwd()
        result=dict(status='BLOCKED_OR_FAIL',source_commit=BASE,rom_sha256=ROM_SHA,
                    runner_sha256=sha(Path(__file__).read_bytes()),pins=PINS,
                    scope='Offline passive ADC command/read observation; no conversion lifecycle model, hardware or calibration changes',
                    physical='DEFERRED',nativeAttempted=False,newNativeExecutions=0,additive_global_coverage=0)
        with (t/'full.log').open('w',encoding='utf-8') as log:
            print(platform.platform(),sys.version,'BASE',BASE,file=log,flush=True)
            try:
                source=find_source(t,roots,log)
                b=find_rom(roots)
                if b is not None:(t/(PN+'.bin')).write_bytes(b)
                os.chdir(t)
                execute(t,source,log,result)
                result['newNativeExecutions']=1
            except Exception:traceback.print_exc(file=log)
            finally:os.chdir(old)
            print('SUMMARY',result,file=log,flush=True)
        (t/'summary.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
        archive=desk/('07_ADC09_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.zip')
        files={name:(t/name).read_bytes() for name in ('summary.json','full.log','trace.csv','vbat06_observations.json','adc09_events.json') if (t/name).is_file()}
        files['runner.py']=Path(__file__).read_bytes()
        with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
            for name,data in files.items():z.writestr(name,data)
            z.writestr('SHA256SUMS.txt',''.join(sha(data)+'  '+name+'\n' for name,data in sorted(files.items())))
        with zipfile.ZipFile(archive) as z:check(z.testzip() is None,'archive CRC')
        print(result['status'],archive,'SHA256',sha(archive.read_bytes()),flush=True)
        return int(result['status']!='NATIVE_ADC_COMMAND_READ_OBSERVATION_PASS')
if __name__=='__main__':sys.exit(main())
