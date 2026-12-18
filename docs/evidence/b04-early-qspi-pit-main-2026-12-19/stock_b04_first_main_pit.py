#!/usr/bin/env python3
"""Scoped first-main loop experiment using explicit accepted PIT IRQs.
Usage: python script stock_repo g05_extract ROM
RawFrameCPU opt-in. Synthetic logical instruction-boundary schedule, not timing/
arbitration model. No RAM or counter forcing. Interrupts only after first Main.
"""
import collections,json,sys
from stock_b04_early_qspi import EXTRA,Early,ROMS,repo,RAM_BASE,pc,sha,decode,emit
from cpu16frames import RawFrameCPU
class IRQBoot(Early,RawFrameCPU):
    def __init__(self,*args,ccf):
        super().__init__(*args);self.ccf=ccf;self.adc_commands=0;self.ccf_reads=0
    def wb(self,a,v):
        super().wb(a,v)
        if a==0xff70d:self.adc_commands+=1
    def rb(self,a):
        if a==0xff70f and self.ccf and self.adc_commands:
            self.ccf_reads+=1
            return super().rb(a)|1
        return super().rb(a)
assert IRQBoot.op_JSR is RawFrameCPU.op_JSR
def context(c):
    return [pc(c),c.ccr(),c.d,c.e,c.reg20('X'),c.reg20('Y'),c.reg20('Z'),(c.sk<<16)|c.sp,c.k()]
def run(name,cold,period,ccf=True):
    family,h,reset,mark,entry,a,b,flag,cursor,busy,lock,main=ROMS[name]
    wait,startup,startup_rts,base,wait_main=EXTRA[name]
    image=(repo/'build'/f'{name}.bin').read_bytes()
    assert len(image)==262144 and sha(image)==h
    c=IRQBoot(image,wait,entry,-1,0,ccf=ccf)
    c.ram_word(6,int(cold));c.jump(reset)
    for _ in range(150000):
        p=pc(c)
        if p==entry:c.early=False
        if p==main:break
        c.step(p)
    else:raise AssertionError('boot limit')
    assert (c.sk,c.sp)==(15,0x8ffe)
    assert c.ram_word(6)==(0x4ab6 if cold else 0x4ab5)
    boot_steps=c.steps
    # PICR & PITR configured natively by firmware; no mutation of these registers.
    picr=c.rw(0xffa22);pitr=c.rw(0xffa24)
    level=(picr>>8)&7;vec=picr&255;handler=int.from_bytes(image[vec*2:vec*2+2],'big')
    assert (level,vec,pitr)==(3,0x38,7)
    assert handler in (0x827a,0x8344)
    assert c.ram_byte(0xc42)==0
    before=c.ram_byte(0xc41);wait_visits=0;tick=period or 0;events=[];pending=False;active=None
    recent=collections.deque(maxlen=16);hits=collections.Counter();out=None
    for _ in range(150000 if period else 18000):
        p=pc(c);rel=c.steps-boot_steps;recent.append(p);hits[p]+=1
        if p==main and rel>0:
            assert active is None and c.ram_byte(0xc42)==0 and (c.sk,c.sp)==(15,0x8ffe)
            out='MAIN_RETURN';break
        if p==wait_main:wait_visits+=1
        if period and rel>=tick:
            pending=True
            tick+=period*((rel-tick)//period+1)
        if pending and active is None and (c.ccr()>>5)&7 < level:
            saved=context(c)
            active={'before':saved,'step':rel,'pit_before':c.ram_byte(0xc41),'loop_before':c.ram_byte(0xc42)}
            c.enter_accepted_irq(handler,level);pending=False
            assert pc(c)==handler
            continue
        ins=decode(c.mem,p)
        try:c.step(p)
        except Exception as e:
            out='INTERPRETER_BLOCK';error=f'{type(e).__name__}: {e}';break
        if active is not None and ins and ins.mn=='RTI':
            active['after']=context(c);active['return_step']=c.steps-boot_steps
            active['pit_after']=c.ram_byte(0xc41);active['loop_after']=c.ram_byte(0xc42)
            assert active['after']==active['before'],active
            # O2 heater sample can suppress counters; check no arbitrary jumps.
            assert (active['pit_after']-active['pit_before'])%256==(active['loop_after']-active['loop_before'])%256 in (0,1)
            events.append(active);active=None
    else:out='BOUND_WAIT' if wait_visits else 'BOUND_OTHER'
    assert c.mem[:len(image)]==image
    return dict(rom=name,family=family,mode='cold' if cold else 'warm',period=period,ccf=ccf,adc_commands=c.adc_commands,ccf_reads=c.ccf_reads,status=out,
                boot_steps=boot_steps,main_steps=c.steps-boot_steps,endpoint=pc(c),wait_pc=wait_main,
                wait_visits=wait_visits,picr=picr,pitr=pitr,vector=vec,handler=handler,level=level,
                initial_pit=before,final_pit=c.ram_byte(0xc41),final_loop=c.ram_byte(0xc42),
                pending=pending,in_irq=active is not None,irq_events=events,stack=[c.sk,c.sp],
                recent=list(recent),hot_pcs=hits.most_common(6),error=locals().get('error'))
if __name__=='__main__':
    for cold in (False,True):
        for period in (None,256,1024,4096):
            emit(**run(sys.argv[3],cold,period,ccf=(len(sys.argv)<5 or sys.argv[4]!='control')))
