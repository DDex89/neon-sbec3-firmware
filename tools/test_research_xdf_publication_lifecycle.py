"""Native publication lifecycle test, using only a temporary synthetic XML seed."""
import hashlib
import json
import tempfile
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree as ET

import research_xdf_identity as h


def fixture(path, indices, seed=False):
    root = ET.Element('XDFFORMAT')
    for position, i in enumerate(indices):
        tag = ('XDFTABLE', 'XDFCONSTANT', 'XDFFLAG')[i % 3]
        node = ET.SubElement(root, tag, uniqueid=hex(1000 + 2*i if seed else position+1))
        ET.SubElement(node, 'title').text = 'Synthetic %d' % i
        axis = ET.SubElement(node, 'XDFAXIS', id='z') if tag == 'XDFTABLE' else node
        ET.SubElement(axis, 'EMBEDDEDDATA', mmedaddress=hex(4*i), mmedelementsizebits='8')
        ET.SubElement(axis, 'MATH', equation='X+1')
        if tag == 'XDFFLAG':
            ET.SubElement(node, 'mask').text = '0x01'
    ET.ElementTree(root).write(path, encoding='utf-8', xml_declaration=True)


def main():
    checks = []
    original_pin = h.SEED_SHA256
    with tempfile.TemporaryDirectory() as directory:
        d = Path(directory)
        seed, raw, ledger = d/'seed.xdf', d/'scratch.xdf', d/'ledger.json'
        fixture(seed, range(121), True)
        seed_bytes = seed.read_bytes()
        fixture(raw, range(424))
        try:
            h.publish(raw, d/'unqualified.xdf', ledger, seed, True)
        except ValueError as exc:
            assert str(exc) == 'curated seed hash mismatch'
        else:
            raise AssertionError('production seed guard accepted synthetic input')
        assert not ledger.exists() and raw.exists()
        checks.append('production seed guard rejects synthetic seed')
        # Test-only profile: the digest is checked normally, against synthetic bytes.
        # Never applied to real ECU or research XDF artifacts.
        with patch.object(h, 'SEED_SHA256', hashlib.sha256(seed_bytes).hexdigest()):
            def read():
                return json.loads(ledger.read_text(encoding='utf-8'))
            def ids(path):
                return {k: v[1] for k, v in h.items(ET.parse(path).getroot()).items()}
            def publish(name, indices, initialize=False):
                fixture(raw, indices)
                out = d/name
                h.publish(raw, out, ledger, seed, initialize)
                assert not raw.exists() and h.check(out, ledger, seed) == len(indices)
                assert not ledger.with_name(ledger.name+'.lock').exists()
                assert seed.read_bytes() == seed_bytes
                return out
            first = publish('first.xdf', list(range(424)), True)
            original = read()
            original_bytes = ledger.read_bytes()
            assert len(original['entries']) == 424 and len(set(ids(first).values())) == 424
            assert all(ids(first)[k] == uid for k, uid in ids(seed).items())
            checks.append('initial publication preserves 121 seed IDs and 424 unique IDs')
            assert b'\r' not in original_bytes and original_bytes.endswith(b'\n')
            checks.append('native ledger serialization is LF')
            second = publish('second.xdf', list(reversed(range(424))))
            assert ids(second) == ids(first) and ledger.read_bytes() == original_bytes
            checks.append('reordered regeneration preserves every ID and ledger byte')
            retired = publish('retired.xdf', list(range(423)))
            deleted = set(ids(first))-set(ids(retired))
            assert len(deleted) == 1
            key = deleted.pop()
            assert not read()['entries'][key]['active']
            assert read()['entries'][key]['id'] == original['entries'][key]['id']
            checks.append('retired ID remains reserved on disk')
            restored = publish('restored.xdf', list(range(424)))
            assert ids(restored) == ids(first) and ledger.read_bytes() == original_bytes
            checks.append('reactivation restores original allocation')
            fixture(raw, range(425))
            failed = d/'failed.xdf'
            link = h.os.link
            def refuse_output(source, destination, *args, **kwargs):
                if Path(destination) == failed:
                    raise OSError('synthetic output I/O failure')
                return link(source, destination, *args, **kwargs)
            with patch.object(h.os, 'link', side_effect=refuse_output):
                try:
                    h.publish(raw, failed, ledger, seed, False)
                except OSError as exc:
                    assert str(exc) == 'synthetic output I/O failure'
                else:
                    raise AssertionError('expected failure')
            after = read()
            assert not failed.exists() and raw.exists()
            assert not ledger.with_name(ledger.name+'.lock').exists()
            assert len(after['entries']) == 425 and after['high_water'] == original['high_water']+1
            assert all(after['entries'][k] == v for k,v in original['entries'].items())
            checks.append('failed output leaves only new reservation, no output or lock')
            after_bytes = ledger.read_bytes()
            h.publish(raw, failed, ledger, seed, False)
            assert h.check(failed, ledger, seed) == 425 and not raw.exists()
            assert ledger.read_bytes() == after_bytes
            checks.append('retry uses existing reservation without allocating extra ID')
            before = ledger.read_bytes()
            fixture(raw, range(425))
            tree = ET.parse(raw)
            next(tree.getroot().iter('MATH')).set('equation', 'X+2')
            tree.write(raw, encoding='utf-8', xml_declaration=True)
            try:
                h.publish(raw, d/'drift.xdf', ledger, seed, False)
            except ValueError as exc:
                assert 'geometry or formula changed' in str(exc)
            else:
                raise AssertionError('formula drift accepted')
            assert ledger.read_bytes() == before and not (d/'drift.xdf').exists()
            assert not ledger.with_name(ledger.name+'.lock').exists()
            checks.append('formula drift rejected without changing ledger')
        assert h.SEED_SHA256 == original_pin and seed.read_bytes() == seed_bytes
        checks.append('production digest restored; synthetic seed unchanged')
    print(json.dumps({'passed':len(checks), 'checks':checks}, sort_keys=True))


if __name__ == '__main__':
    main()
