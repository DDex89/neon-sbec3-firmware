"""Verify pinned offline synthetic B04 components and replay four regressions."""
from hashlib import sha1
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
PINS = {
    'b04_adc_model.py': 'ffd95089fb27e6ff3bcbd170aac37f2cd58b1153',
    'b04_temperature_source.py': '64a99d306079b52247da6e986577f9fba73aa503',
    'b04_analog_observation.py': 'e42e3a983a42488bfc614322f28e536342b22a76',
    'test_b04_adc_model.py': '25c54f7faecc5670fd0901798ffda527b373299f',
    'test_b04_analog_observation.py': '60af4ede463583671f8eaf3d7a0584b2ce3b4c0c',
    'test_b04_source_composition.py': '094068ebd6da4fcab22e82832f226488ed1c7280',
    'b04_offline_capture_record.py': '01b9a6aacfec447441f30f061bd1a9ab71afe42e',
}
EXPECTED = {
    'test_b04_adc_model.py': (288, 16128),
    'test_b04_analog_observation.py': (1458, 17496),
    'test_b04_source_composition.py': (24, 3888),
    'b04_offline_capture_record.py': (972, 9720),
}


def run():
    for filename, expected in PINS.items():
        data = (ROOT / filename).read_bytes()
        actual = sha1(b'blob ' + str(len(data)).encode('ascii') + b'\0' + data).hexdigest()
        if actual != expected:
            raise ValueError('blob mismatch: ' + filename)
    reports = {}
    for filename, expected in EXPECTED.items():
        proc = subprocess.run([sys.executable, '-B', str(ROOT / filename)],
                              cwd=ROOT, check=True, capture_output=True, text=True, timeout=60)
        report = json.loads(proc.stdout)
        if (report['histories'], report['assertions']) != expected:
            raise ValueError('unexpected totals: ' + filename)
        if sum(report['counts'].values()) != report['assertions']:
            raise ValueError('predicate subtotal mismatch: ' + filename)
        reports[filename] = report
    return dict(status='PASS', python=sys.version.split()[0], pinned_files=len(PINS),
                suites=len(reports), histories=sum(r['histories'] for r in reports.values()),
                assertions=sum(r['assertions'] for r in reports.values()), reports=reports)


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True))
