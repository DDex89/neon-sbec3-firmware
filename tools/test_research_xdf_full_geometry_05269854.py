"""Read-only full-geometry checks; mutations apply only to in-memory XML copies."""
import argparse
import copy
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from research_xdf_full_geometry_05269854 import BASE, ROM, SPECIALS, TITLE, check
from research_xdf_geometry_05269854 import load_manifest


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('xdf', type=Path)
    args = p.parse_args()
    root = ET.parse(args.xdf).getroot()
    tables = load_manifest()  # the recorded manifest with its recorded corrections
    layout = json.loads((BASE/'05269854-calibration-discovery-21-layout.json').read_text(encoding='utf-8'))
    positive = check(root, tables, layout)
    assert positive['pass'] and not positive['ordinary']['pass']
    checks = ['full research geometry accepted, original ordinary gate still fails']

    def reject(name, mutate):
        candidate = copy.deepcopy(root)
        node = next(t for t in candidate.findall('XDFTABLE') if t.findtext('title') == TITLE)
        axes = {a.get('id'): a for a in node.findall('XDFAXIS')}
        mutate(candidate, node, axes)
        assert not check(candidate, tables, layout)['pass'], name
        checks.append(name)

    reject('missing class node', lambda r,n,a: r.remove(n))
    reject('duplicate class node', lambda r,n,a: r.append(copy.deepcopy(n)))
    reject('unknown extra node', lambda r,n,a: r.append(ET.Element('XDFTABLE')))
    reject('wrong class title', lambda r,n,a: setattr(n.find('title'), 'text', 'Unknown'))
    for attr, val in [('mmedaddress','0x2FF3'), ('mmedelementsizebits','16'), ('mmedrowcount','5'), ('mmedcolcount','3'), ('mmedtypeflags','0x01'), ('mmedmajorstridebits','40')]:
        reject('wrong '+attr, lambda r,n,a: a['z'].find('EMBEDDEDDATA').set(attr,val))
    reject('wrong display count', lambda r,n,a: setattr(a['x'].find('indexcount'),'text','5'))
    reject('wrong label index', lambda r,n,a: a['y'].find('LABEL').set('index','9'))
    reject('wrong raw equation', lambda r,n,a: a['z'].find('MATH').set('equation','X+1'))
    reject('missing ordinary table', lambda r,n,a: r.remove(next(t for t in r.findall('XDFTABLE') if t is not n)))
    # declared structures outside the manifest (present in the generated candidate, absent in CAL81)
    titles = {t.findtext('title') for t in root.findall('XDFTABLE')}
    rom = ROM.read_bytes()
    for title, *_ in SPECIALS:
        if title not in titles:
            continue
        assert check(root, tables, layout, rom)['pass'], title
        def special(name, mutate, title=title):
            candidate = copy.deepcopy(root)
            node = next(t for t in candidate.findall('XDFTABLE') if t.findtext('title') == title)
            mutate(candidate, node, {a.get('id'): a for a in node.findall('XDFAXIS')})
            assert not check(candidate, tables, layout, rom)['pass'], name
            checks.append(name)
        special(title + ' duplicate', lambda r,n,a: r.append(copy.deepcopy(n)))
        special(title + ' wrong address', lambda r,n,a: a['z'].find('EMBEDDEDDATA').set('mmedaddress', '0x10'))
        special(title + ' wrong row count', lambda r,n,a: a['z'].find('EMBEDDEDDATA').set('mmedrowcount', '4'))
        special(title + ' wrong display count', lambda r,n,a: setattr(a['y'].find('indexcount'), 'text', '3'))
    # condition lists of the OBD monitor table (layout manifest records), optional like the structures
    monitor_lists = sorted(t for t in titles if t.startswith('CondList') and t != TITLE)
    if monitor_lists:
        title = monitor_lists[0]
        def mon(name, mutate):
            candidate = copy.deepcopy(root)
            node = next(t for t in candidate.findall('XDFTABLE') if t.findtext('title') == title)
            mutate(candidate, node, {a.get('id'): a for a in node.findall('XDFAXIS')})
            assert not check(candidate, tables, layout)['pass'], name
            checks.append(name)
        mon(title + ' duplicate', lambda r,n,a: r.append(copy.deepcopy(n)))
        mon(title + ' wrong row count', lambda r,n,a: a['z'].find('EMBEDDEDDATA').set('mmedrowcount', '3'))
        mon(title + ' wrong display count', lambda r,n,a: setattr(a['y'].find('indexcount'), 'text', '2'))
        mon(title + ' not in the manifest', lambda r,n,a: setattr(n.find('title'), 'text', 'CondList1234'))
        checks.append('%d monitor condition lists accepted' % len(monitor_lists))
    if any(t in titles for t, *_ in SPECIALS):
        broken = bytearray(rom); broken[0x3505 + 10 * 7] = 0
        assert not check(root, tables, layout, bytes(broken))['pass']
        checks.append('ROM evidence: FaultTable row index broken')
        broken = bytearray(rom); broken[0x1C77] = 0
        assert not check(root, tables, layout, bytes(broken))['pass']
        checks.append('ROM evidence: KnockRpmSteps not ascending')
    print(json.dumps({'passed':len(checks),'checks':checks},indent=2))


if __name__ == '__main__':
    main()
