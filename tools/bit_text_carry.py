#!/usr/bin/env python3
"""Carry family A / 05269854 bit texts to another family where the code uses the bit the same way.

    python3 tools/bit_text_carry.py B            # report what would be carried
    python3 tools/bit_text_carry.py C --write    # write it into the hand and port bit files
    python3 tools/bit_text_carry.py B --why      # also list why each untexted byte was not carried
    python3 tools/bit_text_carry.py C --from-B   # take the texts of family B (05293013AC) instead
    python3 tools/bit_text_carry.py R --from-C   # the 256 KiB reference family from family C (05007038)

Families: B (05293013AC), C (05007038, 05293148AA), R (the 256 KiB reference 05293190AC with
05269833AH and 05269833AI) and G (05032017AA). For R the texts go into the reference file
annotations/bits.json, and into a port or hand file of 05269833AH/AI/34AJ only where that file
already has the byte (a port entry replaces the reference text of its byte as a whole).
Sources: A (05269854, checked against 04887050; the default), --from-B (05293013AC) and --from-C
(05007038, checked against 05293148AA).

For each bit that flag_xref.py --all reports without text on an image of the family, the text of
05269854 (port file, or the reference text when the port has none) is carried when:

- 04887050 and 05269854 use the bit with the same routines and instructions (bit instructions whose
  mask has it, other instructions naming the byte), and so does every image of the family;
- every routine the text names exists in every image of the family;
- every other "<Byte> bit N" the text names is used there as in 05269854, in the routines that use
  this byte, and is used at all;
- every hex operand of three or more digits in the text occurs in the family's code; one that does
  not is translated when the routines that use the byte line up instruction by instruction (labels
  aside) in 05269854, 04887050 and every image of the family, and the operand that holds it maps to
  one and the same operand in every image of the family (a calibration or fault entry address that
  moved; a named operand there takes the name);
- the text names no image, family, fault code (P0xxx) or table row, and states nothing about the
  stock calibrations of its family;
- every untexted bit of the byte passes (the byte goes over whole), and each "see bit N" in a
  carried text points at a bit whose text is carried or already the same.

Reference texts of other bits of the same byte that pass the same checks are replaced by the
source texts (not for R, whose reference texts were read from its own code). Afterwards:
tools/gen_source.py for the family's images, tools/build.py, tools/bit_text_routines.py and
tools/flag_xref.py --all.
"""
import collections
import json
import os
import re
import subprocess
import sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANN = os.path.join(ROOT, 'annotations')
FAM = {'B': dict(src=['05293013AC'], files=['hand/05293013AC', 'ports/05293013AC', 'ports/05293014AC']),
       'C': dict(src=['05007038', '05293148AA'], files=['hand/05007038', 'ports/05007038', 'ports/05293148AA']),
       'R': dict(src=['05293190AC', '05269833AH', '05269833AI'], only_present=True,
                 files=['hand/05269833AH', '', 'ports/05269833AH', 'ports/05269833AI', 'ports/05269834AJ',
                        'hand/05269833AI']),
       'G': dict(src=['05032017AA'], files=['hand/05032017AA', 'ports/05032017AA'])}
SOURCES = {'A': ('05269854', 'ports/05269854', '04887050'), 'B': ('05293013AC', 'ports/05293013AC', None),
           'C': ('05007038', 'ports/05007038', '05293148AA')}
BITOP = re.compile(r"\b(BRSET|BRCLR|BSET|BCLR)\s+[<>]?(\w+),Z,#\$([0-9A-F]+)")
NAME = re.compile(r"[<>]?([A-Za-z_]\w*)")


def routines(pn):
    out, rout = {}, None
    src = f'{ROOT}/src/{pn}'
    for f in sorted(os.listdir(src)):
        if not re.match(r'bank\d\.asm$', f):
            continue
        for line in open(os.path.join(src, f), encoding='utf-8'):
            h = re.match(r"; (\w+) \(\$([0-9A-F]{5})\)\s*$", line)
            if h:
                rout = h.group(1); out.setdefault(rout, []); continue
            if re.match(r"; \w+ \(\$[0-9A-F]{5}\)", line):
                rout = None
            if rout is None or line.startswith(';') or not line.strip():
                continue
            out[rout].append(line.split(';')[0])
    return out


def signature(R, byte, bit):
    c = collections.Counter()
    for r, ls in R.items():
        for l in ls:
            if not re.search(r'\b%s\b' % byte, l):
                continue
            m = BITOP.search(l)
            if m and m.group(2) == byte:
                if int(m.group(3), 16) >> bit & 1:
                    c[(r, m.group(1))] += 1
            else:
                c[(r, 'other')] += 1
    return c


def bits_path(f):
    """'' is the reference file annotations/bits.json."""
    return f'{ANN}/{f}/bits.json' if f else f'{ANN}/bits.json'


def effective(pn_files, byte):
    ref = json.load(open(ANN + '/bits.json'))
    port = json.load(open(bits_path(pn_files)))
    return port.get(byte) or ref.get(byte) or {}


def untexted(pn):
    out = subprocess.run(['python3', 'tools/flag_xref.py', pn, '--all'], cwd=ROOT, capture_output=True, text=True).stdout
    return sorted({(m.group(1), int(m.group(2))) for m in re.finditer(r': (\w+) bit (\d) is used but has no text', out)})


LBL = re.compile(r"\bL[0-9A-F]{5}\b")


def norm(line):
    t = line.strip()
    if t.endswith(':'):
        return ('LABEL', '')
    parts = t.split(None, 1)
    return (parts[0], LBL.sub('L', parts[1]) if len(parts) > 1 else '')


def operand_map(RA, RB, rs):
    """A hex operand -> B operand, from the routines rs where A and B line up (difflib on mnemonics)."""
    import difflib
    out = {}
    for r in rs:
        if r not in RA or r not in RB:
            continue
        a = [norm(l) for l in RA[r] if l.strip()]
        b = [norm(l) for l in RB[r] if l.strip()]
        sm = difflib.SequenceMatcher(a=[x[0] for x in a], b=[x[0] for x in b], autojunk=False)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag != 'equal':
                continue
            for x, y in zip(a[i1:i2], b[j1:j2]):
                if x[1] == y[1]:
                    continue
                ha = re.findall(r'\$([0-9A-F]{3,5})\b', x[1])
                if len(ha) != 1:
                    continue
                rest_a = x[1].replace('$' + ha[0], '@')
                hb = re.findall(r'\$([0-9A-F]{3,5})\b', y[1])
                if len(hb) == 1 and y[1].replace('$' + hb[0], '@') == rest_a:
                    out.setdefault(ha[0], set()).add('$' + hb[0])
                    continue
                m = re.fullmatch(re.escape(rest_a).replace('@', r'([A-Za-z_]\w*)'), y[1])
                if m:
                    out.setdefault(ha[0], set()).add(m.group(1))
    return out


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in FAM:
        raise SystemExit(__doc__)
    fam = FAM[sys.argv[1]]
    write = '--write' in sys.argv
    why_list = {}
    src = next((k[-1] for k in ('--from-B', '--from-C') if k in sys.argv), 'A')
    src_pn, src_files, src_pn2 = SOURCES[src]
    RA = routines(src_pn)
    RA2 = routines(src_pn2) if src_pn2 else RA
    RT = {pn: routines(pn) for pn in fam['src']}
    asm = {pn: '\n'.join(l for ls in RT[pn].values() for l in ls) for pn in fam['src']}
    want = set()
    for pn in fam['src']:
        want |= set(untexted(pn))
    carry, skip = {}, collections.Counter()
    translated = {}
    ref_all = json.load(open(ANN + '/bits.json'))

    def ok(byte, bit, text):
        sa = signature(RA, byte, bit)
        if sa != signature(RA2, byte, bit):
            return 'source images differ'
        if any(signature(RT[pn], byte, bit) != sa for pn in fam['src']):
            return 'other code'
        names = set(re.findall(r'\b([A-Z][A-Za-z0-9]*[a-z][A-Za-z0-9]*)\b', text))
        if [n for n in names if n in RA and any(n not in RT[pn] for pn in fam['src'])]:
            return 'routine missing'
        if re.search(r'\b0[0-9]{7}|family [A-G]\b|on [A-G]\b|\b[A-G] and\b|here: FanOutputControl|this family|'
                     r'stock calibration|in both images', text):
            return 'names an image'
        if re.search(r'\bP0[0-9A-F]{3}|\brow \$?[0-9A-F]+\b|\brows? \d', text):
            return 'fault code or table row'
        refs = re.findall(r'\b([A-Z][A-Za-z0-9]+) bits? (\d)', text)
        rs = {r for r, _ in sa}
        def local(R, n, b):
            return {k: v for k, v in signature(R, n, b).items() if k[0] in rs}
        for n, b in refs:
            if n == byte:
                continue
            la = local(RA, n, int(b))
            if any(local(RT[pn], n, int(b)) != la for pn in fam['src']) or \
               any(not signature(RT[pn], n, int(b)) for pn in fam['src']):
                return 'other byte not used so'
        hexes = re.findall(r'\$([0-9A-F]{3,5})\b', text)
        def present(h, pn):
            cands = {h, h[1:] if len(h) == 5 and h[0] == 'F' else h}
            return any(re.search(r'\$0*%s\b' % re.escape(c.lstrip('0') or '0'), asm[pn]) for c in cands)
        missing = sorted({h for h in hexes for pn in fam['src'] if not present(h, pn)})
        if missing:
            rs = {r for r, _ in sa} | {n for n in names if n in RA}
            maps = [operand_map(RA, RT[pn], rs) for pn in fam['src']] + [operand_map(RA, RA2, rs)]
            for h in missing:
                tb = [m.get(h) for m in maps[:-1]]
                ta = maps[-1].get(h, {'$' + h})            # the second source image may name it
                if any(t is None or len(t) != 1 for t in tb) or len({next(iter(t)) for t in tb}) != 1 or len(ta) != 1:
                    return 'hex operand missing'
            for h in missing:
                text = re.sub(r'\$%s\b' % h, next(iter(maps[0][h])), text)
            translated[(byte, bit)] = text
        return None

    bytes_ = collections.defaultdict(set)
    for byte, bit in want:
        bytes_[byte].add(bit)
    main_file = fam['files'][1]
    for byte, bits in sorted(bytes_.items()):
        atexts = effective(src_files, byte)
        if not all(str(b) in atexts for b in bits):
            skip['no A text'] += len(bits)
            why_list[byte] = {b: 'no A text' for b in bits if str(b) not in atexts}
            continue
        why = [ok(byte, b, atexts[str(b)]) for b in sorted(bits)]
        bad = [w for w in why if w]
        if bad:
            why_list[byte] = {b: w for b, w in zip(sorted(bits), why) if w}
            for w in bad:
                skip[w] += 1
            skip['same byte, other bit failed'] += len(bits) - len(bad)
            continue
        new = {str(b): translated.get((byte, b), atexts[str(b)]) for b in bits}
        if any((byte, b) in translated for b in bits):
            skip['operands translated'] += sum((byte, b) in translated for b in bits)
        tc = effective(main_file, byte)
        for b, t in atexts.items():                     # reference texts of the other bits: take A's
            if main_file and b not in new and tc.get(b) == ref_all.get(byte, {}).get(b) and tc.get(b) != t and ok(byte, int(b), t) is None:
                new[b] = translated.get((byte, int(b)), t)
                skip['reference text replaced'] += 1
        seen = {b for b in new} | {b for b, t in tc.items() if atexts.get(b) == t}
        if any(m not in seen for t in new.values() for m in re.findall(r'see bit (\d)', t)):
            skip['refers to a bit not carried'] += len(bits)
            continue
        carry[byte] = new
    print('untexted', len(want), 'carried', sum(len(v) for v in carry.values()), dict(skip))
    if write:
        ref = json.load(open(ANN + '/bits.json'))
        for f in fam['files']:
            path = bits_path(f)
            d = json.load(open(path))
            for byte, bits in carry.items():
                cur = d.get(byte)
                if cur is None and f and fam.get('only_present'):
                    continue
                if cur is None:
                    cur = {} if f.startswith('hand/') else dict(ref.get(byte, {}))
                for b, t in bits.items():
                    cur[b] = t
                d[byte] = dict(sorted(cur.items(), key=lambda kv: -int(kv[0])))
            open(path, 'w').write(json.dumps(d, indent=1, ensure_ascii=False) + '\n')
    for byte, bits in sorted(carry.items()):
        print('  %s: bits %s' % (byte, ''.join(sorted(bits, reverse=True))))
    if '--why' in sys.argv:
        for byte, w in sorted(why_list.items()):
            print('  not carried %s: %s' % (byte, ', '.join('%d %s' % (b, r) for b, r in sorted(w.items(), reverse=True))))


if __name__ == '__main__':
    main()
