#!/usr/bin/env python3
"""Regression checks for audit_primary; only temporary archive copies are modified."""
import argparse
import copy
import json
from pathlib import Path
import shutil
import tempfile
from audit_primary import audit, audit_archive, digest, require


def run(manifest, archive_dir):
    checks = []

    def check(name, predicate):
        require(predicate, name)
        checks.append(name)

    def rejected(name, function, expected):
        try:
            function()
        except (ValueError, OSError) as exc:
            require(expected in str(exc), name + ': unexpected error ' + str(exc))
            checks.append(name)
        else:
            raise AssertionError(name + ': unexpectedly accepted')

    reference = audit(manifest, Path('.'), archive_dir)
    check('all nine archive identities', reference['archiveCount'] == 9 and reference['totalBytes'] == 742226)
    check('all historical integrity counts', reference['totals'] == {
        'outerCrc':82,'manifestChecks':70,'nestedIdentities':28,'traceRows':20772,
        'adcQueries':1807,'acquisitionIds':0,'acquisitionClocks':0,'monitorPairs':809})
    check('ratio direction gap preserved', reference['ratioInputs'] == [255] and reference['ratioDirections'] == {'up':273,'down':0,'hold':536})
    check('original non-PASS verdicts preserved', sum(r['ownerStatus']=='BLOCKED_OR_FAIL' for r in reference['archives']) == 2)
    check('no new native credit', reference['newNativeExecutions']==reference['additiveGlobalCoverage']==0)
    with tempfile.TemporaryDirectory(prefix='group07-audit-') as d:
        root = Path(d)
        for item in manifest['originals']:
            src = next(p for p in archive_dir.glob('*.zip') if digest(p.read_bytes())==item['sha256'])
            dst = root/item['path']
            dst.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(src,dst)
        check('repository layout equals flat archive audit', audit(manifest,root)==reference)
        first = manifest['originals'][0]
        p = root/first['path']
        raw = p.read_bytes()
        p.write_bytes(raw[:-1])
        rejected('truncated archive rejected',lambda: audit(manifest,root),'length mismatch')
        p.write_bytes(bytes([raw[0]^1])+raw[1:])
        rejected('same-length altered archive rejected',lambda: audit(manifest,root),'SHA-256 mismatch')
        p.write_bytes(raw)
        p.unlink()
        rejected('missing archive rejected',lambda: audit(manifest,root),'No such file')
        p.write_bytes(raw)
        bad=copy.deepcopy(manifest)
        bad['originals'][0]['gitBlob']='0'*40
        rejected('incorrect Git blob rejected',lambda: audit(bad,root),'Git blob identity mismatch')
        bad=copy.deepcopy(manifest)
        bad['originals'][1]['filename']=first['filename']
        rejected('duplicate archive entry rejected',lambda: audit(bad,root),'distinct original archives')
        bad=copy.deepcopy(manifest)
        bad['originals'][0]['path']='../outside.zip'
        rejected('path outside root rejected',lambda: audit(bad,root),'outside repository')
        bad=copy.deepcopy(manifest)
        bad['checks']['outerMembersCRC']+=1
        rejected('incorrect aggregate rejected',lambda: audit(bad,root),'historical aggregate mismatch')
        check('original data restored after negative checks',audit(manifest,root)==reference)
    return {'status':'PASS','passed':len(checks),'checks':checks,'newNativeExecutions':0,'additiveGlobalCoverage':0}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest',type=Path,default=Path(__file__).with_name('PUBLICATION_MANIFEST.json'))
    parser.add_argument('--archive-dir',type=Path,required=True)
    args=parser.parse_args()
    print(json.dumps(run(json.loads(args.manifest.read_text(encoding='utf-8-sig')),args.archive_dir),indent=2))
