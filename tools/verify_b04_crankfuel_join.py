#!/usr/bin/env python3
"""Read-only acceptance of a B04 join ZIP; never executes its contents."""
from collections import Counter, defaultdict
from hashlib import sha1, sha256
from itertools import product
from pathlib import Path
import json
import re
import sys
import zipfile

BASE = 'f3ca80bc4b9b2a98aeb13afd46322f300dd16fb8'
PINS = {
    'b04_crankfuel_join.py': '92306df8b9e3ed66abcea87243d9841d9b82d606',
    'b04_crankfuel_join_observer.py': 'b03947f4326ac186af9f1f0e6d9906ebd8c5c021',
    'b04_crankfuel_join_local.py': 'ba428a27c59f2acad01c1a1b0722ac8bbccaa2fa',
    'b04_late_join.py': 'db5570cce0b07e1877dab8c170fbd84ff3824473',
    'b04_crankfuel_preflight.py': '5c8333e2aaaffacb3b5c3cadf9b4bd3b96c1c4ac',
    'b04_crankfuel_producer_oracle.py': '84ae014a6d21c3eff26b4b6f9bcfd6ab8669d097',
    'b04_crankfuel_lookup2d_native.py': 'abe65ec5f73e0264aa75f3b1a4226c386c96ad84',
    'b04_lookup3d_native.py': 'c53d8d35a1e539cc943c57fa3e8a1da18a39b116',
    'b04_crankfuel_tail_native.py': '44b31fecb283e77c95703c8385dd6b51c371d37f',
    'cpu16.py': '9da4a5068bda97cd35f7b0f7556c166edeee2085',
    'cpu16sim.py': '6d3b53e241085d4f686af59a06cb5a3c05315d37',
    'cpu16_isa.json': '7cc7427ae08bd042e4ec007aab8f3458257d5742',
    'b04_crankfuel_local.py': 'dd6e8f9c83b9cc510ba3a2294594f32c174ed0e8',
}
PRIOR = {
    'AI': (112806, '0DA90', '7a967832914f630a9c01158bb2a950df9e89cc17a5777a6cf3ddede60e461942'),
    'AJ': (112278, '0DA90', '9b57af632720ce41caed1b84c6945fa760b5b7766fdf8da756f9791cec5f2228'),
    'F': (113574, '0DA96', 'a5fa83228f5fd9b0707c2d475dabd60c200c9941172c40556746f66b6e97d45a'),
    'G': (135750, '0DAC4', 'd626e0a5ac1ee71c51ea03c68b6985c5569ac56799a41b14ae9decd552a70e00'),
}
KINDS = {'CALC': 'crankfuel_calc', 'EARLY_ZERO': 'crankfuel_early_zero',
         'EARLY_RETAIN': 'crankfuel_early_retain'}
STAGES = ('temp_steps', 'aux_steps', 'e3_steps', 'tps_steps', 'event_steps', 'deadtime_steps')


def need(ok, detail):
    if not ok:
        raise ValueError(detail)


def digest(s):
    return sha256(s).hexdigest()


def hex64(s):
    return bool(re.fullmatch(r'[0-9a-f]{64}', s))


def read_archive(path):
    with zipfile.ZipFile(path) as z:
        infos = z.infolist()
        names = [i.filename for i in infos]
        need(len(names) == len(set(names)) == len(PINS)+2, 'duplicate or missing ZIP members')
        need(set(names) == set(PINS) | {'CRANKFUEL_JOIN.log', 'SHA256SUMS.txt'}, 'ZIP membership')
        need(sum(i.file_size for i in infos) <= 16*1024*1024, 'ZIP size limit')
        need(z.testzip() is None, 'ZIP CRC')
        items = {i.filename: z.read(i) for i in infos}
    sums = {}
    for line in items['SHA256SUMS.txt'].decode('ascii').splitlines():
        h, name = line.split('  ', 1)
        need(hex64(h) and name not in sums, 'invalid or duplicate manifest line')
        sums[name] = h
    need(set(sums) == set(items)-{'SHA256SUMS.txt'}, 'manifest membership')
    for name, h in sums.items():
        need(digest(items[name]) == h, ('manifest hash', name))
    for name, h in PINS.items():
        b = items[name]
        need(sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest() == h, ('source pin', name))
    return items['CRANKFUEL_JOIN.log'].decode('utf-8')


def verify_log(log, prior=PRIOR, grid=None):
    if grid is None:
        grid = {(n, f'{s:02X}-{m:04X}-{r:02X}-{v}') for n,s,m,r,v in product(
            prior, (0,85,170,255), (0x4ab5,0x4ab6), (0,8,16,24), range(8))}
    lines = log.splitlines()
    need([s for s in lines if s.startswith('BASE ')] == ['BASE '+BASE], 'execution base')
    need([s for s in lines if s.startswith('EXIT=')] == ['EXIT=0'] and lines[-1]=='EXIT=0', 'process exit')
    need(lines.count('JOIN_SCRIPT_PASS') == 1, 'runner completion')
    rows, joins, reports, total_reports = {}, {}, {}, []
    hashes = defaultdict(sha256)
    counted = defaultdict(Counter)
    pending = None
    for line in lines:
        p = line.split()
        if line.startswith('PASS '):
            need(len(p)==19 and pending is None, 'prefix row or order')
            n = p[1]; key = (n, '-'.join(p[2:6]))
            need(key in grid and key not in rows, ('prefix key', key))
            need(p[12]==prior[n][1] and all(hex64(x) for x in p[13:]), ('prefix checkpoint', key))
            stages = list(map(int,p[6:12]))
            need(all(x>=0 for x in stages), 'negative step count')
            rows[key] = p[-1]; pending = key
            hashes[n].update((line+'\n').encode())
            counted[n].update(dict(zip(STAGES,stages)))
            counted[n].update(cases=1,steps=sum(stages))
        elif line.startswith('CF_JOIN '):
            need(len(p)==9, 'join row length')
            n,keyid,kind = p[1:4]; key = (n,keyid)
            need(key==pending and key not in joins, ('join key/order',key))
            need(kind in KINDS and p[7]==rows[key] and hex64(p[8]), ('join provenance',key))
            steps,n2,n3 = map(int,p[4:7])
            need(0<steps<=2400 and n2>=0 and n3>=0 and n2+n3<=13, ('join counts',key))
            joins[key]=kind;pending=None
            counted[n].update(crankfuel_cases=1,crankfuel_steps=steps,crankfuel_2d=n2,crankfuel_3d=n3)
            counted[n].update({k:int(kind==v) for v,k in KINDS.items()})
        elif line.startswith('ROM TOTAL '):
            m=re.fullmatch(r'ROM TOTAL (\S+) (\{.*\}) ([0-9a-f]{64})',line)
            need(m is not None and m[1] in prior and m[1] not in reports, 'ROM report')
            reports[m[1]]=(json.loads(m[2]),m[3])
        elif line.startswith('TOTAL '):
            total_reports.append(json.loads(line[6:]))
    need(pending is None and set(rows)==set(joins)==grid, 'incomplete case grid')
    need(set(reports)==set(prior) and len(total_reports)==1, 'summary membership')
    aggregate=Counter()
    for n,(steps,_,h) in prior.items():
        report,printed_hash=reports[n]
        need(counted[n]['steps']==steps and hashes[n].hexdigest()==printed_hash==h, ('prefix regression',n))
        need(all(report.get(k)==v for k,v in counted[n].items()), ('ROM recount',n))
        need(all(type(v) is int and v>=0 for v in report.values()), ('invalid ROM counters',n))
        aggregate.update(report)
    need(dict(aggregate)==total_reports[0], 'global recount')
    need(aggregate['crankfuel_cases']==len(grid), 'join count')
    return dict(aggregate)


def selftest():
    # Intentionally artificial parser fixture, never native evidence.
    h='a'*64; key='00-4AB5-00-0'
    row='PASS AI 00 4AB5 00 0 1 2 0 3 4 5 0DA90 '+' '.join([h]*6)
    ph=digest((row+'\n').encode());prior={'AI':(15,'0DA90',ph)}
    counts=dict(zip(STAGES,(1,2,0,3,4,5)))
    counts.update(cases=1,steps=15,crankfuel_cases=1,crankfuel_steps=7,crankfuel_2d=1,crankfuel_3d=1,
                  crankfuel_calc=0,crankfuel_early_zero=0,crankfuel_early_retain=1)
    j=json.dumps(counts);join=f'CF_JOIN AI {key} EARLY_RETAIN 7 1 1 {h} {h}'
    good='\n'.join(['BASE '+BASE,row,join,f'ROM TOTAL AI {j} {ph}','TOTAL '+j,'JOIN_SCRIPT_PASS','EXIT=0'])
    grid={('AI',key)}
    need(verify_log(good,prior,grid)==counts,'valid fixture')
    bad=[good.replace('EXIT=0','EXIT=1'),good.replace(join,join+'\n'+join),good.replace(join,''),
         good.replace(join,join.replace(h,'b'*64,1)),good.replace(row,row.replace(' 1 2 0 ',' 2 1 0 ')),
         good.replace('EARLY_RETAIN 7','EARLY_RETAIN 8'),good.replace('JOIN_SCRIPT_PASS','')]
    for case in bad:
        try: verify_log(case,prior,grid)
        except ValueError: continue
        raise ValueError('negative fixture accepted')
    print('SELFTEST PASS: 1 valid / 7 rejected synthetic parser fixtures; NO CPU EXECUTION')


if __name__=='__main__':
    if sys.argv[1:]==['--selftest']:
        selftest()
    elif len(sys.argv)==2:
        p=Path(sys.argv[1]);result=verify_log(read_archive(p))
        print('ARCHIVE_SHA256',digest(p.read_bytes()))
        print('COUNTS',json.dumps(result,sort_keys=True))
        print('EVIDENCE_INTEGRITY_PASS; no semantic replay or additional historical prefix credit')
    else:
        raise SystemExit('usage: verify_b04_crankfuel_join.py ZIP | --selftest')
