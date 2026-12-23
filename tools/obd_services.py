#!/usr/bin/env python3
"""Which OBD-II services each image answers (read-only survey, owner request 2026-12-21).

From the generated sources (src/<PN>/bank*.asm) and the images tools/build.py rebuilds from them
(build/<PN>.bin): the request dispatch after the ISO 9141
header check ($68 $6A, source $F0 or above) or in ObdRequest, the mode 1 and mode 2 PID jump tables
(a PID whose entry jumps straight to the "not supported" exit, or only tests its support bit and then
exits anyway, counts as not implemented), the PID
support bytes the image advertises for PID $00 (calibration), the mode 6 TID list and its support
bytes, and the mode 5 TIDs. Writes docs/en/obd-services-by-family.md and the RU copy.

usage: tools/obd_services.py [--check]
"""
import glob,json,os,re,sys
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
IMAGES=['04887050','05293013AC','05269854','05007038','05293190AC','05269833AH','05269833AI','05032017AA']
SHORT={'04887050':'A','05293013AC':'B','05269854':'854','05007038':'C','05293190AC':'ref','05269833AH':'AH','05269833AI':'AI','05032017AA':'017AA'}
def load(pn):
    L=[]
    for f in sorted(glob.glob(os.path.join(ROOT,'src',pn,'bank*.asm'))): L+=open(f).read().split('\n')
    ins=[];lab={}
    for l in L:
        m=re.match(r'^([A-Za-z_]\w*):$',l)
        if m: lab[m.group(1)]=len(ins); continue
        c=l.split(';')[0].strip()
        if c: ins.append(c)
    return ins,lab
def dispatch(ins,lab):
    starts=[k for k,x in enumerate(ins) if x.startswith('CPD     #$686A')]+([lab['ObdRequest']] if 'ObdRequest' in lab else [])
    for i in sorted({j for s in starts for j in range(s,s+40)}):
        if ins[i].startswith('CMPA    #$01') and re.match(r'L?BEQ',ins[i+1]) and ins[i+2].startswith('CMPA    #$02'):
            modes={}; j=i
            while ins[j].startswith('CMPA    #$') and re.match(r'L?BEQ',ins[j+1]):
                modes[int(ins[j].split('$')[1],16)]=ins[j+1].split()[1]; j+=2
            if re.match(r'(L?BRA|JMP)\b',ins[j]): default=ins[j].split()[1]
            else: default=[l for l,v in lab.items() if v==j and l.startswith('L')][0]
            return modes,default
    raise SystemExit('no OBD dispatch')
def table(ins,lab,start,default):
    lim=None
    for k in range(start,start+60):
        if ins[k].startswith('CMPB    #$'): lim=int(ins[k].split('$')[1],16)
        m=re.match(r'JMP\s+\$([0-9A-F]+),X',ins[k])
        if m:
            name='JumpTable_%05X'%int(m.group(1),16); t=lab[name]; ents=[]
            for e in range(lim//4):
                tgt=ins[t+e].split()[1]; tg=lab.get(tgt)
                stub=(tg is not None and ins[tg].startswith('BRCLR') and ins[tg].split(',')[-1]==default
                      and re.match(r'(JMP|L?BRA)\s+'+re.escape(default)+'$',ins[tg+1]))   # tests the support bit, then always exits
                ents.append(not (tgt==default or (tg is not None and ins[tg]==f'JMP     {default}') or stub))
            return name,ents
    return None
def scalars(pn):
    def lj(p): return json.load(open(p)) if os.path.exists(p) else {}
    ts=[lj(os.path.join(ROOT,'annotations','tables.json'))] if pn=='05293190AC' else [lj(os.path.join(ROOT,'annotations','ports',pn,'tables.json')),lj(os.path.join(ROOT,'annotations','hand',pn,'tables.json'))]
    m={}
    for t in ts:
        for k,v in t.get('scalars',{}).items(): m[v['name']]=int(k,16)
    return m
def bitmap(ins,lab,pn,rom,target):
    nm=scalars(pn); ops=[]
    for k in range(lab[target],lab[target]+12):
        mm=re.match(r'LDA[AB]\s+>?(\$[0-9A-F]{4}|[A-Z]\w+)$',ins[k])
        if mm: ops.append(mm.group(1))
        if len(ops)==4: break
    adr=[int(o[1:],16) if o.startswith('$') else nm.get(o) for o in ops]
    return bytes(rom[a] for a in adr) if len(adr)==4 and None not in adr else None
def ids(base,bm): return [base+1+i*8+j for i,b in enumerate(bm) for j in range(8) if b&(0x80>>j)]
def tidlist(ins,lab,tname):
    k=lab[tname]-1; raw=[]
    while k>=0 and ins[k].startswith('dc.b'):
        raw=[int(x,16) for x in re.findall(r'\$([0-9A-F]{2})',ins[k])]+raw; k-=1
    pairs=[(raw[i],raw[i+1]) for i in range(len(raw)%2,len(raw),2)]
    for s in range(len(pairs)):
        if pairs[s]==(0,0) and all(pairs[s+j][1]==4*j for j in range(len(pairs)-s)): return pairs[s:]
    return []
def survey(pn):
    ins,lab=load(pn); rom=open(os.path.join(ROOT,'build',pn+'.bin'),'rb').read(); modes,default=dispatch(ins,lab)   # build/: tools/build.py output, byte-identical to the stock ROM
    S={'modes':sorted(modes),'kline':any(x.startswith('CPD     #$686A') for x in ins),'pci':'PciObdReceive' in lab}
    for md in (1,2):
        name,ents=table(ins,lab,lab[modes[md]],default); first=ins[lab[name]].split()[1]
        bm=bitmap(ins,lab,pn,rom,first)
        S[f'm{md}_impl']=[i for i,v in enumerate(ents) if v and i]; S[f'm{md}_adv']=ids(0,bm) if bm else None
    if 6 in modes:
        r=table(ins,lab,lab[modes[6]],default)
        if r:
            tl=tidlist(ins,lab,r[0]); S['m6_code']=[a for a,_ in tl if a%0x20]
            bm=b''
            for tid in (0,0x20,0x40,0x60):
                ix=[i for i,(a,_) in enumerate(tl) if a==tid]
                bm+=bitmap(ins,lab,pn,rom,ins[lab[r[0]]+ix[0]].split()[1]) if ix else b'\0'*4
        else:
            txt='\n'.join(ins); m=re.search(r'CMPB    #\$60\nLBHI    \w+\nLSRB\nLSRB\nLDX     #\$([0-9A-F]{4})',txt)
            base=0x30000+int(m.group(1),16); ptrs=[(rom[base+2*i]<<8)|rom[base+2*i+1] for i in range(16)]
            bm=bytes(rom[p] for p in ptrs); S['m6_code']=None
        S['m6_adv']=[x for i in range(4) for x in ids(i*0x20,bm[i*4:i*4+4]) if x%0x20]
    S['pid1c']=pid1c(pn,ins,lab,default,modes,rom); S['o2']=sensors(pn,ins,lab,default,modes,rom)
    H=pid_handlers(pn,ins,lab,default,modes)
    for pid,names in PIDDATA.items():   # the data each unadvertised PID handler sends (checked)
        if pid in S['m1_impl']: assert all(any(n in x for x in ins[H[pid]:H[pid]+4]) for n in names),(pn,hex(pid))
    if pn in O2REC: S['hidden']=hidden_check(pn,ins,lab,default,modes,rom)
    if pn=='05293013AC': S['m6b']=m6_b(pn,ins,lab,default,modes,rom)
    if 5 in modes:
        t=lab[modes[5]]; body='\n'.join(ins[t:t+100])
        S['m5']=sorted({int(x,16) for x in re.findall(r'CMPB    #\$([0-9A-F]{2})',body) if int(x,16)>0x60})
    return S
def equates(pn):
    m={}
    for l in open(os.path.join(ROOT,'src',pn,'00_equates.asm')):
        r=re.match(r'^(\w+)\s+equ\s+\$([0-9A-F]{4})\b',l)
        if r: m[int(r.group(2),16)]=r.group(1)
    return m
def pid_handlers(pn,ins,lab,default,modes):
    name,_=table(ins,lab,lab[modes[1]],default); t=lab[name]
    return {p:lab[ins[t+p].split()[1]] for p in range(0x21)}
def pid1c(pn,ins,lab,default,modes,rom):
    """What PID $1C answers: (value, how) from the handler code."""
    k=pid_handlers(pn,ins,lab,default,modes)[0x1C]; c=ins[k:k+8]; nm=scalars(pn)
    if c[0]=='LDAA    #$05' and re.match(r'LDAB\s+\$0300$',c[1]) and c[2]=='CMPB    #$05':
        return (0x05 if rom[0x300]==5 else 0x01),'byte $0300 = $%02X ($05 would answer $05)'%rom[0x300]
    if c[0].startswith('BRCLR') and c[1]=='LDAA    #$01':
        return 0x01,'constant; answers only when ObdPidSupport4 bit 4 is set'
    if c[0] in ('TPD','LDAB    #$03') and c[2].startswith('LDX     #$') and 'ObdStandardIndex' in c[3]:
        tb=(0x10000 if c[0]=='TPD' else 0x30000)+int(c[2].split('$')[1],16); ix=rom[nm['ObdStandardIndex']]
        return rom[tb+(ix if ix<16 else 0)],'table at $%05X, ObdStandardIndex = %d'%(tb,ix)
    return None,'?'
# Records of the bank 2 tests, checked against the ROM: (record, word offset, expected status/result names)
O2REC={'05293013AC':(0x1ADA8,0x1ADE4),'05007038':(0x1765A,0x17694)}
HTR={'05293013AC':0x1A0D6,'05007038':0x17BF8}
ROWS={'05293013AC':(0x1F006,0x1F5D0),'05007038':(0x1EE60,0x1FAE8)}
PIDDATA={0x08:['ShortTermTrim2'],0x09:['O2AdaptValue2'],0x15:['O2DownBank1Raw'],0x18:['O2UpBank2Raw','ShortTermTrim2'],
         0x19:['O2DownBank2Raw'],0x20:['CLRD']}
HIDDEN=[(0x22,0x21,'cat2'),(0x35,0x15,'cat2'),(0x31,0x11,'o2r2'),(0x33,0x13,'o2r2'),
        (0x39,0x19,'htr1'),(0x3B,0x1B,'htr1'),(0x3A,0x1A,'htr3'),(0x3C,0x1C,'htr3')]
def rows_on(pn,rom):
    """128 KiB monitor rows enabled by calibration (the rule of tools/obd_enablement.py)."""
    pri,opt=ROWS[pn]; w=lambda a:(rom[a]<<8)|rom[a+1]; out=[]
    for i in range(13):
        m=rom[w(opt+4*i)]&rom[opt+4*i+3]
        out.append(bool(m) and (pri not in (0x1F000,0x1F006) or m==rom[opt+4*i+3]))
    return out
def hidden_check(pn,ins,lab,default,modes,rom):
    """Verify what each unadvertised TID is on B/C; return {tid: monitor runs}."""
    eq=equates(pn); w=lambda a:(rom[a]<<8)|rom[a+1]; q=lambda a:[eq.get(w(a+2*i)) for i in range(4)]
    S=lambda t:'ObdTid%02XStatus'%t; R=lambda t:'ObdTid%02XResult'%t
    b1,b2=O2REC[pn]
    assert q(b1+0x0E)==[R(0x13),S(0x13),R(0x11),S(0x11)] and q(b2+0x0E)==[R(0x33),S(0x33),R(0x31),S(0x31)],(pn,'O2 records')
    for i,(x,y) in enumerate(((0x19,0x1B),(0x39,0x3B),(0x1A,0x1C),(0x3A,0x3C))):
        r=HTR[pn]+0x2A*i
        assert q(r+0x10)==[R(x),S(x),R(y),S(y)] and rom[r+0x22]==0x80>>i,(pn,"heater record",i)
    if pn=='05007038':
        for r,(x,y) in ((0x170DE,(0x21,0x15)),(0x17128,(0x22,0x35))):
            assert [eq.get(w(r+0x1C)),eq.get(w(r+0x1E)),eq.get(w(r+0x26)),eq.get(w(r+0x28))]==[R(x),R(y),S(x),S(y)],(pn,'cat record')
    else:
        b=ins[lab['CatMonitorBank2']:lab['CatMonitorBank2']+260]; a=ins[lab['CatMonitorBank1']:lab['CatMonitorBank2']]
        assert all(any(x=='STAA    >%s,Z'%R(t) for x in b) and not any(R(t) in x for x in a) for t in (0x22,0x35)),(pn,'cat bank 2')
    name,_=table(ins,lab,lab[modes[6]],default); tl=dict(tidlist(ins,lab,name)); t0=lab[name]
    for tid,_,_ in HIDDEN:
        h=lab[ins[t0+tl[tid]//4].split()[1]]
        assert ins[h]=='BRCLR   >%s,Z,#$80,%s'%(S(tid),default),(pn,hex(tid),ins[h])
    on=rows_on(pn,rom)
    hb=rom[0x031E] if pn=='05293013AC' else rom[0x0336]&rom[0x0329]
    run={'cat2':on[1],'o2r2':on[3],'htr1':bool(hb&0x40),'htr3':bool(hb&0x10)}
    return {tid:run[k] for tid,_,k in HIDDEN}
def sensors(pn,ins,lab,default,modes,rom):
    k=pid_handlers(pn,ins,lab,default,modes)[0x13]; o=re.match(r'LDAA\s+>?(\$[0-9A-F]{4}|\w+)$',ins[k]).group(1)
    v=rom[int(o[1:],16) if o.startswith('$') else scalars(pn)[o]]
    return v,[('B%dS%d'%(1+j//4,1+j%4)) for j in range(8) if v&(1<<j)]
# What each mode 6 answer of B is (checked 2026-12-23): TID -> (test, value, limits in the order the handler loads them)
M6B=[(0x11,('O2 response, upstream sensor bank 1','отклик O2, верхний датчик банка 1'),
           ('switches of the sensor across the lean/rich levels around its trim, summed over the test windows (low byte)',
            'переключения датчика через бедный/богатый уровни около его коррекции, сумма за окна теста (младший байт)'),['ObdTid11Limit']),
     (0x13,('O2 response, upstream sensor bank 1','отклик O2, верхний датчик банка 1'),
           ('fast steps of the sensor (sample-to-sample change above the step threshold), summed over the test windows (low byte)',
            'быстрые скачки датчика (изменение между отсчётами больше порога), сумма за окна теста (младший байт)'),['ObdTid13Limit']),
     (0x15,('catalyst bank 1: test validity','катализатор банка 1: годность теста'),
           ('upstream O2 switches counted during the test (low byte of CatMonUpSwitches1)','переключения верхнего O2 за тест (младший байт CatMonUpSwitches1)'),
           ['CatMonUpSwitchesMin']),
     (0x19,('O2 heater, bank 1 sensor 1','нагреватель O2, банк 1 датчик 1'),
           ('samples whose voltage fell during the heater test (O2HtrFallCount1); $FF if the count limit was not reached',
            'отсчёты с падением напряжения во время теста нагревателя (O2HtrFallCount1); $FF, если счёт не набран'),['O2HtrFallCountMax1']),
     (0x1A,('O2 heater, bank 1 sensor 2','нагреватель O2, банк 1 датчик 2'),
           ('as $19 for sensor 2 (O2HtrFallCount3); the limit sent is O2HtrFallCountMax1, the monitor uses O2HtrFallCountMax3 (equal in stock)',
            'как $19 для датчика 2 (O2HtrFallCount3); отправляется предел O2HtrFallCountMax1, монитор берёт O2HtrFallCountMax3 (в стоке равны)'),['O2HtrFallCountMax1']),
     (0x1B,('O2 heater, bank 1 sensor 1','нагреватель O2, банк 1 датчик 1'),
           ('fall of the sensor sample below its stage-3 value (the heater test drop); $FF once the fall count was reached',
            'падение отсчёта датчика ниже значения этапа 3 (провал теста нагревателя); $FF, если набран счёт падений'),['O2HtrDropDone1']),
     (0x1C,('O2 heater, bank 1 sensor 2','нагреватель O2, банк 1 датчик 2'),
           ('as $1B for sensor 2','как $1B для датчика 2'),['O2HtrDropDone3']),
     (0x21,('catalyst bank 1','катализатор банка 1'),
           ('switch ratio, 256 x downstream / upstream O2 switches (CatMonRatio1; $FF when downstream >= upstream)',
            'отношение переключений, 256 x нижний / верхний O2 (CatMonRatio1; $FF, если нижних не меньше верхних)'),['ObdTid21Limit','ObdTid21LimitAlt']),
     (0x41,('EGR flow (two answers)','поток EGR (два ответа)'),
           ('change of the averaged short-term trim between EGR on and off (EgrMonTrimDelta); first answer against the minimum, second against the maximum',
            'изменение усреднённой краткосрочной коррекции между EGR вкл. и выкл. (EgrMonTrimDelta); первый ответ — к минимуму, второй — к максимуму'),
           ['EgrMonDeltaMin','EgrMonResultMax']),
     (0x51,('EVAP purge flow at idle: IAC','поток продувки на ХХ: IAC'),
           ('drop of the IAC position from the test start (PurgeTestIacStart - IacPosition); $FF if not seen',
            'падение положения IAC от начала теста (PurgeTestIacStart - IacPosition); $FF, если не замечено'),['PurgeFlowIacDrop','PurgeFlowIacDropAlt']),
     (0x52,('EVAP purge flow at idle: fuel trim','поток продувки на ХХ: коррекция'),
           ('drop of the filtered short-term trim from the test start (bank 1; bank 2 with Options031E bit 6); $FF if not seen',
            'падение отфильтрованной краткосрочной коррекции от начала теста (банк 1; банк 2 при Options031E бит 6); $FF, если не замечено'),
           ['PurgeTestTrimDrop','PurgeTestTrimDropAlt']),
     (0x53,('EVAP purge flow at idle: rpm','поток продувки на ХХ: обороты'),
           ('rise of the EngineRpm high byte over the test start, sent in the high byte ($FF00 if not seen)',
            'рост старшего байта EngineRpm от начала теста, в старшем байте ($FF00, если не замечен)'),['PurgeTestRpmRise','PurgeTestRpmRiseAlt']),
     (0x61,('leak detection pump','насос обнаружения утечек'),
           ('averaged pump stroke time (LdpStrokeTimeAvg); shorter strokes mean a leak','усреднённое время хода насоса (LdpStrokeTimeAvg); короче — значит течь'),
           ['LdpSmallLeakStrokeTime','LdpLargeLeakStrokeTime'])]
def m6_b(pn,ins,lab,default,modes,rom):
    """Limits each B mode 6 handler loads (checked against M6B) with their stock values and CID."""
    name,_=table(ins,lab,lab[modes[6]],default); tl=dict(tidlist(ins,lab,name)); t0=lab[name]; nm=scalars(pn)
    starts=sorted({lab[ins[t0+o//4].split()[1]] for _,o in tl.items()})
    out={}
    for tid,_,_,lims in M6B:
        h=lab[ins[t0+tl[tid]//4].split()[1]]; end=min([x for x in starts if x>h]+[h+40])
        code=ins[h:end]; got=[]
        for x in code:
            m=re.match(r'LD[ABD]\w*\s+>(\w+)$',x)
            if m and m.group(1) in nm and m.group(1) not in got: got.append(m.group(1))
        assert got==lims,(hex(tid),got,lims)
        cid=[x for x in code if re.match(r'LDAA\s+#\$(80|00)$',x)]
        flip=any(re.match(r'BRCLR\s+>ObdTid%02XStatus,Z,#\$40,'%tid,x) for x in code)
        out[tid]=([(n,rom[nm[n]] if n not in ('ObdTid11Limit','ObdTid13Limit') else (rom[nm[n]]<<8)|rom[nm[n]+1]) for n in lims],
                  cid[0].split('$')[1] if cid else '?',flip)
    return out
def fmt(l): return ', '.join('$%02X'%x for x in l) if l else '—'
def build():
    D={pn:survey(pn) for pn in IMAGES}
    out={}
    for lang in ('en','ru'):
        en=lang=='en'; T=[]
        T+= ["# OBD-II services by image (2026-12-23)" if en else "# Сервисы OBD-II по образам (23.12.2026)","",
             ("Generated by `tools/obd_services.py` from the sources and ROMs (read-only survey, owner request 2026-12-21). "
              "A PID or TID counts as implemented when its jump-table entry neither goes straight to the \"not supported\" exit nor only tests its support bit and exits anyway; "
              "advertised means set in the support bytes the image sends for PID/TID $00, $20, $40, $60 (calibration). "
              "The monitors themselves: [obd-monitors-by-family.md](obd-monitors-by-family.md); which codes block them: "
              "[obd-pcode-blocking.md](obd-pcode-blocking.md).") if en else
             ("Сгенерировано `tools/obd_services.py` из исходников и ROM (обзор только для чтения, запрос владельца 21.12.2026). "
              "PID или TID считается реализованным, если его элемент таблицы переходов не ведёт сразу на выход «не поддерживается» и не только проверяет бит поддержки, чтобы всё равно выйти; "
              "заявленным — если он выставлен в байтах поддержки, которые образ отдаёт на PID/TID $00, $20, $40, $60 (калибровка). "
              "Сами мониторы: [obd-monitors-by-family.md](obd-monitors-by-family.md); какие коды их блокируют: "
              "[obd-pcode-blocking.md](obd-pcode-blocking.md)."),""]
        T+=["## Modes and buses" if en else "## Режимы и шины",""]
        T+=["| Image | Modes | ISO 9141 (K-line, SCI) | J1850 PCI |" if en else "| Образ | Режимы | ISO 9141 (K-line, SCI) | J1850 PCI |","|---|---|---|---|"]
        for pn in IMAGES:
            S=D[pn]; T.append(f"| {SHORT[pn]} {pn} | {', '.join(str(m) for m in S['modes'])} | {('yes' if S['kline'] else 'no') if en else ('да' if S['kline'] else 'нет')} | {('yes' if S['pci'] else 'no') if en else ('да' if S['pci'] else 'нет')} |")
        T+=["",("No image answers mode 8 or mode 9 (vehicle information: VIN, calibration ID, CVN). A and 05269854 answer mode 5 "
                "and have no mode 6 or 7; all the others answer modes 6 and 7 and have no mode 5.") if en else
               ("Ни один образ не отвечает на режимы 8 и 9 (информация об автомобиле: VIN, номер калибровки, CVN). A и 05269854 "
                "отвечают на режим 5 и не имеют режимов 6 и 7; все остальные отвечают на режимы 6 и 7 и не имеют режима 5."),""]
        for md,title_en,title_ru in ((1,'Mode 1 (current data)','Режим 1 (текущие данные)'),(2,'Mode 2 (freeze frame)','Режим 2 (стоп-кадр)')):
            T+=[f"## {title_en if en else title_ru}",""]
            T+=["| Image | Advertised PIDs | Implemented but not advertised |" if en else "| Образ | Заявленные PID | Реализованы, но не заявлены |","|---|---|---|"]
            for pn in IMAGES:
                S=D[pn]; adv=S[f'm{md}_adv'] or []; impl=S[f'm{md}_impl']
                extra=[x for x in impl if x not in adv]
                T.append(f"| {SHORT[pn]} | {fmt(adv)} | {fmt(extra)} |")
            T.append("")
        O2=sorted({(D[pn]['o2'][0],tuple(D[pn]['o2'][1])) for pn in IMAGES})
        T+=["## What the unadvertised PIDs are (checked 2026-12-23)" if en else "## Что такое незаявленные PID (проверено 23.12.2026)",""]
        T+=["| PID | Meaning (SAE J1979) | What the handler sends |" if en else "| PID | Смысл (SAE J1979) | Что отдаёт обработчик |","|---|---|---|"]
        for pid,m_en,m_ru,data in ((0x08,'short-term fuel trim, bank 2','краткосрочная коррекция топлива, банк 2','ShortTermTrim2'),
                                   (0x09,'long-term fuel trim, bank 2','долгосрочная коррекция топлива, банк 2','O2AdaptValue2'),
                                   (0x15,'O2 sensor bank 1 sensor 2 (only 05032017AA leaves it out)','датчик O2 банк 1 датчик 2 (не заявлен только на 05032017AA)','O2DownBank1Raw'),
                                   (0x18,'O2 sensor bank 2 sensor 1','датчик O2 банк 2 датчик 1','O2UpBank2Raw, ShortTermTrim2'),
                                   (0x19,'O2 sensor bank 2 sensor 2','датчик O2 банк 2 датчик 2','O2DownBank2Raw'),
                                   (0x1C,'OBD requirements the vehicle meets','каким требованиям OBD отвечает автомобиль','see below' if en else 'см. ниже'),
                                   (0x20,'supported PIDs $21-$40','поддерживаемые PID $21-$40','an empty map (no PID above $20 exists)' if en else 'пустую карту (PID выше $20 нет)')):
            T.append(f"| ${pid:02X} | {m_en if en else m_ru} | {data} |")
        T+=["",("PID $13 (O2 sensors present, calibration byte ObdO2SensorsPresent) answers "+
                "; ".join(f"${v:02X} ({', '.join(l)}) on "+', '.join(SHORT[pn] for pn in IMAGES if D[pn]['o2'][0]==v) for v,l in O2)+
                ". No image has a second bank, so PIDs $08, $09, $18 and $19 would describe sensors and trims that are not fitted; "
                "PID $20 would only announce an empty range. On A and 05269854 the entries for PIDs $12 (secondary air), $16, $17, $1A "
                "and $1B test their support bit and then answer \"not supported\" anyway.") if en else
               ("PID $13 (наличие датчиков O2, калибровочный байт ObdO2SensorsPresent) отвечает "+
                "; ".join(f"${v:02X} ({', '.join(l)}) на "+', '.join(SHORT[pn] for pn in IMAGES if D[pn]['o2'][0]==v) for v,l in O2)+
                ". Второго банка нет ни в одном образе, поэтому PID $08, $09, $18 и $19 описывали бы неустановленные датчики и коррекции; "
                "PID $20 объявил бы только пустой диапазон. На A и 05269854 элементы PID $12 (вторичный воздух), $16, $17, $1A и $1B "
                "проверяют бит поддержки и всё равно отвечают «не поддерживается»."),""]
        T+=["PID $1C per image:" if en else "PID $1C по образам:","",
            "| Image | Advertised | Answer | How the handler gets it |" if en else "| Образ | Заявлен | Ответ | Откуда обработчик его берёт |","|---|---|---|---|"]
        STD={1:'$01 OBD-II (CARB)',2:'$02 OBD (EPA)',5:'$05 not OBD compliant' if en else '$05 не соответствует OBD'}
        for pn in IMAGES:
            v,how=D[pn]['pid1c']; adv=0x1C in (D[pn]['m1_adv'] or [])
            if not en: how=how.replace('constant; answers only when ObdPidSupport4 bit 4 is set','константа; отвечает, только когда выставлен бит 4 ObdPidSupport4').replace('byte','байт').replace('would answer','дал бы ответ').replace('table at','таблица по адресу')
            T.append(f"| {SHORT[pn]} | {('yes' if adv else 'no') if en else ('да' if adv else 'нет')} | {STD.get(v,'?')} | {how} |")
        T+=["",("On A and 05269854 the support bit is also the only gate of the handler: setting bit 4 of ObdPidSupport4 both "
                "advertises PID $1C and makes it answer. 05269854 (export calibration) holds $05 in byte $0300, the value for which "
                "B's code answers $05 (not OBD compliant); its A-base handler answers $01 regardless.") if en else
               ("На A и 05269854 бит поддержки — единственное условие обработчика: бит 4 в ObdPidSupport4 одновременно заявляет PID $1C "
                "и включает ответ. В 05269854 (экспортная калибровка) байт $0300 равен $05 — при этом значении код B отвечает $05 "
                "(не соответствует OBD); обработчик базы A отвечает $01 независимо от него."),""]
        T+=["## Mode 5 (O2 sensor tests), A and 05269854" if en else "## Режим 5 (тесты датчиков O2), A и 05269854",""]
        for pn in IMAGES:
            if 'm5' in D[pn]: T.append(f"- {SHORT[pn]}: TID {fmt(D[pn]['m5'])}" + (" (manufacturer tests O2Tid70/71 per O2 sensor in the sensor mask at $0337; the standard TIDs $01-$0A are not answered)" if en else " (тесты производителя O2Tid70/71 на каждый датчик O2 из маски датчиков по $0337; стандартные TID $01-$0A не обслуживаются)"))
        T+=["","## Mode 6 (on-board monitoring test results)" if en else "## Режим 6 (результаты тестов бортовой диагностики)",""]
        T+=["| Image | Advertised TIDs | TIDs handled in code |" if en else "| Образ | Заявленные TID | TID, обрабатываемые в коде |","|---|---|---|"]
        for pn in IMAGES:
            S=D[pn]
            if 'm6_adv' not in S: continue
            code=S['m6_code']
            T.append(f"| {SHORT[pn]} | {fmt(S['m6_adv'])} | {fmt(code) if code is not None else ('lookup table of TID records plus $21, $22, $41, $53 handled directly' if en else 'таблица записей TID плюс $21, $22, $41, $53 напрямую')} |")
        T+=["",("05032017AA advertises no TID (its monitor lists are empty as well).") if en else
               ("05032017AA не заявляет ни одного TID (его списки мониторов тоже пустые)."),""]
        T+=["### What the unadvertised TIDs on B and C are (checked 2026-12-23)" if en else "### Что такое незаявленные TID на B и C (проверено 23.12.2026)",""]
        TEST={'cat2':('catalyst monitor, bank 2 (P0432)','монитор катализатора, банк 2 (P0432)'),
              'o2r2':('O2 response test, upstream sensor of bank 2 (P0153)','тест отклика O2, верхний датчик банка 2 (P0153)'),
              'htr1':('O2 heater test, bank 2 sensor 1 (P0155)','тест нагревателя O2, банк 2 датчик 1 (P0155)'),
              'htr3':('O2 heater test, bank 2 sensor 2 (P0161)','тест нагревателя O2, банк 2 датчик 2 (P0161)')}
        T+=["| TID | Test | Bank 1 twin (advertised) | Monitor runs on B | Monitor runs on C |" if en else
            "| TID | Тест | Двойник банка 1 (заявлен) | Монитор работает на B | Монитор работает на C |","|---|---|---|---|---|"]
        yn=lambda x:('yes' if x else 'no') if en else ('да' if x else 'нет')
        for tid,twin,k in HIDDEN:
            T.append(f"| ${tid:02X} | {TEST[k][0 if en else 1]} | ${twin:02X} | {yn(D['05293013AC']['hidden'][tid])} | {yn(D['05007038']['hidden'][tid])} |")
        T+=["",("Evidence (asserted by this tool against the ROM): the O2 response records (B $1ADA8/$1ADE4, C $1765A/$17694), the four "
                "heater records (B $1A0D6, C $17BF8, 42 bytes each, masks $80/$40/$20/$10) and the catalyst bank 2 code (B "
                "CatMonitorBank2, C record $17128) write exactly these status/result bytes, and each TID handler answers only when bit 7 "
                "of its ObdTidNNStatus is set. On B and C the catalyst bank 2 and O2 response 2 monitor rows are off, and the bank 2 heater "
                "tests are off (B Options031E bits 6 and 4, C Options0336/Options0329 bits 6 and 4: sensors not fitted). So these TIDs "
                "answer \"not supported\" even when asked; advertising them would list tests for sensors these single-bank engines do not "
                "have. They are the bank 2 copies of the advertised tests, kept for engines with two banks.") if en else
               ("Доказательства (этот инструмент проверяет их по ROM): записи теста отклика O2 (B $1ADA8/$1ADE4, C $1765A/$17694), четыре "
                "записи нагревателей (B $1A0D6, C $17BF8, по 42 байта, маски $80/$40/$20/$10) и код катализатора банка 2 (B "
                "CatMonitorBank2, C запись $17128) пишут ровно эти байты статуса и результата, а обработчик каждого TID отвечает, только "
                "если выставлен бит 7 его ObdTidNNStatus. На B и C строки мониторов катализатора банка 2 и отклика O2 2 выключены, тесты "
                "нагревателей банка 2 тоже (B Options031E биты 6 и 4, C Options0336/Options0329 биты 6 и 4: датчики не установлены). "
                "Поэтому на запрос эти TID отвечают «не поддерживается»; заявить их — значит объявить тесты датчиков, которых у этих "
                "однорядных двигателей нет. Это копии заявленных тестов для банка 2, оставленные для двигателей с двумя банками."),""]
        T+=["### What each mode 6 answer of B means (checked 2026-12-23)" if en else "### Что значит каждый ответ режима 6 на B (проверено 23.12.2026)","",
            ("Each answer is TID, CID, a 16-bit value and a 16-bit limit, raw (no scaling in the frame). CID $80 marks a minimum limit "
             "(pass when the value is at or above it), $00 a maximum. Values are counts or differences of the ECU's own bytes; the "
             "limits are the calibration constants named here (stock values of 05293013AC).") if en else
            ("Каждый ответ — TID, CID, 16-битное значение и 16-битный предел, без масштабирования. CID $80 — предел-минимум (норма, если "
             "значение не меньше), $00 — максимум. Значения — счётчики или разности байтов самого ЭБУ; пределы — названные здесь "
             "калибровочные константы (стоковые значения 05293013AC)."),"",
            "| TID | Test | Value | Limit (stock) | CID |" if en else "| TID | Тест | Значение | Предел (сток) | CID |","|---|---|---|---|---|"]
        for tid,test,val,_ in M6B:
            lims,cid,flip=D['05293013AC']['m6b'][tid]
            ls='; '.join(f"{n} {v}" for n,v in lims)
            c=f"${cid}"+((" ($00 when status bit 6 is set)" if en else " ($00 при бите 6 статуса)") if flip else "")
            if tid==0x41: c="$80, then $00"
            T.append(f"| ${tid:02X} | {test[0 if en else 1]} | {val[0 if en else 1]} | {ls} | {c} |")
        T+=["",("The second limit of $21, $51, $52, $53 and $61 is used when: $21 the value is above ObdTid21Limit and ObdTid21Status "
                "bit 4 is clear; $51-$53 PurgeLimitSelect bit 1 is set (never written in stock code, so the first limit is always sent); "
                "$61 ObdTid61Status bit 0 is set (large leak). PurgeTestRpmRise is $FF in stock: the rpm criterion never fires. The "
                "heater constants of sensors 1 and 3 have the same value in stock, so the $1A limit quirk does not change the answer.") if en else
               ("Второй предел у $21, $51, $52, $53 и $61 берётся, когда: $21 — значение выше ObdTid21Limit и бит 4 ObdTid21Status "
                "сброшен; $51-$53 — выставлен бит 1 PurgeLimitSelect (в стоковом коде его никто не пишет, поэтому всегда отправляется "
                "первый предел); $61 — выставлен бит 0 ObdTid61Status (большая течь). PurgeTestRpmRise в стоке $FF: критерий по "
                "оборотам не срабатывает. Константы нагревателей датчиков 1 и 3 в стоке равны, поэтому особенность предела $1A на "
                "ответ не влияет."),""]
        T+=["## Possible additions and owner decisions" if en else "## Возможные дополнения и решения владельца",""]
        if en: T+=[
            "1. Advertise what is already handled. Checked 2026-12-23 (sections above): PID $1C is the only unadvertised service "
            "with a meaning on these single-bank engines. Owner 2026-12-23: advertise it in ReCore on A and B (ObdPidSupport4 $00 -> "
            "$10, A $0330, B $0332, calibration only), prepared in recore-sbec3 patches/obd; no image is changed here. 05269854 is left "
            "as it is until the owner decides (export calibration, see PID $1C above). PIDs $08, $09, $18, $19, $20 and the mode 6 TIDs "
            "$22, $31, $33, $35, $39-$3C describe a second bank or sensors that are not fitted and stay unadvertised (owner to confirm).",
            "2. Mode 7 (pending codes) for A and 05269854 (B and C scan ObdPendingList, B $184BC, C $1CBE4): moved to the ReCore TODO "
            "(owner 2026-12-23).",
            "3. Mode 6 for A and 05269854 (their monitors keep results: O2Tid70/71, catalyst, EGR flow, purge flow): moved to the ReCore "
            "TODO (owner 2026-12-23).",
            "4. Mode 9 (VIN, calibration ID, CVN), in no image: moved to the ReCore TODO (owner 2026-12-23).",
            "5. Readiness (PID $01): already a ReCore TODO item (rewrite after the downstream O2 decision)."]
        else: T+=[
            "1. Заявить то, что уже обрабатывается. Проверено 23.12.2026 (разделы выше): PID $1C — единственный незаявленный сервис, "
            "имеющий смысл на этих однорядных двигателях. Владелец 23.12.2026: заявить его в ReCore на A и B (ObdPidSupport4 $00 -> $10, "
            "A $0330, B $0332, только калибровка), подготовлено в recore-sbec3 patches/obd; здесь ни один образ не меняется. 05269854 "
            "остаётся как есть до решения владельца (экспортная калибровка, см. PID $1C выше). PID $08, $09, $18, $19, $20 и TID режима 6 "
            "$22, $31, $33, $35, $39-$3C описывают второй банк или неустановленные датчики и остаются незаявленными (ждёт подтверждения владельца).",
            "2. Режим 7 (ожидающие коды) для A и 05269854 (B и C просматривают ObdPendingList, B $184BC, C $1CBE4): перенесён в TODO ReCore "
            "(владелец 23.12.2026).",
            "3. Режим 6 для A и 05269854 (их мониторы хранят результаты: O2Tid70/71, катализатор, поток EGR, поток продувки): перенесён в "
            "TODO ReCore (владелец 23.12.2026).",
            "4. Режим 9 (VIN, номер калибровки, CVN), нет ни в одном образе: перенесён в TODO ReCore (владелец 23.12.2026).",
            "5. Готовность (PID $01): уже пункт TODO ReCore (переписать после решения по нижнему датчику O2)."]
        out[lang]="\n".join(T).rstrip()+"\n"
    return out
if __name__=='__main__':
    out=build(); bad=0
    for lang,txt in out.items():
        p=os.path.join(ROOT,'docs',lang,'obd-services-by-family.md')
        if '--check' in sys.argv:
            if not os.path.exists(p) or open(p,encoding='utf-8').read()!=txt: print('stale',p); bad=1
        else: open(p,'w',encoding='utf-8').write(txt); print('wrote',p)
    sys.exit(bad)
