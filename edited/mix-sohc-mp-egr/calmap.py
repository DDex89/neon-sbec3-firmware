"""Map calibration addresses of one SBEC3 image onto another through the instructions that read
them: same-named routines, calibration operands in the same order (difflib on mnemonic+mode)."""
import sys, difflib, bisect, collections
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
from analyse import Analysis
from gen_source import Calibration, Names, annotation_set
class Img:
    def __init__(s, pn, folder, lo=0x0300, hi=0x4400):
        s.pn = pn; s.d = open(os.path.join(folder, pn + '.bin'), 'rb').read()[:0x20000]
        s.an = Analysis(s.d).run(); own, ref = annotation_set(s.d, pn)
        s.nm = Names(s.an, s.d, own, ref); s.cal = Calibration(s.d, s.an, s.nm, own)
        s.tab = {a: t for a, t in s.cal.items.items()}
        s.tab_of_call = {}
        for a, t in s.tab.items():
            for c in t.get('calls', []): s.tab_of_call[c] = a
        entries = sorted((a, n) for a, n in s.nm.labels.items() if a in s.an.insn and not n.startswith('L'))
        s.ent = [a for a, _ in entries]; s.entname = dict(entries)
        refs = collections.defaultdict(list)
        for a in sorted(s.an.insn):
            i = s.an.insn[a]; v = dict(i.vals); tgt = None
            if a in s.tab_of_call: tgt = ('T', s.tab_of_call[a])
            elif i.mode == 'EXT' and 'hhll' in v and lo <= v['hhll'] < hi: tgt = ('C', v['hhll'])
            if tgt is None: continue
            k = bisect.bisect_right(s.ent, a) - 1
            if k < 0: continue
            refs[s.entname[s.ent[k]]].append((i.mn + ' ' + i.mode, tgt, a))
        s.refs = refs
def build_map(A, B):
    m = {}; stats = collections.Counter()
    for name in set(A.refs) & set(B.refs):
        ra, rb = A.refs[name], B.refs[name]
        sm = difflib.SequenceMatcher(None, [x[0] for x in ra], [x[0] for x in rb], autojunk=False)
        for blk in sm.get_matching_blocks():
            for k in range(blk.size):
                ta, tb = ra[blk.a + k][1], rb[blk.b + k][1]
                if ta[0] != tb[0]: continue
                m.setdefault(ta, collections.Counter())[tb] += 1
        stats['routines'] += 1
    # keep the most frequent counterpart; record ambiguity
    out = {}
    for ta, cnt in m.items():
        (tb, n), = cnt.most_common(1)
        out[ta] = (tb, n, sum(cnt.values()))
    return out, stats
