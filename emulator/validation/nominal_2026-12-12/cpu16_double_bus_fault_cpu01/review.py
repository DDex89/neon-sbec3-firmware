"""Documentary review without importing CPU or runner."""
import json, hashlib
from pathlib import Path
from collections import Counter
from itertools import product
r=json.loads(Path('report/native.json').read_text());counts=Counter();totals=Counter();pairs={};domain=set()
def ck(ok,k):
    if not ok:raise AssertionError(k)
    counts[k]+=1
def sha(m):return hashlib.sha256(m).hexdigest()
for row in r['cases']:
    b,ip,name=row['bdm'],row['ip'],row['case'];key=(row['cpu'],b,ip,name);ck(key not in domain,'unique');domain.add(key)
    mem=bytearray(1<<20)
    for addr,code in [(0x1fffa,'274c274c'),(0x3000,'274c274c2777'),(10,'3000'),(0,'0a92100020003456'),(0x21000,'274c274c')]:mem[addr:addr+len(bytes.fromhex(code))]=bytes.fromhex(code)
    prev=row['initial'];trace=[];reads=set();writes=set();stack=[];retired=accepted=0;phase='normal';pending=False;epoch=0;cause=None
    ck(prev['memory']==sha(mem),'initial_memory');ck((prev['pc'],prev['sp'],prev['ccr'])==(0x1fffa,0x90000,0x1101|ip<<5),'initial_regs')
    for ev in row['events']:
        k=ev['event'];s=ev['state'];totals[k]+=1
        ck(s['trace'][:len(trace)]==trace,'prefix');delta=s['trace'][len(trace):]
        for op,a,w in delta:
            if op=='write':mem[a:a+2]=w.to_bytes(2,'big');writes.update((a,a+1))
            elif op=='read':ck(w==int.from_bytes(mem[a:a+2],'big'),'read_word');reads.update((a,a+1))
            else:ck((op,a,w)==('read_fault',10,None),'fault_observation')
        trace=s['trace'];ck(s['memory']==sha(mem),'memory');ck(s['reads']==sorted(reads) and s['writes']==sorted(writes),'footprint')
        if k=='reset_ready':
            epoch=1;phase='reset_first';ck(delta==[['read',0,0xa92],['read',2,0x1000],['read',4,0x2000],['read',6,0x3456]],'reset_reads');ck((s['pc'],s['sp'],s['ccr'])==(0x21000,0x92000,0x91e2),'reset_projection')
        elif k=='completed_with_berr':
            ck(phase=='normal' and not pending and not delta,'ordinary_observation');pending=True;retired+=1;ck(s['pc']==(prev['pc']+2)&0xfffff and s['sp']==prev['sp'],'ordinary_step')
        elif k=='frame':
            ck(phase=='normal' and pending,'acceptance');pending=False;phase='berr_first';accepted+=1
            pc,sp,ccr=prev['pc'],prev['sp'],prev['ccr'];raw=(pc+6)&0xfffff;stack.append((pc,sp,ccr));ck(delta==[['write',sp,raw&65535],['write',sp-2,(ccr&0xfff0)|(raw>>16)]],'frame');ck((s['pc'],s['sp'],s['ccr'])==(pc&65535,sp-4,ccr&0xfff0),'frame_projection')
        elif k=='vector':ck(phase=='berr_first' and delta==[['read',10,0x3000]] and s['pc']==0x3000,'vector')
        elif k=='first_clean':
            ck(phase in ('berr_first','reset_first') and not delta,'first_clean_gate');phase='normal';retired+=1;ck(s['pc']==prev['pc']+2,'first_step')
        elif k=='completed_clean':
            ck(phase=='normal' and not pending,'clean_gate');retired+=1
            if delta:
                pc,sp,ccr=stack.pop();raw=(pc+6)&0xfffff;ck(delta==[['read',sp-2,(ccr&0xfff0)|(raw>>16)],['read',sp,raw&65535]] and (s['pc'],s['sp'],s['ccr'])==(pc,sp,ccr),'rti')
            else:ck(s['pc']==prev['pc']+2,'clean_step')
        elif k=='terminal':
            ck(phase in ('berr_first','reset_first'),'terminal_gate');cause=phase;phase='BDM' if b else 'HALT';ck(s['suspended']==phase and delta==([['read_fault',10,None]] if name=='vector_fault' else []),'terminal_projection')
        elif k=='reject':ck(s==prev,'rejection')
        else:raise AssertionError(k)
        ck(s['logic']==dict(epoch=epoch,bdm=b,phase=phase,pending=pending,completed=retired,accepted=accepted,cause=cause),'logic');ck(s['steps']==retired,'retirement');ck(s['registers'][:4]==row['initial']['registers'][:4],'registers');prev=s
    ck(row['final']==prev,'final');ck(phase==('BDM' if b else 'HALT') if name in ('vector_fault','pre_first','reset_pre_first') else phase=='normal' and not stack,'outcome')
    p=(b,ip,name);v={k:x for k,x in row.items() if k!='cpu'}
    if p in pairs:ck(v==pairs[p],'pair')
    else:pairs[p]=v
expected={(c,b,i,n) for c,b,i,n in product(('CPU','RawFrameCPU'),(False,True),range(8),('vector_fault','pre_first','return','second_exception'))}|{(c,b,7,n) for c,b,n in product(('CPU','RawFrameCPU'),(False,True),('reset_pre_first','reset_then_berr'))}
ck(domain==expected,'domain');ck(all(r['totals'][k]==v for k,v in totals.items()) and sum(totals.values())==944,'totals');ck(len(pairs)==68,'pair_count')
result=dict(status='PASS',nativeSha256=sha(Path('report/native.json').read_bytes()),checks=dict(counts),assertions=sum(counts.values()),events=sum(totals.values()))
Path('report/review.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
