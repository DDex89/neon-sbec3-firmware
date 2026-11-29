#!/usr/bin/env python3
"""R&D: compare the automatic-related targets of family C 05293148AA with the FCC SOHC manual
4874154 and automatic 4874156, and write fcc_targets.md / fcc_targets.ru.md.

The sensors are the same in FCC and SBEC3, so raw coolant and MAP values compare directly; rpm is
rpm/32 (cut-off) or rpm/8 (idle targets) in both. Rule, applied per item or per on/off pair:
  148AA equal to the FCC manual  -> inherited from FCC: take the FCC automatic value;
  148AA equal to the FCC automatic -> already automatic: keep;
  otherwise                      -> recalibrated for 1998-99: keep 148AA, report.
A pair whose MAP values differ by one count from the FCC manual counts as equal (scaling rounding).

    FCC_BINS=<folder with 4874154.bin 4874156.bin> python3 fcc_targets.py <ROM folder with 05293148AA.bin>
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))


def fcc(path):
    d = open(path, 'rb').read()
    return bytes(0x10000 - len(d)) + d


def ps_curve(d, a):
    """FCC point-slope table: n, then (x, y, slope16) ..., last (x, y)."""
    n = d[a]; pts = []; p = a + 1
    for i in range(n):
        pts.append((d[p], d[p + 1])); p += 4 if i < n - 1 else 2
    return pts


def lk_curve(d, a):
    """SBEC3 Lookup2D table: n, flags, then (x, y) pairs."""
    n = d[a]
    return [(d[a + 2 + 2 * i], d[a + 3 + 2 * i]) for i in range(n)]


def at(pts, x):
    if x <= pts[0][0]: return pts[0][1]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1: return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return pts[-1][1]


# (item, C address(es), C name, FCC name(s), FCC address(es), kind)
PAIRS = [
    ('Decel cut: entry rpm (at or above)', [0x1588], 'FuelCutControl $1588', ['DFRPM2'], [0xC527], 'rpm32'),
    ('Decel cut: speed, entry (at or above) / stays cut (above)', [0x1589, 0x1598], 'FuelCutControl $1589 / $1598',
     ['DFS20M', 'DFS20L'], [0xC528, 0xC529], 'speed'),
    ('Decel cut: coolant, entry (at or above) / resume (below)', [0x158A, 0x1594], 'FuelCutControl $158A / $1594',
     ['DFSTMH', 'DFSTML'], [0xC52A, 0xC52B], 'coolant'),
    ('Decel cut: time since start', [0x158C, 0x158D], 'FuelCutControl $158C / $158D', ['DFSTMRH', 'DFSTMRH'],
     [0xC52C, 0xC52C], 'time'),
    ('Decel cut: MAP, entry (at or below) / resume (above)', [0x158E, 0x1595], 'FuelCutControl $158E / $1595',
     ['DFSMPH', 'DFSMPL'], [0xC52D, 0xC52E], 'map'),
]
IDLE = [('Idle target in P/N (automatic) or always (manual)', 0x2128, 'IdleTargetRpm', 'AISPN', 0xC5A5),
        ('Idle target in gear (automatic)', 0x2134, 'IdleTargetRpmDrive', 'AISCLD', 0xC5B0)]


def decide(c, m, a, kind):
    near = all(abs(x - y) <= (1 if kind == 'map' else 0) for x, y in zip(c, m))
    if c == a: return 'keep', 'already the FCC automatic value'
    if near: return 'apply', 'equal to the FCC manual: take the FCC automatic value'
    return 'keep', 'differs from both: recalibrated for 1998-99'


def compute(C, M, A):
    rows, apply = [], {}
    for item, ca, cname, fn, fa, kind in PAIRS:
        c = [C[x] for x in ca]; m = [M[x] for x in fa]; a = [A[x] for x in fa]
        if kind == 'time': c, m, a = c[:1], m[:1], a[:1]
        act, why = decide(c, m, a, kind)
        if act == 'apply':
            for x, v in zip(ca, a): apply['$%04X' % x] = v
        h = lambda v: ' / '.join('$%02X' % x for x in v)
        rows.append(dict(item=item, c=cname, fcc=' / '.join(dict.fromkeys(fn)), v148=h(c), man=h(m), aut=h(a), act=act, why=why))
    for item, ca, cname, fn, fa in IDLE:
        cp, mp, ap = lk_curve(C, ca), ps_curve(M, fa), ps_curve(A, fa)
        xs = (0x6E, 0x7F, 0x92, 0xB1, 0xCD)
        f = lambda pts: ' / '.join('%d' % round(at(pts, x) * 8) for x in xs)
        same = all(abs(at(cp, x) - at(mp, x)) < 1 for x in xs)
        rows.append(dict(item=item + ', rpm at coolant $6E / $7F / $92 / $B1 / $CD', c=cname, fcc=fn, v148=f(cp), man=f(mp),
                         aut=f(ap), act='keep' if not same else 'apply',
                         why='differs from the FCC manual: recalibrated for 1998-99 (fully warm idle equal)'))
    rows.append(dict(item='Decel cut: resume rpm against coolant', c='Tab2D_15CC/15C0, 15E4/15D8', fcc='DFRPM1',
                     v148='$1C / $1F (field-duty tables)', man='$1F..$1C', aut='$1F..$1C', act='keep',
                     why='FCC manual and automatic equal'))
    rows.append(dict(item='Idle spark against coolant', c='no counterpart found', fcc='IDLADV / IDLAD2 / IDLADR',
                     v148='-', man='IDLAD2 off', aut='IDLAD2 on, breakpoint $7D', act='keep',
                     why='no matching table in family C; needs the two algorithms'))
    return rows, apply


def main():
    C = open(os.path.join(sys.argv[1], '05293148AA.bin'), 'rb').read()
    M = fcc(os.path.join(os.environ['FCC_BINS'], '4874154.bin'))
    A = fcc(os.path.join(os.environ['FCC_BINS'], '4874156.bin'))
    rows, apply = compute(C, M, A)
    json.dump(dict(rows=rows, apply=apply), open(os.path.join(HERE, 'fcc_targets.json'), 'w'), indent=1)
    T = {'en': ('# FCC targets for the automatic: 05293148AA against FCC 4874154 / 4874156 (generated by fcc_targets.py)',
                '[Русский](fcc_targets.ru.md)', ('Item', 'Family C', 'FCC', '05293148AA', 'FCC manual', 'FCC automatic', 'Action', 'Reason'),
                __doc__.split('\n\n')[1].strip()),
         'ru': ('# Цели FCC для автомата: 05293148AA против FCC 4874154 / 4874156 (создано fcc_targets.py)',
                '[English](fcc_targets.md)', ('Параметр', 'Семейство C', 'FCC', '05293148AA', 'FCC механика', 'FCC автомат', 'Действие', 'Причина'),
                'Датчики в FCC и SBEC3 одинаковые, поэтому сырые значения ОЖ и MAP сравниваются напрямую; обороты в обоих '
                'в единицах rpm/32 (отсечка) или rpm/8 (цели ХХ). Правило, по параметру или по паре вкл/выкл: '
                '148AA равно FCC механике → унаследовано от FCC, берётся значение FCC автомата; '
                '148AA равно FCC автомату → уже автомат, оставить; иначе → перекалибровано для 1998–99, оставить 148AA. '
                'Пара, где MAP отличается от FCC механики на одну единицу, считается равной (округление шкалы).')}
    RU = {'apply': 'применить', 'keep': 'оставить',
          'already the FCC automatic value': 'уже значение FCC автомата',
          'equal to the FCC manual: take the FCC automatic value': 'равно FCC механике: взять значение FCC автомата',
          'differs from both: recalibrated for 1998-99': 'отличается от обоих: перекалибровано для 1998–99',
          'differs from the FCC manual: recalibrated for 1998-99 (fully warm idle equal)': 'отличается от FCC механики: перекалибровано для 1998–99 (на полностью прогретом ХХ равен)',
          'FCC manual and automatic equal': 'FCC механика и автомат равны',
          'no matching table in family C; needs the two algorithms': 'в семействе C нет такой таблицы; нужен разбор обоих алгоритмов',
          'Decel cut: entry rpm (at or above)': 'Отсечка при торможении: обороты включения (не ниже)',
          'Decel cut: speed, entry (at or above) / stays cut (above)': 'Отсечка при торможении: скорость включения (не ниже) / удержания (выше)',
          'Decel cut: coolant, entry (at or above) / resume (below)': 'Отсечка при торможении: ОЖ включения (не ниже) / возврата (ниже)',
          'Decel cut: time since start': 'Отсечка при торможении: время после пуска',
          'Decel cut: MAP, entry (at or below) / resume (above)': 'Отсечка при торможении: MAP включения (не выше) / возврата (выше)',
          'Idle target in P/N (automatic) or always (manual), rpm at coolant $6E / $7F / $92 / $B1 / $CD': 'Цель ХХ в P/N (автомат) или всегда (механика), об/мин при ОЖ $6E / $7F / $92 / $B1 / $CD',
          'Idle target in gear (automatic), rpm at coolant $6E / $7F / $92 / $B1 / $CD': 'Цель ХХ в передаче (автомат), об/мин при ОЖ $6E / $7F / $92 / $B1 / $CD',
          'Decel cut: resume rpm against coolant': 'Отсечка при торможении: обороты возврата от ОЖ',
          'Idle spark against coolant': 'Угол на ХХ от ОЖ',
          'no counterpart found': 'аналог не найден', '$1C / $1F (field-duty tables)': '$1C / $1F (таблицы от FieldDuty)',
          'IDLAD2 off': 'IDLAD2 выкл.', 'IDLAD2 on, breakpoint $7D': 'IDLAD2 вкл., точка $7D'}
    for lang, (title, link, cols, intro) in T.items():
        out = [title, '', link, '', ' '.join(intro.split()), '', '| %s |' % ' | '.join(cols), '|' + '---|' * len(cols)]
        for r in rows:
            tr = (lambda v: v) if lang == 'en' else (lambda v: RU.get(v, v))
            out.append('| %s | %s | %s | %s | %s | %s | **%s** | %s |' % tuple(tr(r[k]) for k in ('item', 'c', 'fcc', 'v148', 'man', 'aut', 'act', 'why')))
        out += ['', ('Applied to MIX-SOHC-MP-EGR-ATX: ' if lang == 'en' else 'Применено в MIX-SOHC-MP-EGR-ATX: ') +
                ', '.join('%s = $%02X' % (k, v) for k, v in sorted(apply.items()))]
        open(os.path.join(HERE, 'fcc_targets%s.md' % ('' if lang == 'en' else '.ru')), 'w').write('\n'.join(out) + '\n')
    for r in rows: print('%-6s %-60s 148AA %-22s man %-22s aut %s' % (r['act'], r['item'][:60], r['v148'], r['man'], r['aut']))
    print('apply', apply)


if __name__ == '__main__':
    main()
