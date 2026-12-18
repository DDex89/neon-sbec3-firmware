"""Group 03 exact-ROM profile session constructor, qualification candidate.

No parent fallback, imports monkeypatch, ROM patching, reset or CPU stepping.
Use new_profile_session() rather than feeding caller-supplied equates to Bench.
Only the five explicitly catalogued identities are accepted.
"""
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from cpu16 import decode
from crank_cam_fixture import Bench, Timeline
from group03_input_ownership import own_inputs
from group03_session_factory_current import new_session

CATALOGUE = 'tools/qualification/group03_rom_catalogue.json'
CATALOGUE_SHA256 = 'c64f8478d1d3f03acc43864bccd811b2e1705382a49c3014b8384cd9d034be78'


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def git_blob(raw):
    return hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()


def require(test, message):
    if not test:
        raise ValueError(message)


def catalogue(root=ROOT):
    raw = (root / CATALOGUE).read_bytes()
    require(sha256(raw) == CATALOGUE_SHA256, 'catalogue digest mismatch')
    obj = json.loads(raw)
    require(obj['schema'] == 1, 'catalogue schema mismatch')
    return obj['profiles']


def unique_address(mapping, name):
    values = [int(k, 16) for k, v in mapping.items() if v == name]
    require(len(values) == 1, f'missing/ambiguous label: {name}')
    return values[0]


def source_label(text, name):
    hits = re.findall(r'^; ' + re.escape(name) + r' \(\$([0-9A-F]+)\)', text, re.M)
    require(len(hits) == 1, f'missing/ambiguous source label: {name}')
    return int(hits[0], 16)


@dataclass(frozen=True)
class RomProfile:
    part_number: str
    digest: str
    eq: tuple
    adc_mux: tuple
    raw_mux: tuple
    therm: tuple
    rf_addr: int
    fault_start: int
    fault_table: bytes
    fault_names: tuple
    source_kind: str

    def equates(self):
        result = dict(self.eq)
        result['__pn__'] = self.part_number
        if self.part_number == '05269854':
            result['__thermistor__'] = {'ThermistorHot': 0x4034, 'ThermistorCold': 0x4024}
        return result


def load_profile(image, part_number=None, *, root=ROOT):
    """Return immutable metadata from the exact FLASH, verified own source blobs."""
    require(type(image) in (bytes, bytearray), 'ROM must be plain bytes/bytearray')
    image = bytes(image)
    require(len(image) == 131072, 'invalid FLASH size')
    digest = sha256(image)
    profiles = catalogue(root)
    identities = [p for p, spec in profiles.items() if spec['sha256'] == digest and spec['size'] == len(image)]
    require(len(identities) == 1, 'unknown FLASH identity')
    pn = identities[0]
    require(part_number is None or part_number == pn, 'part number / FLASH mismatch')
    spec = profiles[pn]
    sources = {}
    for path, expected in spec['sources'].items():
        raw = (root / path).read_bytes()
        require(git_blob(raw) == expected, f'source blob mismatch: {path}')
        sources[Path(path).name] = raw.decode('utf-8')
    spans = spec['spans']
    contents = {}
    for name, s in spans.items():
        a, n = s['start'], s['length']
        require(0 <= a < a+n <= len(image), 'out-of-bounds span: ' + name)
        raw = image[a:a+n]
        require(sha256(raw) == s['sha256'], 'span digest mismatch: ' + name)
        contents[name] = raw

    if spec['metadata'] == 'own_port_annotations_owner_spans':
        require(json.loads(sources['stats.json'])['sha256'] == digest, 'port identity mismatch')
        eq = {}
        for addr, name in json.loads(sources['ram.json']).items():
            if addr.startswith('_'):
                continue
            a = int(addr, 16)
            require(0 <= a < 0x1000 and name not in eq, 'invalid/ambiguous port RAM symbol')
            eq[name] = a
        labels = json.loads(sources['labels.json'])
        adc = unique_address(labels, 'ReadAnalogInputs')
        rf = unique_address(labels, 'ReportFault')
        tables = json.loads(sources['tables.json'])
        for name in ('ThermistorHot', 'ThermistorCold'):
            addr = unique_address({k: v['name'] for k, v in tables['tables'].items()}, name)
            require(addr == spans[name]['start'], 'port thermistor label mismatch')
        special = tables['special']
        fa = unique_address({k: v['name'] for k, v in special.items()}, 'FaultTable')
        fault = special[f'{fa:04X}']
        require(fault['rows'] == 208 and fault['row_size'] == 10, 'port fault layout mismatch')
    else:
        bank0, bank1 = sources['bank0.asm'], sources['bank1.asm']
        eq = {n: int(v, 16) for n, v in re.findall(r'^(\w+)\s+equ\s+\$([0-9A-Fa-f]+)', sources['00_equates.asm'], re.M)}
        for name, address in spec.get('equate_overrides', {}).items():
            require(eq.get(name, address) == address, '854 equate conflict: ' + name)
            eq.setdefault(name, address)
        adc, rf = source_label(bank1, 'ReadAnalogInputs'), source_label(bank1, 'ReportFault')
        if pn == '05269854':
            # Exact-ROM static evidence: L1E088 reads row*10+$3505,
            # L1E0CE limits index to $CF; L1DF36 loads P-code at row+6.
            # Own source blob and full ROM are pinned above.
            require('L1E088:' in bank1 and 'L1E0CE:' in bank1, '854 fault loop missing')
            fa = 0x3505
            # Decode witnesses from this image, not from the family A parent.
            for addr, mn, field, value in (
                (0x1DF38, 'LDAB', 'ii', 10), (0x1DF3C, 'ADDD', 'ii', 6),
                (0x1DF44, 'LDX', 'jjkk', fa), (0x1E092, 'LDAB', 'ii', 10),
                (0x1E096, 'ADDD', 'jjkk', fa), (0x1E09E, 'ANDA', 'ff', 3),
                (0x1E0C6, 'LDD', 'ff', 6), (0x1E0D8, 'CMPA', 'ii', 0xCF)):
                ins = decode(image, addr)
                require(ins is not None and ins.mn == mn and dict(ins.vals).get(field) == value,
                        '854 fault table decode witness mismatch')
        else:
            m = re.search(r'; FaultTable \(\$([0-9A-F]+)\): 208 rows of 10 bytes', bank0)
            require(m is not None, 'missing source fault layout')
            fa = int(m[1], 16)
            for name in ('ThermistorHot', 'ThermistorCold'):
                require(source_label(bank0, name) == spans[name]['start'], 'source thermistor mismatch')

    require(adc == spans['adc_scan']['start'] and rf == spec['report_fault'] and
            fa == spans['fault_table']['start'], 'profile address mismatch')
    require('CamCrankCount689' in eq and 0 <= eq['CamCrankCount689'] < 0x1000, 'missing constructor RAM address')

    hits, a = [], adc
    stop = adc + spans['adc_scan']['length']
    for _ in range(80):
        ins = decode(image, a)
        require(ins is not None and a + ins.size <= stop, 'ADC scan decode exceeds verified span')
        a += ins.size
        if ins.mn in ('LDX', 'LDY') and ins.mode == 'IMM16':
            hits.append((ins.mn, (a & 0xF0000) | dict(ins.vals)['jjkk']))
        if len(hits) == 2:
            break
    require(a == stop and hits == [('LDX', spans['adc_masks']['start']),
                                  ('LDY', spans['adc_destinations']['start'])], 'ADC table pointers mismatch')
    masks, dests = contents['adc_masks'], contents['adc_destinations']
    require(len(masks) == 8 and len(dests) == 32, 'ADC table shape mismatch')
    names = {v: n for n, v in eq.items() if 0 <= v < 0x1000}
    mux, raw_mux = {}, {}
    for i, mask in enumerate(masks):
        for ch in (1, 2):
            off = i*4 + (ch-1)*2
            d = int.from_bytes(dests[off:off+2], 'big')
            if not mask:
                require(d == 0, 'inactive ADC selector has destination')
                continue
            if d:
                key = (ch, mask & 7)
                require(d < 0x1000 and key not in mux, 'invalid ADC destination/select')
                raw_mux[key] = d
                mux[key] = names.get(d, f'${d:04X}')
    require(len(mux) == 10, 'unexpected ADC mux count')

    therm = {}
    for name, count in [('ThermistorHot', 4), ('ThermistorCold', 7)]:
        raw = contents[name]
        require(len(raw) == 2+2*count and raw[0] == count, 'thermistor table shape mismatch')
        pts = tuple(zip(raw[2::2], raw[3::2]))
        require(all(x0<x1 and y0>y1 for (x0,y0),(x1,y1) in zip(pts,pts[1:])), 'thermistor ordering mismatch')
        therm[name] = pts
    table = contents['fault_table']
    require(len(table) == 2080, 'fault table shape mismatch')
    fault_names = {}
    for i in range(208):
        row = table[i*10:i*10+10]
        require(row[0] == i and all(c in '0123456789' for c in row[6:8].hex()), 'fault row id/BCD mismatch')
        addr = fa + 10*i
        code = int.from_bytes(row[6:8], 'big')
        fault_names[addr] = f'P{code:04X}' if code else f'row ${addr:04X} (blink {row[2]})'
    return RomProfile(pn, digest, tuple(eq.items()), tuple(mux.items()), tuple(raw_mux.items()),
                      tuple(therm.items()), rf, fa, table, tuple(fault_names.items()), spec['metadata'])


class _ProfileBench(Bench):
    """Constructor-only stock model with independently sourced metadata hooks."""
    def __init__(self, profile, **kwargs):
        self.rom_profile = profile
        require(sha256(kwargs['image']) == profile.digest and kwargs['eq'] == profile.equates(), 'profile/model mismatch')
        super().__init__(**kwargs)

    def _analog_profile(self, image, eq):
        return dict(self.rom_profile.adc_mux), {n: list(pts) for n, pts in self.rom_profile.therm}

    def _fault_profile(self, image, eq):
        return self.rom_profile.rf_addr, dict(self.rom_profile.fault_names)


def new_profile_session(data, part_number=None):
    """Construct an isolated host session; caller cannot provide symbolic metadata."""
    owned = own_inputs(data)
    require('eq' not in owned and 'image' in owned, 'caller equates forbidden / FLASH missing')
    require(type(owned['image']) in (bytes, bytearray), 'ROM must be plain bytes/bytearray')
    owned['image'] = bytes(owned['image'])
    profile = load_profile(owned['image'], part_number)
    owned['eq'] = profile.equates()
    return new_session(owned, lambda **kw: _ProfileBench(profile, **kw), Timeline)
