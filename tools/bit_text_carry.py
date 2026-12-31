#!/usr/bin/env python3
"""Carry family A / 05269854 bit texts to family B or C where the code uses the bit the same way.

    python3 tools/bit_text_carry.py B            # report what would be carried
    python3 tools/bit_text_carry.py C --write    # write it into the hand and port bit files

For each bit that flag_xref.py --all reports without text on an image of the family, the text of
05269854 (port file, or the reference text when the port has none) is carried when:

- 04887050 and 05269854 use the bit with the same routines and instructions (bit instructions whose
  mask has it, other instructions naming the byte), and so does every image of the family;
- every routine the text names exists in every image of the family;
- every other "<Byte> bit N" the text names is used there as in 05269854, in the routines that use
  this byte, and is used at all;
- every hex operand of three or more digits in the text occurs in the family's code;
- the text names no image, family, fault code (P0xxx) or table row;
- every untexted bit of the byte passes (the byte goes over whole), and each "see bit N" in a
  carried text points at a bit whose text is carried or already the same.

Reference texts of other bits of the same byte that pass the same checks are replaced by the
05269854 texts. Afterwards: tools/gen_source.py for the family's images, tools/build.py,
tools/bit_text_routines.py and tools/flag_xref.py --all.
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
       'C': dict(src=['05007038', '05293148AA'], files=['hand/05007038', 'ports/05007038', 'ports/05293148AA'])}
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


def effective(pn_files, byte):
    ref = json.load(open(ANN + '/bits.json'))
    port = json.load(open(f'{ANN}/{pn_files}/bits.json'))
    return port.get(byte) or ref.get(byte) or {}


def untexted(pn):
    out = subprocess.run(['python3', 'tools/flag_xref.py', pn, '--all'], cwd=ROOT, capture_output=True, text=True).stdout
    return sorted({(m.group(1), int(m.group(2))) for m in re.finditer(r': (\w+) bit (\d) is used but has no text', out)})


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in FAM:
        raise SystemExit(__doc__)
    fam = FAM[sys.argv[1]]
    write = '--write' in sys.argv
    RA = routines('05269854')
    RA2 = routines('04887050')
    RT = {pn: routines(pn) for pn in fam['src']}
    asm = {pn: '\n'.join(l for ls in RT[pn].values() for l in ls) for pn in fam['src']}
    want = set()
    for pn in fam['src']:
        want |= set(untexted(pn))
    carry, skip = {}, collections.Counter()
    ref_all = json.load(open(ANN + '/bits.json'))

    def ok(byte, bit, text):
        sa = signature(RA, byte, bit)
        if sa != signature(RA2, byte, bit):
            return 'A and 854 differ'
        if any(signature(RT[pn], byte, bit) != sa for pn in fam['src']):
            return 'other code'
        names = set(re.findall(r'\b([A-Z][A-Za-z0-9]*[a-z][A-Za-z0-9]*)\b', text))
        if [n for n in names if n in RA and any(n not in RT[pn] for pn in fam['src'])]:
            return 'routine missing'
        if re.search(r'0526985|0488705|family A|on A\b|\bA and\b|here: FanOutputControl', text):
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
        if any(not present(h, pn) for h in hexes for pn in fam['src']):
            return 'hex operand missing'
        return None

    bytes_ = collections.defaultdict(set)
    for byte, bit in want:
        bytes_[byte].add(bit)
    tcur = effective(fam['files'][1], '__none__')
    for byte, bits in sorted(bytes_.items()):
        atexts = effective('ports/05269854', byte)
        if not all(str(b) in atexts for b in bits):
            skip['no A text'] += len(bits); continue
        why = [ok(byte, b, atexts[str(b)]) for b in sorted(bits)]
        bad = [w for w in why if w]
        if bad:
            for w in bad:
                skip[w] += 1
            skip['same byte, other bit failed'] += len(bits) - len(bad)
            continue
        new = {str(b): atexts[str(b)] for b in bits}
        tc = effective(fam['files'][1], byte)
        for b, t in atexts.items():                     # reference texts of the other bits: take A's
            if b not in new and tc.get(b) == ref_all.get(byte, {}).get(b) and tc.get(b) != t and ok(byte, int(b), t) is None:
                new[b] = t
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
            path = f'{ANN}/{f}/bits.json'
            d = json.load(open(path))
            for byte, bits in carry.items():
                cur = d.get(byte)
                if cur is None:
                    cur = {} if f.startswith('hand/') else dict(ref.get(byte, {}))
                for b, t in bits.items():
                    cur[b] = t
                d[byte] = dict(sorted(cur.items(), key=lambda kv: -int(kv[0])))
            open(path, 'w').write(json.dumps(d, indent=1, ensure_ascii=False) + '\n')
    for byte, bits in sorted(carry.items()):
        print('  %s: bits %s' % (byte, ''.join(sorted(bits, reverse=True))))


if __name__ == '__main__':
    main()
