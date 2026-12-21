"""Replay a bounded, already-qualified register suite to verify report integration only."""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

PINS = (
    ('s', 'afa7bdb4043e2b3341a329a5c1bcca48dba3304e', 'f5c4cfb51094d65720a95ce361888025dac3b65c', 'source/cpu16sim.py'),
    ('s', 'afa7bdb4043e2b3341a329a5c1bcca48dba3304e', 'eb61ab99665496de6c06d94efd42b32c1cb49e58', 'source/cpu16frames.py'),
    ('s', 'afa7bdb4043e2b3341a329a5c1bcca48dba3304e', '9da4a5068bda97cd35f7b0f7556c166edeee2085', 'source/cpu16.py'),
    ('s', 'afa7bdb4043e2b3341a329a5c1bcca48dba3304e', '63f0b9ba88564ec65ea8768e58d8545180a14047', 'source/cpu16_isa.json'),
    ('s', '6f97cc22f0b00ac8c9cd21c15f5dfc1bd760270f', '5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14', 'reference.json'),
    ('b', 'f3a6bb5b35557182c15a2da735d9dd6bbf085489', '6026464906b99af6c99742e3bafe23f0bf87aa55', 'cpu16_nominal_completion.py'),
    ('b', '4086a7128418e743ff876f2b68b744a0e62e6a01', '1603720d7ebc68b8d225f24caadd801f88e8c5a2', 'cpu16_nominal_completion_test.py'),
    ('b', '8cb9069bdce3f0a48e8bd607060e12e2c860d8d4', '04b7b6d9eacd4044f76982d1cce62c61478a2dde', 'register.py'),
    ('b', 'b380581b434eb24f6cc5a66b49d962d91b63e6e1', '91ea6999c119348e4648e6aefb936b2964d8c565', 'aggregate.mjs'),
    ('b', '378c5edce2b92030c624cc09abd72e34613b4327', 'a4490ded25ff4ff0b3e6495d2fe261caf257ff50', 'baseline.json'),
)


def blob(data):
    return hashlib.sha1(('blob '+str(len(data))+'\0').encode()+data).hexdigest()


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def extract(repos, root):
    for repo, commit, expected, filename in PINS:
        git = ['git', '-C', str(repos[repo])]
        if subprocess.run(git+['cat-file', '-e', expected], capture_output=True).returncode:
            subprocess.run(git+['fetch', 'origin', commit], check=True)
        data = subprocess.check_output(git+['cat-file', 'blob', expected])
        require(blob(data)==expected, 'blob mismatch: '+filename)
        dst = root/filename
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(data)
        print('VERIFIED', filename, expected, flush=True)


def execute(tag, command, report):
    proc = subprocess.run(command, capture_output=True)
    (report/(tag+'.stdout.json')).write_bytes(proc.stdout)
    (report/(tag+'.stderr.log')).write_bytes(proc.stderr)
    with (report/'exit_codes.txt').open('a', encoding='utf-8') as out:
        out.write(f'{tag}={proc.returncode}\n')
    require(proc.returncode==0, tag+' failed; see captured logs')
    return json.loads(proc.stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sbec3', required=True, type=Path)
    parser.add_argument('--bench', required=True, type=Path)
    parser.add_argument('--report', required=True, type=Path)
    args = parser.parse_args()
    report = args.report.resolve()
    report.mkdir(parents=True, exist_ok=True)
    root = report.parent/'exact'
    require(shutil.which('node'), 'Node.js not found')
    extract({'s':args.sbec3.resolve(),'b':args.bench.resolve()}, root)
    test = execute('collector_test',[sys.executable,str(root/'cpu16_nominal_completion_test.py')],report)
    require(test['status']=='PASS' and test['checks']==3302, 'collector test result')
    raw = execute('register',[sys.executable,str(root/'register.py'),'--source',str(root/'source'),'--reference',str(root/'reference.json')],report)
    require((raw['status'],raw['forms'],raw['instructionSteps'],raw['assertions'],raw['nominalClt'])==('PASS',49,392,3142,784), 'register report result')
    require(len(raw['completedByForm'])==49 and all(row['completed']==8 for row in raw['completedByForm']), 'per-form histogram')
    baseline = json.loads((root/'baseline.json').read_bytes())
    expected = [r for r in baseline['reports'] if r['runId']=='ordinary-register']
    require(len(expected)==1, 'historical baseline identity')
    expected = expected[0]
    # Historical IDs are reused only for an equality check; this replay is not added to the register.
    admission = {k:expected[k] for k in ('runId','evidenceId','referenceId')}
    admission.update(exitCode=0, runnerBlob=PINS[7][2], collectorBlob=PINS[5][2])
    (report/'admission.json').write_text(json.dumps(admission,indent=2)+'\n',encoding='utf-8')
    normalized = execute('normalize',['node',str(root/'aggregate.mjs'),'--completed-report',str(root/'reference.json'),str(report/'register.stdout.json'),str(report/'admission.json')],report)
    require(normalized['test']['checks']==3791 and normalized['completionTest']['checks']==640, 'JS qualification result')
    require(normalized['normalized']==expected, 'normalized report differs from historical evidence')
    baseline['reports'] = [normalized['normalized'] if r['runId']=='ordinary-register' else r for r in baseline['reports']]
    smoke_input = report/'smoke_aggregate_input.json'
    smoke_input.write_text(json.dumps(baseline,indent=2)+'\n',encoding='utf-8')
    aggregated = execute('aggregate',['node',str(root/'aggregate.mjs'),str(smoke_input)],report)['result']
    require((aggregated['coveredCount'],aggregated['remainingCount'],aggregated['completed'],aggregated['nominalClt'],aggregated['observedClt'])==(99,694,14076,34728,None), 'aggregate baseline mismatch')
    result = {'status':'PASS','verifiedBlobs':len(PINS),'collectorChecks':3302,'completionImportChecks':640,'registerReplaySteps':392,'histogramForms':49,'historicalAggregateForms':99,'newUniqueCoverage':0,'observedClt':None,'scope':'Reporting integration replay only'}
    (report/'summary.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result), flush=True)


if __name__=='__main__':
    main()
