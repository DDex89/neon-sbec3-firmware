"""Read-only full-geometry checks; mutations apply only to in-memory XML copies."""
import argparse
import copy
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from research_xdf_full_geometry_05269854 import BASE, TITLE, check


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('xdf', type=Path)
    args = p.parse_args()
    root = ET.parse(args.xdf).getroot()
    tables = json.loads((BASE/'05269854-calibration-discovery-24-geometry.json').read_text(encoding='utf-8'))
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
    print(json.dumps({'passed':len(checks),'checks':checks},indent=2))


if __name__ == '__main__':
    main()
