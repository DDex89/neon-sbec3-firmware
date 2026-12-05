"""Exercise the published snapshot verifier CLI on disposable copies."""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from verify_cal81_snapshot import PINS, ROOT


def main():
    source = ROOT / 'docs/research/cal81'
    script = ROOT / 'tools/verify_cal81_snapshot.py'
    checks = []
    with tempfile.TemporaryDirectory() as tmp:
        directory = Path(tmp)
        for name, pin in PINS.items():
            shutil.copyfile(source / name, directory / name)
            assert hashlib.sha256((directory / name).read_bytes()).hexdigest() == pin

        def run(name, expected, broken=None):
            before = {p.name: p.read_bytes() for p in directory.iterdir()}
            result = subprocess.run([sys.executable, str(script), str(directory)], capture_output=True)
            assert result.returncode == expected, (name, result.stderr, result.stdout)
            assert not result.stderr, (name, result.stderr)
            report = json.loads(result.stdout)
            assert report['pass'] == (expected == 0)
            if broken:
                assert not report['files'][broken]['match'] and report['errors']
                assert 'geometry' not in report and 'ledger_items' not in report
            else:
                assert all(f['match'] for f in report['files'].values())
                assert report['ledger_items'] == 424 and report['canonical_ids'] == 37 and report['curated_ids'] == 121
                assert report['geometry']['pass'] and report['envelope']['pass'] and report['non_id_xml_equal']
            assert before == {p.name: p.read_bytes() for p in directory.iterdir()}
            checks.append(name)

        run('intact snapshot', 0)
        for name in PINS:
            target = directory / name
            original = target.read_bytes()
            target.write_bytes(original + b'\n')
            run('changed ' + name, 1, name)
            target.unlink()
            run('missing ' + name, 1, name)
            target.write_bytes(original)
        run('restored snapshot', 0)
    print(json.dumps({'passed': len(checks), 'checks': checks}, sort_keys=True))


if __name__ == '__main__':
    main()
