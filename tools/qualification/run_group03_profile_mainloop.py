#!/usr/bin/env python3
"""Exact-ROM natural first MainLoop iteration + controlled ADC selector matrix.

Observation-only instance wrappers delegate original step/rb/wb; no global patches.
Controlled matrix changes ONLY low 3 counter bits and host input values after boot,
then executes the actual MainLoop JSR through its first return. Not a natural run.
"""
import argparse
from collections import Counter, defaultdict
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import struct
import sys
import zipfile

from group03_profile_loader import ROOT, catalogue, load_profile, new_profile_session, sha256, git_blob
from run_group03_profile_loader import CORE_PINS, defaults, find_images, owner_roots
from run_group03_profile_reset_entry import EXPECTED, FSYS, MAX_CLK, legacy, state
from cpu16 import decode
from cpu16sim import RAM_BASE
from crank_cam_fixture import ADC, ADC_DIRECT

PORTC = 0xFFA41
MAX_EVENTS = 200000
BASES = ('04887050','05293013AC','05269854')
MARKERS = [0x41,0x42,0x43,0x44,0x45,0x46,0x47,0x48]


def require(test, msg):
    if not test:
        raise ValueError(msg)


def layout(image, pn, spec, profile):
    """Decode own ROM scan and MainLoop call. No symbol inheritance."""
    start = spec['spans']['adc_scan']['start']
    a = start
    direct = {}
    ch = None
    counts = []
    while a < start + 300:
        ins = decode(image,a)
        require(ins is not None, 'ADC scan decode failed')
        v = dict(ins.vals)
        if ins.mn == 'LDAB' and ins.mode == 'IND16, Z' and 0x7711 <= v['gggg'] <= 0x771F:
            ch = (v['gggg'] - 0x7711)//2
        if ins.mn == 'STAB' and ins.mode == 'IND16, Z' and ch is not None:
            direct.setdefault(ch, []).append(v['gggg'])
        if ins.mn == 'LDE' and ins.mode == 'IND16, Z':
            counts.append(v['gggg'])
        a += ins.size
        if ins.mn == 'RTS':
            break
    else:
        raise ValueError('ADC scan has no bounded RTS')
    require(set(direct)==set(range(8)) and sum(map(len,direct.values()))==10 and len(counts)==1,'unexpected direct scan shape')
    entry=EXPECTED[pn][1]
    ins=decode(image,entry)
    require(ins.mn=='JSR' and ins.target()==start,'MainLoop does not call own ADC scan first')
    counter=counts[0]
    require(profile.equates().get('Count3s',counter)==counter,'own counter label conflicts with instruction')
    masks_span=spec['spans']['adc_masks']
    masks=image[masks_span['start']:masks_span['start']+8]
    return dict(start=start,end=a,direct=direct,counter=counter,entry=entry,next_pc=entry+ins.size,masks=list(masks))


class Trace:
    def __init__(self,cpu,lay,profile):
        self.cpu=cpu
        self.lay=lay
        self.profile=profile
        self.pc=None
        self.first_steps=cpu.steps
        self.start_clock=cpu.clk
        self.n=0
        self.event_count=0
        self.pcs=Counter()
        self.instruction_digest=hashlib.sha256()
        self.bus_digest=hashlib.sha256()
        self.events=[]
        self.fault_calls=[]
        self.ram_reads=Counter()
        self.ram_writes=Counter()
        self.watch={RAM_BASE+off for offsets in lay['direct'].values() for off in offsets}
        self.watch.update(RAM_BASE+off for _,off in profile.raw_mux)
        self.watch.update((RAM_BASE+lay['counter'],RAM_BASE+lay['counter']+1))
        self.first_pc=None
        self.last_pc=None

    def record(self,op,a,v):
        a &= 0xFFFFF
        v &= 0xFF
        self.event_count+=1
        require(self.event_count<=MAX_EVENTS,'trace event bound exceeded')
        pc=self.pc if self.pc is not None else 0xFFFFFFFF
        self.bus_digest.update(struct.pack('>IBIIB',self.n,op,a,pc,v))
        if RAM_BASE<=a<RAM_BASE+0x1000:
            (self.ram_reads if op==0 else self.ram_writes)[a-RAM_BASE]+=1
        in_ram=RAM_BASE<=a<RAM_BASE+0x1000
        in_scan=self.pc is not None and self.lay['start']<=self.pc<self.lay['end']
        if a in self.watch or ADC<=a<ADC+0x40 or a==PORTC or (in_ram and in_scan):
            event=dict(i=self.event_count,step=self.n,pc=self.pc,clock=self.cpu.clk-self.start_clock,
                       op='R' if op==0 else 'W',a=a,v=v,irq=len(self.cpu.isr_stack))
            if in_ram and op==1:
                event['stored']=self.cpu.mem[a]  # observe actual byte after delegated write
            self.events.append(event)

    @contextmanager
    def observe(self):
        cpu=self.cpu
        step,rb,wb=cpu.step,cpu.rb,cpu.wb
        def wrapped_step(pc):
            self.n+=1
            require(self.n<=MAX_EVENTS,'trace instruction bound exceeded')
            self.pc=pc
            self.pcs[pc]+=1
            self.first_pc=pc if self.first_pc is None else self.first_pc
            self.last_pc=pc
            self.instruction_digest.update(struct.pack('>III',pc,cpu.clk-self.start_clock,len(cpu.isr_stack)))
            if pc==self.profile.rf_addr:
                row=cpu.iy
                delta=row-self.profile.fault_start
                valid=0<=delta<len(self.profile.fault_table) and delta%10==0
                raw=self.profile.fault_table[delta:delta+10] if valid else b''
                self.fault_calls.append(dict(step=self.n,clock=cpu.clk-self.start_clock,pc=pc,
                    row=row,yk=cpu.yk,valid_row=valid,attributes=raw[3] if valid else None,
                    pcode=f'P{int.from_bytes(raw[6:8],"big"):04X}' if valid and raw[6:8]!=b'\0\0' else None))
            try:
                return step(pc)
            finally:
                self.pc=None
        def wrapped_rb(a):
            v=rb(a)
            self.record(0,a,v)
            return v
        def wrapped_wb(a,v):
            out=wb(a,v)
            self.record(1,a,v)
            return out
        require(not any(n in cpu.__dict__ for n in ('step','rb','wb')),'unexpected instance hook')
        cpu.step,cpu.rb,cpu.wb=wrapped_step,wrapped_rb,wrapped_wb
        try:
            yield self
        finally:
            del cpu.step,cpu.rb,cpu.wb

    def scan(self):
        """Pair observed result-register byte reads to actual RAM STABs in scan routine."""
        current=None
        sequences=[]
        stores=[]
        phase=None
        last_read=None
        for e in self.events:
            pc=e['pc']
            if pc is None or not self.lay['start']<=pc<self.lay['end'] or e['irq']:
                continue
            a,v=e['a'],e['v']
            if e['op']=='W' and a==PORTC:
                current=v&7
            if e['op']=='W' and a==ADC+0x0D:
                require(current is not None,'conversion has no observed port C selection')
                phase=dict(control=v,select=current,reads=[])
                sequences.append(phase)
                last_read=None
            if e['op']=='R' and ADC+0x10<=a<ADC+0x20 and a&1:
                require(phase is not None,'result read without start')
                last_read=dict(channel=(a-ADC-0x10)//2,pc=pc,value=v,step=e['step'],event=e['i'])
                phase['reads'].append(last_read)
            if e['op']=='W' and RAM_BASE<=a<RAM_BASE+0x1000:
                ins=decode(self.cpu.mem,pc)
                if ins.mn=='STAB':
                    require(last_read is not None,'RAM STAB without observed ADC result')
                    stores.append(dict(phase=phase['control'],select=phase['select'],channel=last_read['channel'],
                                       offset=a-RAM_BASE,read_pc=last_read['pc'],write_pc=pc,value=v,
                                       read_value=last_read['value'],stored=e['stored'],event=e['i']))
        return sequences,stores

    def consumers(self,stores):
        """Record reads while a byte's latest observed write is its ADC scan producer.
        This is address/source-order evidence, NOT instruction-level taint or signal semantics.
        """
        producers={s['event']:s for s in stores}
        live={}
        consumers=defaultdict(Counter)
        examples={}
        mismatches=Counter()
        for e in self.events:
            if not RAM_BASE<=e['a']<RAM_BASE+0x1000:
                continue
            off=e['a']-RAM_BASE
            if e['op']=='W':
                live.pop(off,None)
                if e['i'] in producers:
                    live[off]=producers[e['i']]
            elif off in live and e['pc'] is not None and not self.lay['start']<=e['pc']<self.lay['end']:
                s=live[off]
                key=(off,s['phase'],s['select'],s['channel'],s['event'])
                site=(e['pc'],e['irq'])
                consumers[key][site]+=1
                examples.setdefault((key,site),dict(value=e['v'],expected=s['value'],event=e['i']))
                mismatches[key,site]+=int(e['v']!=s['stored'])
        return [dict(offset=key[0],phase=key[1],select=key[2],channel=key[3],producer_event=key[4],
                     sites=[dict(pc=pc,irq=irq,count=n,mismatches=mismatches[key,(pc,irq)],**examples[key,(pc,irq)]) for (pc,irq),n in sorted(sites.items())])
                for key,sites in sorted(consumers.items())]

    def summary(self):
        seq,stores=self.scan()
        return dict(instructions=self.n,first_pc=self.first_pc,last_pc=self.last_pc,
            entry_count=self.pcs[self.lay['entry']],scan_entry_count=self.pcs[self.lay['start']],
            instruction_sha256=self.instruction_digest.hexdigest(),bus_sha256=self.bus_digest.hexdigest(),
            bus_events=self.event_count,ram_read_count=sum(self.ram_reads.values()),ram_write_count=sum(self.ram_writes.values()),
            ram_read_offsets=len(self.ram_reads),ram_write_offsets=len(self.ram_writes),
            sequences=seq,stores=stores,consumers=self.consumers(stores),fault_calls=self.fault_calls,
            watched_events=self.events)


def state_plus(cpu,entry):
    x=state(cpu,entry)
    x.update(adc_sel=getattr(cpu,'adc_sel',None),isr_log=cpu.isr_log,oc_log=cpu.oc_log,
        events=cpu.events,pit_next=cpu.pit_next,tic=cpu.tic,oc_pins=cpu.oc_pins,
        ei=cpu.ei,cam_err_events=cpu.cam_err_events,pa_t=cpu.pa_t,tcnt_prev=cpu.tcnt_prev)
    return x


def boot(cpu,lay):
    require(cpu.boot(MAX_CLK)==lay['entry'],'wrong entry after Reset')
    return cpu.steps,cpu.clk


def natural_run(cpu,lay,profile,observe):
    before_steps,before_clk=boot(cpu,lay)
    t=Trace(cpu,lay,profile) if observe else None
    def run():
        # Let the unchanged scheduler execute or accept the first event.
        cpu.run(before_clk+1)
        require(cpu.run(before_clk+MAX_CLK,stop_pc=lay['entry']),'first MainLoop did not return')
    if t:
        with t.observe():
            run()
        summary=t.summary()
    else:
        run()
        summary=None
    return dict(state=state_plus(cpu,lay['entry']),elapsed_steps=cpu.steps-before_steps,
                elapsed_clocks=cpu.clk-before_clk,trace=summary)


def check_scan(trace,lay,profile):
    seq,stores=trace['sequences'],trace['stores']
    direct=[s for s in stores if s['phase']==0x30]
    mux=[s for s in stores if s['phase']==0x20]
    expected_direct=[(ch,off) for ch,offs in sorted(lay['direct'].items()) for off in offs]
    expected_mux=[]
    if len(seq)==2:
        expected_mux=[(ch,off) for (ch,sel),off in profile.raw_mux if sel==seq[1]['select']]
    return {
        'first_adc_control_and_direct_selection':bool(seq and seq[0]['control']==0x30 and seq[0]['select']==0),
        'eight_direct_result_reads':bool(seq and [r['channel'] for r in seq[0]['reads']]==list(range(8))),
        'direct_destinations_match_own_decode':[(s['channel'],s['offset']) for s in direct]==expected_direct,
        'mux_control_and_selector_shape':len(seq) in (1,2) and (len(seq)==1 or seq[1]['control']==0x20 and len(expected_mux)==2),
        'mux_destinations_match_own_table':[(s['channel'],s['offset']) for s in mux]==expected_mux,
        'mux_result_reads_match_table':len(seq)==1 or [r['channel'] for r in seq[1]['reads']]==[ch for ch,_ in expected_mux],
        'observed_adc_bytes_equal_ram_store_values':all(s['read_value']==s['value']==s['stored'] for s in stores),
    }


def architectural(x):
    return {k:v for k,v in x.items() if k!='faults'}


def run_natural(image,pn,lay,profile):
    a=natural_run(new_profile_session(defaults(image),pn),lay,profile,True)
    b=natural_run(new_profile_session(defaults(image),pn),lay,profile,False)
    t=a['trace']
    checks=check_scan(t,lay,profile)
    pos=RAM_BASE+lay['counter']
    counter_reads=[e for e in t['watched_events'] if e['op']=='R' and e['a'] in (pos,pos+1) and e['pc'] is not None and lay['start']<=e['pc']<lay['end'] and not e['irq']]
    observed=(counter_reads[0]['v']<<8|counter_reads[1]['v']) if len(counter_reads)==2 and counter_reads[0]['a']==pos and counter_reads[1]['a']==pos+1 else None
    mask=lay['masks'][observed&7] if observed is not None else None
    checks.update({
        'natural_counter_to_own_selector':observed is not None and len(t['sequences'])==(2 if mask else 1) and (not mask or t['sequences'][1]['select']==mask&7),
        'exact_first_iteration_boundary': t['first_pc']==lay['entry'] and t['entry_count']==1 and a['state']['pc']==lay['entry'],
        'scan_called_once':t['scan_entry_count']==1,
        'instruction_accounting':t['instructions']==a['elapsed_steps']>0,
        'bounded_model_clock':0<a['elapsed_clocks']<=MAX_CLK,
        'no_active_irq_at_return':a['state']['isr_stack_depth']==0,
        'no_crank_cam_edges':a['state']['edges']==0,
        'tracing_does_not_change_end_state':a['state']==b['state'] and a['elapsed_steps']==b['elapsed_steps'] and a['elapsed_clocks']==b['elapsed_clocks'],
        'all_fault_calls_own_aligned_rows':all(c['valid_row'] for c in t['fault_calls']),
        'consumer_read_value_matches_latest_adc_producer':all(s['mismatches']==0 for c in t['consumers'] for s in c['sites'])
    })
    res=dict(candidate=a,untraced=b,executions=2,observed_counter=observed,mask=mask)
    if pn in BASES:
        z=natural_run(legacy(image,pn),lay,profile,True)
        res['legacy']=z
        res['executions']+=1
        checks.update({
            'legacy_architectural_state_equal':architectural(a['state'])==architectural(z['state']),
            'legacy_raw_instruction_bus_trace_equal':all(t[k]==z['trace'][k] for k in ('instruction_sha256','bus_sha256','fault_calls','stores','consumers')),
            'legacy_fault_labels_equal_or_854_known_extension':a['state']['faults']==z['state']['faults'] or
                 (pn=='05269854' and list(a['state']['faults'].values())==list(z['state']['faults'].values()))
        })
    res.update(checks=checks,passed=sum(checks.values()),total=len(checks),status='PASS' if all(checks.values()) else 'FAIL')
    return res


def run_selector(image,pn,lay,profile,index):
    cpu=new_profile_session(defaults(image),pn)
    start_steps,start_clk=boot(cpu,lay)
    pos=RAM_BASE+lay['counter']
    natural=int.from_bytes(cpu.mem[pos:pos+2],'big')
    forced=(natural&~7)|index
    cpu.mem[pos:pos+2]=forced.to_bytes(2,'big')
    # Distinct per-channel marker values, input override after Reset only.
    cpu.adc_in.update(dict(zip(ADC_DIRECT,MARKERS)))
    mask=lay['masks'][index]
    selected=mask&7 if mask else None
    if selected is not None:
        for ch in (1,2):
            name=dict(profile.adc_mux)[ch,selected]
            cpu.adc_in[name]=0xA0+ch
    t=Trace(cpu,lay,profile)
    with t.observe():
        reached=cpu.run(start_clk+MAX_CLK,stop_pc=lay['next_pc'])
    tr=t.summary()
    checks=check_scan(tr,lay,profile)
    # Exact counter instruction reads two bytes. Confirm intervention observed (not just assigned).
    reads=[e for e in tr['watched_events'] if e['op']=='R' and e['a'] in (pos,pos+1) and e['pc'] is not None and lay['start']<=e['pc']<lay['end']]
    checks.update({
        'actual_counter_read_matches_seed':len(reads)==2 and reads[0]['a']==pos and reads[1]['a']==pos+1 and (reads[0]['v']<<8|reads[1]['v'])==forced,
        'returns_from_first_adc_call':reached and ((cpu.pk<<16)|cpu.pc)==lay['next_pc'] and tr['first_pc']==lay['entry'] and tr['scan_entry_count']==1,
        'one_direct_and_expected_mux_conversion':len(tr['sequences'])==(1 if selected is None else 2) and (selected is None or tr['sequences'][1]['select']==selected),
        'direct_marker_values':all(s['value']==MARKERS[s['channel']] for s in tr['stores'] if s['phase']==0x30),
        'mux_marker_values':all(s['value']==0xA0+s['channel'] for s in tr['stores'] if s['phase']==0x20),
        'all_scan_stores_visible_at_return':all(cpu.mem[RAM_BASE+off]==val for off,val in {s['offset']:s['value'] for s in tr['stores']}.items()),
        'bounded_steps_and_clock':0<cpu.clk-start_clk<=MAX_CLK and cpu.steps-start_steps==tr['instructions']>0,
        'no_active_irq_at_return':not cpu.isr_stack
    })
    return dict(index=index,original_counter=natural,forced_counter=forced,mask=mask,expected_selector=selected,
        trace=tr,steps=cpu.steps-start_steps,clocks=cpu.clk-start_clk,checks=checks,passed=sum(checks.values()),total=len(checks),
        status='PASS' if all(checks.values()) else 'FAIL')


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--rom-dir',type=Path,action='append',default=[])
    ap.add_argument('--owner-search',action='store_true')
    ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args()
    report=dict(scope='CPU16 exact-ROM first natural MainLoop iteration and separately controlled first ADC call',
        fsys=FSYS,max_model_clocks=MAX_CLK,profiles={},historical_native_coverage=417,additive_coverage=0,runtime_profiles_qualified=0)
    full={}
    try:
        report['core_blobs']={p:git_blob((ROOT/p).read_bytes()) for p in CORE_PINS}
        require(report['core_blobs']==CORE_PINS,'core blob mismatch')
        specs=catalogue()
        found,stats=find_images(args.rom_dir+(owner_roots() if args.owner_search else []),specs)
        report['search']=stats
        for pn in EXPECTED:
            if pn not in found:
                report['profiles'][pn]={'status':'BLOCKED_EXACT_ROM_MISSING'}
                continue
            image,origin=found[pn]
            try:
                p=load_profile(image,pn)
                lay=layout(image,pn,specs[pn],p)
                natural=run_natural(image,pn,lay,p)
                selectors=[run_selector(image,pn,lay,p,idx) for idx in range(8)]
                expected_pairs={(ch,sel,off) for (ch,sel),off in p.raw_mux}
                covered={(s['channel'],s['select'],s['offset']) for r in selectors for s in r['trace']['stores'] if s['phase']==0x20}
                matrix_check=covered==expected_pairs
                full[pn]=dict(natural=natural,selectors=selectors)
                # Exact trace data lives in separate JSON member, summary remains compact.
                for kind in ('candidate','legacy'):
                    if kind in natural:
                        x=natural[kind]
                        tr=x['trace']
                        x['trace']={k:v for k,v in tr.items() if k!='watched_events'}
                        full[pn][kind+'_watched_events']=tr['watched_events']
                for r in selectors:
                    full[pn]['selector_'+str(r['index'])+'_watched_events']=r['trace'].pop('watched_events')
                report['profiles'][pn]=dict(provenance=origin,sha256=p.digest,layout=lay,
                    natural=natural,selectors=selectors,matrix_check=matrix_check,
                    covered_mux_pairs=len(covered),expected_mux_pairs=len(expected_pairs),
                    passed=natural['passed']+sum(r['passed'] for r in selectors)+int(matrix_check),
                    total=natural['total']+sum(r['total'] for r in selectors)+1,
                    executions=natural['executions']+len(selectors),
                    status='PASS' if natural['status']=='PASS' and all(r['status']=='PASS' for r in selectors) and matrix_check else 'FAIL')
                print(pn,report['profiles'][pn]['status'],report['profiles'][pn]['passed'],report['profiles'][pn]['total'],
                    'natural steps=',natural['candidate']['elapsed_steps'],'ADC stores=',len(natural['candidate']['trace']['stores']),'mux pairs=',len(covered),flush=True)
            except Exception as exc:
                import traceback
                report['profiles'][pn]=dict(status='FAIL',error=f'{type(exc).__name__}: {exc}',traceback=traceback.format_exc())
                print(pn,'FAIL',exc,flush=True)
        results=list(report['profiles'].values())
        report['passed_checks']=sum(r.get('passed',0) for r in results)
        report['total_checks']=sum(r.get('total',0) for r in results)
        report['completed_execution_instances']=sum(r.get('executions',0) for r in results)
        report['status']='FAIL' if any(r['status']=='FAIL' for r in results) else ('PASS' if all(r['status']=='PASS' for r in results) else 'PARTIAL')
    except Exception as exc:
        report.update(status='FAIL',error=f'{type(exc).__name__}: {exc}')
    report['python']=sys.version
    for path in ('tools/qualification/group03_profile_loader.py','tools/qualification/group03_rom_catalogue.json',
                 'tools/qualification/run_group03_profile_loader.py','tools/qualification/run_group03_profile_reset_entry.py',
                 'tools/qualification/run_group03_profile_mainloop.py'):
        report.setdefault('artifact_sha256',{})[path]=sha256((ROOT/path).read_bytes())
    args.out.mkdir(parents=True,exist_ok=True)
    stamp=datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%fZ')
    target=args.out/f'GROUP03_PROFILE_MAINLOOP_{stamp}.zip'
    raw=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode()
    # Avoid duplicate structures: ordered watched events only in raw trace member.
    traces=(json.dumps({pn:{k:v for k,v in data.items() if k.endswith('_watched_events')} for pn,data in full.items()},
                       separators=(',',':'),sort_keys=True)+'\n').encode()
    with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED) as z:
        z.writestr('result.json',raw)
        z.writestr('watched_events.json',traces)
        z.writestr('SHA256SUMS.txt',sha256(raw)+'  result.json\n'+sha256(traces)+'  watched_events.json\n')
    print(f"{report['status']} {report.get('passed_checks')}/{report.get('total_checks')} executions={report.get('completed_execution_instances')}")
    print(f'{target}  SHA256={sha256(target.read_bytes())}')
    return {'PASS':0,'FAIL':1,'PARTIAL':2}[report['status']]


if __name__=='__main__':
    raise SystemExit(main())
