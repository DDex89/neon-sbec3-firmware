#!/usr/bin/env python3
"""Independent read-only ADC09 archive audit; no model execution."""
import argparse, ast, collections, csv, hashlib, io, json, statistics, zipfile
from pathlib import Path

def check(cond, msg):
    if not cond: raise ValueError(msg)
def sha(b): return hashlib.sha256(b).hexdigest()
def audit(path, prior):
    raw=path.read_bytes()
    check(sha(raw)=='869eda4a4100865a8284e10d7c42fac61f02c9285e58753e424649b69d846731','original identity')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        check(z.testzip() is None,'CRC')
        names=z.namelist(); check(len(names)==len(set(names))==7,'members')
        manifest={}
        for line in z.read('SHA256SUMS.txt').decode().splitlines():
            digest,name=line.split(None,1); check(name not in manifest,'duplicate manifest'); manifest[name]=digest
        check(set(manifest)==set(names)-{'SHA256SUMS.txt'},'manifest coverage')
        for name,digest in manifest.items(): check(sha(z.read(name))==digest,'hash '+name)
        runner=z.read('runner.py'); ast.parse(runner)
        check(sha(runner)=='0989202cd5ee452be2736f11251cbdb18cdc84a2a3898c4676468dcf61294eff','runner pin')
        summary=json.loads(z.read('summary.json')); data=json.loads(z.read('adc09_events.json')); rows=data['rows']; trace=list(csv.DictReader(io.StringIO(z.read('trace.csv').decode())))
        counter=collections.Counter; counts=counter(); active=counter(); layouts=counter(); reads_by_channel=counter(); no_ready_by_pc=counter(); commands=counter(); reads=counter(); query_values=collections.defaultdict(set); ages=[]; legacy=[]
        command_id=0; command_clock=None; mux=0; ready=None; live=0; clock=-1
        for i,r in enumerate(rows):
            check(r['seq']==i and r['clock']>=clock,'chronology'); clock=r['clock']; event=r['event']; counts[event]+=1; active[event,r['active']]+=1
            check(all(r[k] is None for k in ('acquisition_id','acquisition_clock','completion_clock')),'invented acquisition')
            if event=='MUX_PORT_WRITE':
                check(r['addr']==0xffa41,'mux address'); live=r['value']&7
            elif event=='ADC_COMMAND_WRITE':
                check(r['addr']==0xff70d,'command address'); command_id+=1; command_clock=clock; mux=live; ready=None; commands[r['value']]+=1
            check(r['command_id']==(command_id or None) and r['command_clock']==command_clock,'command association')
            check(r['selected_mux']==mux and r['port_mux']==live,'mux association')
            if event=='ADC_STATUS_READ':
                check((r['addr'],r['value']) in [(0xff70e,128),(0xff70f,255)],'status byte')
                if r['addr']==0xff70e: ready=clock
            elif event=='ADC_RESULT_READ':
                addr=r['addr']; check(0xff710<=addr<0xff740 and len(r['queries'])==1,'result layout/query count')
                q=r['queries'][0]; ch=(addr-0xff710)//2%8; check(q['channel']==ch and q['clock']==clock and 0<=q['value']<=255,'query association')
                meaningful=bool(addr&1) if addr<0xff720 else not bool(addr&1)
                check(r['value']==(q['value'] if meaningful else 0),'returned byte'); layouts['right_low' if addr<0xff720 and meaningful else 'other']+=1
                check(r['prior_ready_status_clock']==ready,'ready association'); check(command_id>0,'precommand read')
                reads[command_id]+=1; ages.append(clock-command_clock); reads_by_channel[ch,ready is not None]+=1; query_values[command_id,ch,mux].add(q['value'])
                if ready is None: no_ready_by_pc[hex(r['pc'])]+=1
                if ch==3: legacy.append((clock,r['pc'],q['value']))
            else: check(event in ('MUX_PORT_WRITE','ADC_COMMAND_WRITE'),'unknown event')
        ref=[(int(r['clock']),int(r['pc']),int(r['observed_value'])) for r in trace if r['event']=='ADC_RESULT_QUERY']; check(legacy==ref,'channel3 legacy')
        check(dict(counts)==data['counts']==summary['adc09']['counts'],'event counts')
        check(sum(reads.values())==data['valid_result_reads']==summary['adc09']['valid_result_reads'],'result count')
        check(sum(no_ready_by_pc.values())==data['reads_without_prior_ready_status'],'no ready count')
        check(summary['status']=='NATIVE_ADC_COMMAND_READ_OBSERVATION_PASS' and summary['run_ok'] and summary['newNativeExecutions']==1,'owner result')
        check(not summary['cam_errors'] and not summary['division_overflows'],'fixture errors')
        with zipfile.ZipFile(prior) as p:
            check(p.testzip() is None,'prior CRC'); compare={n:z.read(n)==p.read(n) for n in ('trace.csv','vbat06_observations.json')}; check(all(compare.values()),'prior bytes differ')
        return {'status':'INDEPENDENT_COMMAND_READ_PASS','archive_sha256':sha(raw),'members_crc':len(names),'manifest_matches':len(manifest),'event_rows':len(rows),'counts':dict(counts),'active_counts':{k:{str(a):v for (e,a),v in active.items() if e==k} for k in counts},'command_values':dict(commands),'commands_with_observed_reads':len(reads),'commands_without_observed_reads':command_id-len(reads),'reads_per_command_histogram':dict(sorted(counter(reads.values()).items())),'result_layouts':dict(layouts),'channel_ready_counts':{str(ch):{'ready':reads_by_channel[ch,True],'no_ready':reads_by_channel[ch,False]} for ch in range(8)},'no_ready_by_pc':dict(no_ready_by_pc),'command_to_read_model_clocks':[min(ages),statistics.median(ages),max(ages)],'changing_query_groups':sum(len(v)>1 for v in query_values.values()),'channel3_legacy_matches':len(legacy),'prior_byte_identity':compare,'conversion_identity':'UNMODELED','completion_clock':'UNMODELED','new_reviewer_native_executions':0,'additive_global_coverage':0}
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('archive',type=Path); p.add_argument('--prior',required=True,type=Path); a=p.parse_args(); print(json.dumps(audit(a.archive,a.prior),indent=2))
