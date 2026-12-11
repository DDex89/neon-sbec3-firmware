"""Offline continuous E2 prefix: original ROM, one CPU, no EEPROM call or hardware.
Selected synthetic initial state and shadow replies; no production ECU access.
"""
from collections import Counter
from hashlib import sha1, sha256
from pathlib import Path
import argparse, json, sys
from cpu16 import decode
from cpu16sim import CPU
import b04_e2_qspi_shadow as q
import b04_e2_adc_equipment as adc
import b04_e2_batt_conversion as batt

B, END = q.B, q.END
PINS = dict(q.PINS, **{
    'b04_e2_qspi_shadow.py':'275b870d678b5796f1b1e6a9bd1f5ef98328e82a',
    'b04_e2_adc_equipment.py':'43e50bf03f771bf32d33f89e1f7b57679ec23854',
    'b04_e2_batt_conversion.py':'f63ceed1f9cab53398b9d7794e732e3c9871052f'})
AR = {adc.PF, adc.PC, adc.CMD, adc.STAT, adc.DATA}
AW = {adc.PF, adc.PC, adc.CMD}

def check(ok, detail):
    if not ok:
        raise AssertionError(detail)

class Bench(q.Bench):
    def rb(self, a):
        a &= 0xfffff
        if self.stage == 'qspi':
            return super().rb(a)
        check(a < self.rom_size or B <= a < END or self.stage == 'adc' and a in AR, ('read guard',self.stage,hex(a)))
        if a in AR:
            if a == adc.STAT:
                check(self.pending,'ADC poll without request')
                self.adc_polls += 1
                self.mem[a] = 0x80 if self.adc_polls > self.adc_delay else 0
            elif a == adc.DATA:
                check(self.pending and self.mem[adc.STAT] & 128,'ADC result before completion')
                self.mem[a] = self.sample
                self.pending = False
            self.adc_reads.append(a)
        return CPU.rb(self,a)

    def wb(self, a, v):
        a &= 0xfffff
        if self.stage == 'qspi':
            return super().wb(a,v)
        check(B <= a < END or self.stage == 'adc' and a in AW, ('write guard',self.stage,hex(a)))
        if a in AW:
            self.adc_writes.append((a,v&255))
            if a == adc.CMD:
                check(v&255 == 32 and not self.pending, 'ADC request')
                self.pending = True
        return CPU.wb(self,a,v)

    def checkpoint(self, end, exp, r):
        check((self.pk<<16)|self.pc == end, ('end PC', self.stage))
        check(self.mem[B:END-32] == exp[:-32], (self.stage,'RAM',[(hex(i),a,b) for i,(a,b) in enumerate(zip(self.mem[B:END-32],exp[:-32])) if a!=b][:16]))
        check(self.mem[:len(r)] == r, 'FLASH changed')
        check(self.sp==0x8ffe and self.sk==15 and self.ccr()&0xe0==0xe0 and self.reg20('Z')==B, ('register invariant',self.stage))
        return sha256(bytes(self.mem[B:END])+b''.join(x.to_bytes(4,'big') for x in [self.d,self.e,self.reg20('X'),self.reg20('Y'),self.reg20('Z'),self.sp,self.k(),self.ccr(),end,self.steps])).hexdigest()

    def advance(self, stage, end, exp, r):
        self.stage=stage
        calls=Counter(); delay_args=[]; initial=self.steps
        while (p:=(self.pk<<16)|self.pc)!=end:
            check(self.steps-initial<4096 and p<self.rom_size, ('budget/PC',stage,hex(p)))
            self.active_pc=p;calls[p]+=1
            if stage=='qspi':
                if p==self.wait:self.phase+=1
                if p==0xc4a4:delay_args.append(self.e)
            self.step(p)
        return calls,delay_args,self.steps-initial,self.checkpoint(end,exp,r)


def run(n,r):
    g=n=='05032017AA'; f=n=='05293190AC';off=2*int(g)
    points=[0xd6b6,0xd6e4,0xd710,0xd74a,0xd796,0xd816,0xd852] if g else [0xd67c,0xd6a6,0xd6d2,0xd70c,0xd758,0xd7d8,0xd814]
    gate=0xd6ba if g else points[0]; sub=0x38224 if g else 0x3821c; inner=0xc4ce if g else 0xc4e8
    table=0x7047 if g else 0x7043; switch_table=0x7305 if g else 0x735b; wait=0x3829a if g else 0x38292
    check(decode(r,gate).target()==points[1] and not r[0x330]&16, 'stock acquisition gate')
    check(r[table:table+4]==bytes.fromhex('605090a0'),'stock selected rows')
    if g:
        check(decode(r,points[0]).target()==0x2c67a and not r[0x330]&4,'G call/curve')
        check(r[0x7065:0x707b]==bytes([10,128]+[v for pt in batt.PTS for v in pt]),'G table')
    check(decode(r,points[2]+46).target()==sub and decode(r,points[3]+12).target()==wait and decode(r,points[3]+24).target()==wait,'call anchors')
    check(r[0x32d]&0x28==(0 if g else 0x20),'stock switch selector')
    check(decode(r,points[5]).mn=='JSR' and decode(r,points[6]).mn=='LDD','boundaries')
    print('BOUNDARIES',n,','.join(f'{p:05x}' for p in points),flush=True)
    c=Bench(r); total=Counter()
    for k,seed in enumerate((0,85,170,255)):
        for m,marker in enumerate((0,0xffff,0x4ab4,0x4ab6)):
            for i,x in enumerate((0,47,128,255)):
                # Only this setup modifies the initial RAM and register state.
                c.reset_regs();c.mem[B:END]=bytes([seed])*4096;c.reads.clear();c.writes.clear()
                c.stage='setup';c.adc_reads=[];c.adc_writes=[];c.io_reads=[];c.io_writes=[]
                c.pending=False;c.adc_polls=0;c.phase=-1;c.polls=[0,0];c.wait=wait;c.poll_pc=wait+14
                c.adc_delay=(0,1,3,7)[(k+i)%4];c.delays=((0,1),(1,3),(7,1),(15,7))[(m+i)%4];c.sample=x
                flags=(0x00,0x80,0xc0,0xff)[(k+m+i)%4];cam=(0,49,50,255)[(k+i)%4];index=(m+i)%4
                pf=(x+seed)&255;pc=(255-x)^seed;clock=64 if (k+i)%2 else 0
                reply=((255-seed)<<8)|(index*17+i)
                c.ram_word(6,marker);c.ram_byte(0xa,flags);c.ram_byte(0x3f if g else 0x3e,cam);c.ram_byte(0x55 if g else 0x54,index)
                if g:c.ram_byte(0xa5e,(x+17*m)&255)
                for a in AR|q.R:c.mem[a]=seed
                c.mem[adc.PF]=pf;c.mem[adc.PC]=pc;c.mem[q.SYN]=clock;c.mem[q.RX:q.RX+2]=reply.to_bytes(2,'big')
                c.d=(seed<<8)|x
                exp=bytearray(c.mem[B:END]);c.jump(points[0]);hashes=[];steps=[]
                def go(stage,j):
                    a,b,s,h=c.advance(stage,points[j],exp,r);hashes.append(h);steps.append(s);return a,b

                # 1. G-specific arithmetic and unchanged stock gate.
                d0=c.d
                if g:
                    y=batt.interp((x+17*m)&255);word=0xd55+(y*65536)//461
                    exp[0xc5d]=y;exp[0xae2:0xae4]=word.to_bytes(2,'big')
                calls,_=go('conversion',1)
                check(calls[gate]==1 and calls[0x2c67a]==int(g) and c.d==d0,'conversion return')
                if g:check(c.e==word and calls[0xc08e]==1,'conversion value')

                # 2. ADC producer. Its RAM and port update must survive later stages.
                exp[0x476 if g else 0x470]=x
                calls,_=go('adc',2)
                check(c.adc_polls==c.adc_delay+1 and not c.pending,'ADC completed')
                check(c.adc_reads==[adc.PF]+[adc.STAT]*c.adc_polls+[adc.DATA,adc.PC],'ADC reads')
                pc_after=(pc&239)|8
                check(c.adc_writes==[(adc.PF,(pf&31)|64),(adc.CMD,32),(adc.PC,pc_after)],'ADC writes')

                # 3. State publication and collected word, consumed directly by QSPI.
                fallback=marker not in (0x4ab4,0x4ab6) and flags&0xc0==0x80
                if fallback:exp[0xc39]|=0x84
                v=255 if marker==0x4ab4 or fallback else 231
                exp[0x943+off]=v;exp[0x944+off]=255;exp[0x942+off]=255
                first=(v&0xfd) if g else (v&0x5d)|2;second=0x9f if g else 0xbe
                expected_word=(first<<8)|second
                for a in (0x93a+off,0x93e+off):exp[a:a+2]=expected_word.to_bytes(2,'big')
                calls,_=go('switch',3)
                check(calls[sub]==1 and calls[inner]==2 and c.d==expected_word, 'switch producer word')
                check(c.mem[adc.PC]==pc_after, 'ADC port provenance')

                # 4. QSPI shadow sequence; no re-seeding of D, port, RAM or other registers.
                exp[(0x93e if g else 0x93c):(0x940 if g else 0x93e)]=reply.to_bytes(2,'big')
                ew=[(q.SC2,0),(q.SC2+1,0),(q.TX,first),(q.TX+1,second),(q.PC,pc_after&~32),(q.PC,pc_after|32),(q.WD,85),(q.WD,170)]
                for _ in range(2):ew.extend([(q.STAT,seed&127),(q.SC1,seed|128),(q.STAT,seed&127)])
                ew.extend([(q.IN,r[table+index]),(q.IN+1,0),(q.CTL,0xf0),(q.CTL+1,0),(q.CTL,0),(q.CTL+1,0)])
                calls,da=go('qspi',4)
                check(c.phase==1 and c.polls==[v+1 for v in c.delays] and calls[wait]==2 and da==[30,80],'QSPI counts')
                check(c.io_writes==ew,('QSPI writes',c.io_writes,ew))
                er=[q.SC2,q.SC2+1,q.PC,q.SYN,q.PC]+[q.STAT,q.SC1]+[q.STAT]*(c.delays[0]+2)+[q.STAT,q.SC1]+[q.STAT]*(c.delays[1]+2)+[q.RX,q.RX+1,q.CTL,q.CTL+1]
                check([a for a,v in c.io_reads]==er,'QSPI reads')

                # 5. RAM initialization from same state.
                exp[0xa]=(flags+64)&255
                for a,mask in [(0xa7c if g else 0xa78,3),(0xc32,16),(0xc30,16),(0xc21,0xb0),(0x407 if g else 0x400,0xa0),(0xa4b if g else 0xa47,4),(0xa4f if g else 0xa4a,4)]:exp[a]|=mask
                for a,val in [(0x79d,127),(0x409 if g else 0x402,128),(0xa64 if g else 0xa5f,128),(0x813,19),(0x7c5,255),(0x7dd,255),(0x935 if g else 0x934,255),(0x936 if g else 0x935,255)]:exp[a]=val
                for a in ([0xac2,0xac0,0xadc,0xab0,0xab2,0xab6,0xab8] if g else [0xabe,0xabc,0xad8,0xaac,0xaae,0xab2,0xab4]):exp[a:a+2]=b'\xff\xff'
                a=0xaa2 if g else 0xa9e;exp[a:a+2]=b'\x0f\xff'
                if cam>=50:exp[0xc36]|=1
                a=0x280c if g else 0x2067 if f else 0x1fdb;exp[0x863]=r[a]
                go('ram',5)

                # 6. Original equipment classification; stop before EEPROM setup/call.
                a=0x56 if g else 0x55
                opts=[(0x330,0x10,0,1),(0x32f,8,1,0x20),(0x331,8,0,4),(0x335,8,0,2),(0x333,1,1,0x10),(0x333,0x10,1,0x40),(0x335,4,1,0x80),(0x333,0x80,1,8),(0x32e,4,1,4),(0x32e,0x20,0,0x20)]
                for addr,mask,d,val in opts:
                    if addr==0x331 and f and r[0x337]&1:continue
                    if r[addr]&mask:exp[a+d]|=val
                cal=r[0x316];exp[a+4]=(cal+4 if cal>=5 and r[0x32e]&128 else cal)&255
                fl=exp[a];trans=4 if fl&32 else 2 if r[0x32e]&64 else 3 if fl&16 else 1
                exp[a+3]=trans
                if r[0x33e]&2:exp[a]|=8
                calls,_=go('equipment',6)
                check(calls[decode(r,points[5]).target()]==1,'EquipmentInit call')
                check(c.steps==sum(steps) and len(hashes)==6,'continuous retired/checkpoints')
                total.update(cases=1,steps=c.steps,checkpoints=6,joins=5,adc_polls=c.adc_polls,qspi_polls=sum(c.polls))
                print('PASS',n,k,m,i,'steps',','.join(map(str,steps)),'total',c.steps,'polls',c.adc_polls,*c.polls,'state',','.join(hashes),flush=True)
    return total


def main():
    ap=argparse.ArgumentParser();ap.add_argument('rom_dir',type=Path);args=ap.parse_args()
    print('Python',sys.version.split()[0],flush=True);print('MODE continuous prefix; shadow registers only; stop before EEPROM',flush=True)
    for n,h in PINS.items():
        b=Path(__file__).with_name(n).read_bytes();actual=sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();check(actual==h,('PIN',n,actual));print('PIN',n,h,flush=True)
    reverse={h:n for n,h in q.ROMS.items()};images={}
    for p in sorted(args.rom_dir.glob('*.bin')):
        b=p.read_bytes();h=sha256(b).hexdigest()
        if h in reverse:
            n=reverse[h];check(len(b)==262144 and n not in images,('ROM duplicate/size',n));images[n]=b;print('SHA256',n,h,flush=True)
    check(set(images)==set(q.ROMS),'missing exact original ROM');total=Counter()
    for n,r in sorted(images.items()):
        t=run(n,r);total.update(t);print('ROM TOTAL',n,json.dumps(dict(t),sort_keys=True),flush=True)
    print('TOTAL',json.dumps(dict(total),sort_keys=True),flush=True);print('EXIT=0',flush=True)

if __name__=='__main__':main()
