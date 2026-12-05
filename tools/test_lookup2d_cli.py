"""Standalone CLI integration tests; all observations are synthetic controls."""
import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent

def invoke(script, *args):
    return subprocess.run([sys.executable, str(TOOLS / script), *map(str, args)], capture_output=True, check=False)

def main():
    with tempfile.TemporaryDirectory() as directory:
        d = Path(directory)
        reference, obs = d / 'reference.jsonl', d / 'observations.jsonl'
        generated = invoke('lookup2d_reference_dataset.py', '--rows')
        assert generated.returncode == 0 and not generated.stderr
        reference.write_bytes(generated.stdout)
        rows = [json.loads(line) for line in generated.stdout.splitlines()]
        all_obs = [dict(fixture=r['fixture'], x=r['x'], actual=r['signed_expected']) for r in rows]
        knots = [v for r,v in zip(rows,all_obs) if r['category']=='knot']
        def encode(vals):
            return ''.join(json.dumps(v)+'\n' for v in vals).encode('utf-8')
        cases = []
        def run(name, data, code, *, knot=False, errors=None, count=None, ref=reference):
            obs.write_bytes(data)
            p = invoke('lookup2d_compare.py',ref,obs,*(['--knots-only'] if knot else []))
            if p.returncode != code:
                raise AssertionError(f'{name}: expected exit {code}, got {p.returncode}')
            if code in (0,1):
                assert not p.stderr
                j=json.loads(p.stdout)
                assert j['cases']==count and j['mismatches']==errors
                assert len(j['errors'])==errors and j['provenance']=='not assessed by this comparator'
            else:
                assert not p.stdout and p.stderr and b'Traceback' not in p.stderr
            cases.append(name)
        run('full agreement',encode(all_obs),0,count=8192,errors=0)
        run('knot agreement',encode(knots),0,knot=True,count=284,errors=0)
        shuffled=all_obs.copy(); random.Random(78).shuffle(shuffled)
        run('shuffled agreement',encode(shuffled),0,count=8192,errors=0)
        run('CRLF observations',encode(knots).replace(b'\n',b'\r\n'),0,knot=True,count=284,errors=0)
        changed=[dict(v) for v in knots]
        for v in changed[:28]: v['actual'] += -1 if v['actual']==127 else 1
        run('28 artificial differences',encode(changed),1,knot=True,count=284,errors=28)
        run('missing row',encode(knots[:-1]),2,knot=True)
        run('duplicate row',encode(knots+[knots[0]]),2,knot=True)
        run('full data in knot-only mode',encode(all_obs),2,knot=True)
        run('malformed JSON',b'not JSON\n',2)
        run('invalid UTF-8',b'\xff\n',2)
        run('empty data',b'',2)
        run('noninteger observation',encode([dict(knots[0],actual=1.5)]),2,knot=True)
        run('out-of-range observation',encode([dict(knots[0],actual=128)]),2,knot=True)
        wrong=d/'wrong.jsonl'; wrong.write_bytes(generated.stdout+b'\n')
        run('different reference digest',encode(knots),2,knot=True,ref=wrong)
        # The JSON format must have exactly one occurrence of every field.
        first=encode(knots[:1]).replace(b'{',b'{"actual": 0, ',1)
        run('duplicate JSON field',first+encode(knots[1:]),2,knot=True)
        print(json.dumps({'passed':len(cases),'cases':cases},sort_keys=True))

if __name__=='__main__':
    main()
