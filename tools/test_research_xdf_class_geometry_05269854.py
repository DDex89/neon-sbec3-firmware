"""Class-aware geometry regression; reads an existing research XDF, never edits it."""
import argparse
import copy
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from research_xdf_class_geometry_05269854 import compare_classes
from research_xdf_geometry_05269854 import compare


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('xdf', type=Path)
    args = p.parse_args()
    d = Path(__file__).resolve().parents[1] / 'docs/en'
    manifest = json.loads((d/'05269854-calibration-discovery-24-geometry.json').read_text(encoding='utf-8'))
    layout = json.loads((d/'05269854-calibration-discovery-21-layout.json').read_text(encoding='utf-8'))
    root = ET.parse(args.xdf).getroot()
    checks = []

    def check(name, tree, want):
        result = compare_classes(tree, manifest, layout)
        assert result['pass'] == want, (name, result)
        checks.append(name)

    def mutate(name, fn):
        tree = copy.deepcopy(root)
        node = next(n for n in tree.findall('XDFTABLE') if n.findtext('title') == 'CondList2FF1')
        fn(tree, node)
        check(name, tree, False)

    check('actual full research XDF', root, True)
    assert not compare(root, manifest)['pass']
    checks.append('legacy table-only strict gate unchanged')
    mutate('missing separate member', lambda t, n: t.remove(n))
    mutate('duplicate separate member', lambda t, n: t.append(copy.deepcopy(n)))
    mutate('unknown title', lambda t, n: setattr(n.find('title'), 'text', 'Unknown'))
    for k, v in [('mmedaddress', '0x0'), ('mmedelementsizebits', '16'),
                 ('mmedrowcount', '5'), ('mmedcolcount', '3'), ('mmedtypeflags', '1'),
                 ('mmedmajorstridebits', '40'), ('mmedminorstridebits', '16')]:
        mutate('wrong '+k, lambda t, n, k=k, v=v: n.find("XDFAXIS[@id='z']/EMBEDDEDDATA").set(k, v))
    mutate('wrong raw equation', lambda t, n: n.find("XDFAXIS[@id='z']/MATH").set('equation', 'X+1'))
    mutate('wrong axis count', lambda t, n: setattr(n.find("XDFAXIS[@id='x']/indexcount"), 'text', '5'))
    mutate('wrong label index', lambda t, n: n.find("XDFAXIS[@id='y']/LABEL").set('index', '9'))
    mutate('duplicate axis', lambda t, n: n.append(copy.deepcopy(n.find("XDFAXIS[@id='z']"))))
    mutate('unexpected embedded axis', lambda t, n: ET.SubElement(n.find("XDFAXIS[@id='x']"), 'EMBEDDEDDATA', mmedaddress='0x0'))
    mutate('unknown extra', lambda t, n: t.append(ET.fromstring('<XDFTABLE><title>unknown</title><XDFAXIS id="x"/><XDFAXIS id="y"/><XDFAXIS id="z"><EMBEDDEDDATA mmedaddress="0x1"/></XDFAXIS></XDFTABLE>')))
    mutate('missing ordinary member', lambda t, n: t.remove(next(x for x in t.findall('XDFTABLE') if x is not n)))
    mutate('duplicate ordinary member', lambda t, n: t.append(copy.deepcopy(next(x for x in t.findall('XDFTABLE') if x is not n))))
    assert compare_classes(root, manifest, layout)['pass']
    checks.append('original XML remains valid')
    print(json.dumps({'passed': len(checks), 'checks': checks}, indent=2))


if __name__ == '__main__':
    main()
