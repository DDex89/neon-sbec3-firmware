#!/usr/bin/env python3
"""Which OBD-II services each image answers (read-only survey, owner request 2026-12-21).

From the generated sources (src/<PN>/bank*.asm) and the images tools/build.py rebuilds from them
(build/<PN>.bin): the request dispatch after the ISO 9141
header check ($68 $6A, source $F0 or above) or in ObdRequest, the mode 1 and mode 2 PID jump tables
(a PID whose entry jumps straight to the "not supported" exit counts as not implemented), the PID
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
                ents.append(not (tgt==default or (tg is not None and ins[tg]==f'JMP     {default}')))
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
    if 5 in modes:
        t=lab[modes[5]]; body='\n'.join(ins[t:t+100])
        S['m5']=sorted({int(x,16) for x in re.findall(r'CMPB    #\$([0-9A-F]{2})',body) if int(x,16)>0x60})
    return S
def fmt(l): return ', '.join('$%02X'%x for x in l) if l else '—'
def build():
    D={pn:survey(pn) for pn in IMAGES}
    out={}
    for lang in ('en','ru'):
        en=lang=='en'; T=[]
        T+= ["# OBD-II services by image (2026-12-23)" if en else "# Сервисы OBD-II по образам (23.12.2026)","",
             ("Generated by `tools/obd_services.py` from the sources and ROMs (read-only survey, owner request 2026-12-21). "
              "A PID or TID counts as implemented when its jump-table entry does not go straight to the \"not supported\" exit; "
              "advertised means set in the support bytes the image sends for PID/TID $00, $20, $40, $60 (calibration). "
              "The monitors themselves: [obd-monitors-by-family.md](obd-monitors-by-family.md); which codes block them: "
              "[obd-pcode-blocking.md](obd-pcode-blocking.md).") if en else
             ("Сгенерировано `tools/obd_services.py` из исходников и ROM (обзор только для чтения, запрос владельца 21.12.2026). "
              "PID или TID считается реализованным, если его элемент таблицы переходов не ведёт сразу на выход «не поддерживается»; "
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
        T+=[("PIDs $08/$09 are the bank 2 fuel trims, $12 secondary air, $16-$1B the further O2 sensor positions, $1C the OBD "
             "standard and $20 the support bytes for $21-$40: the handlers exist and answer once the calibration sets the support bit. "
             "On A, B and 05269854 PID $1C is handled but not advertised.") if en else
            ("PID $08/$09 — коррекции банка 2, $12 — вторичный воздух, $16-$1B — остальные позиции датчиков O2, $1C — стандарт OBD, "
             "$20 — байты поддержки для $21-$40: обработчики есть и отвечают, как только калибровка выставит бит поддержки. "
             "На A, B и 05269854 PID $1C обрабатывается, но не заявлен."),""]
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
        T+=["",("B and C answer TIDs $22, $31, $33, $35, $39-$3C in code without advertising them. 05032017AA advertises no TID "
                "(its monitor lists are empty as well).") if en else
               ("B и C обрабатывают в коде TID $22, $31, $33, $35, $39-$3C, не заявляя их. 05032017AA не заявляет ни одного TID "
                "(его списки мониторов тоже пустые)."),""]
        T+=["## Gaps and what could be added (proposal for the owner; nothing is changed)" if en else
            "## Пробелы и что можно добавить (предложение владельцу; ничего не меняется)",""]
        if en: T+=[
            "1. Advertise what is already handled (calibration only): PID $1C on A, B and 05269854 (bit $10 of ObdPidSupport4, "
            "as C and the 256 KiB images have it). The mode 6 TIDs that B and C handle without advertising ($22, $31, $33, $35, "
            "$39-$3C) need the meaning of each test confirmed first.",
            "2. Mode 7 (pending codes) for A and 05269854: B and C answer it by scanning a list of pending-fault bits (B: 6-byte "
            "entries at $184BC, index ObdPendingScanIndex) into the fault table; the same scheme could be added to the A code "
            "base (same hardware group H1). Needs code space and a dispatch entry.",
            "3. Mode 6 for A and 05269854: their monitors keep results (O2Tid70/71, catalyst, EGR flow, purge flow bytes); a "
            "responder like B's JumpTable_18086 could expose them. Mode 5 can stay.",
            "4. Mode 9 (VIN, calibration ID, CVN): no image has it. A calibration ID could come from the part number in ROM; "
            "these units do not keep a VIN in the code (EEPROM to be checked). The largest change of the list.",
            "5. Readiness (PID $01) is already a ReCore TODO item (rewrite after the downstream O2 decision)."]
        else: T+=[
            "1. Заявить то, что уже обрабатывается (только калибровка): PID $1C на A, B и 05269854 (бит $10 в ObdPidSupport4, "
            "как у C и образов 256 КиБ). TID режима 6, которые B и C обрабатывают, не заявляя ($22, $31, $33, $35, $39-$3C), "
            "сначала требуют подтвердить смысл каждого теста.",
            "2. Режим 7 (ожидающие коды) для A и 05269854: B и C отвечают на него, просматривая список битов ожидающих "
            "неисправностей (B: записи по 6 байт с $184BC, индекс ObdPendingScanIndex) в таблицу неисправностей; ту же схему "
            "можно добавить в код A (та же аппаратная группа H1). Нужны место под код и вход в диспетчер.",
            "3. Режим 6 для A и 05269854: их мониторы хранят результаты (O2Tid70/71, катализатор, поток EGR, поток продувки); "
            "обработчик вроде JumpTable_18086 на B мог бы их отдавать. Режим 5 можно оставить.",
            "4. Режим 9 (VIN, номер калибровки, CVN): нет ни в одном образе. Номер калибровки можно брать из номера детали в ROM; "
            "VIN эти блоки в коде не хранят (EEPROM надо проверить). Самое большое изменение из списка.",
            "5. Готовность (PID $01) уже стоит в TODO ReCore (переписать после решения по нижнему датчику O2)."]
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
