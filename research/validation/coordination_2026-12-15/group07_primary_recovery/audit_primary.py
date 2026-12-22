#!/usr/bin/env python3
"""Read-only audit of the nine Group07 original evidence archives; no ECU execution."""
import argparse
import collections
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import zipfile


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def members(z):
    names = z.namelist()
    require(len(names) == len(set(names)), 'duplicate ZIP member')
    require(z.testzip() is None, 'ZIP CRC failure')
    return set(names)


def records(data):
    reader = csv.DictReader(io.StringIO(data.decode('utf-8-sig')))
    require(reader.fieldnames and len(set(reader.fieldnames)) == len(reader.fieldnames), 'invalid CSV header')
    rows = list(reader)
    require(all(None not in row and all(v is not None for v in row.values()) for row in rows), 'ragged CSV')
    return rows


def audit_archive(raw, item):
    require(len(raw) == item['bytes'], 'archive length mismatch')
    require(digest(raw) == item['sha256'], 'archive SHA-256 mismatch')
    blob = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
    require(blob == item['gitBlob'], 'Git blob identity mismatch')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names = members(z)
        summary = json.loads(z.read('summary.json').decode('utf-8-sig'))
        result = dict(filename=item['filename'], sha256=digest(raw), gitBlob=blob,
                      bytes=len(raw), outerCrc=len(names), manifestChecks=0,
                      nestedIdentities=0, ownerStatus=summary['status'])
        if 'SHA256SUMS.txt' in names:
            manifest = {}
            for line in z.read('SHA256SUMS.txt').decode('utf-8-sig').splitlines():
                h, name = line.split(maxsplit=1)
                name = name.strip()
                require(name not in manifest, 'duplicate manifest entry')
                manifest[name] = h.lower()
            require(set(manifest) == names - {'SHA256SUMS.txt'}, 'manifest coverage mismatch')
            for name, h in manifest.items():
                require(digest(z.read(name)) == h, 'member SHA-256 mismatch: ' + name)
            result['manifestChecks'] = len(manifest)
        elif 'manifest.csv' in names:
            manifest = records(z.read('manifest.csv'))
            require(len(manifest) == len({r['file'] for r in manifest}), 'duplicate manifest entry')
            require({r['file'] for r in manifest} == names - {'manifest.csv'}, 'manifest coverage mismatch')
            for row in manifest:
                data = z.read(row['file'])
                require(len(data) == int(row['size']) and digest(data) == row['sha256'].lower(), 'member size/hash mismatch')
            result['manifestChecks'] = len(manifest)
        else:
            require(item['filename'].startswith('07_TCC_MAIN_OBS_01_'), 'unexpected missing inner manifest')
        if 'original_native.zip' in names:
            with zipfile.ZipFile(io.BytesIO(z.read('original_native.zip'))) as inner:
                inner_names = members(inner)
                require(inner_names == {'trace.csv', 'summary.json', 'full.log', 'runner.py'}, 'unexpected nested members')
                for name in inner_names:
                    require(name in names and inner.read(name) == z.read(name), 'nested member mismatch: ' + name)
                result['nestedIdentities'] = len(inner_names)
        if 'trace.csv' in names:
            rows = records(z.read('trace.csv'))
            events = collections.Counter(r['event'] for r in rows)
            require(dict(events) == summary['events'], 'event histogram mismatch')
            clocks = [int(r['clock']) for r in rows]
            require(all(a <= b for a,b in zip(clocks, clocks[1:])), 'clock order mismatch')
            q = [r for r in rows if r['event'] == 'ADC_RESULT_QUERY']
            result.update(traceRows=len(rows), adcQueries=len(q),
                          acquisitionIds=sum(bool(r['acquisition_id'].strip()) for r in q),
                          acquisitionClocks=sum(bool(r['acquisition_clock'].strip()) for r in q))
            pairs = [r for r in rows if r['event'] in ('MONITOR_IN','MONITOR_OUT')]
            require(len(pairs)%2 == 0, 'unpaired monitor boundary')
            directions = collections.Counter()
            ratios = set()
            for a,b in zip(pairs[::2],pairs[1::2]):
                require(a['event']=='MONITOR_IN' and b['event']=='MONITOR_OUT' and int(a['clock'])<=int(b['clock']), 'monitor pair order')
                delta=int(b['filtered_ratio'])-int(a['filtered_ratio'])
                directions['up' if delta>0 else 'down' if delta<0 else 'hold']+=1
                ratios.add(int(a['ratio']))
            result.update(monitorPairs=len(pairs)//2, ratioInputs=sorted(ratios),
                          ratioDirections={k:directions[k] for k in ('up','down','hold')})
        return result


def audit(manifest, root, archive_dir=None):
    originals = manifest['originals']
    require(len(originals)==9 and len({r['filename'] for r in originals})==9, 'expected nine distinct original archives')
    require(len({r['path'] for r in originals})==9, 'duplicate destination')
    reports=[]
    for item in originals:
        name=item['filename']
        require(Path(name).name==name, 'invalid filename')
        if archive_dir is not None:
            candidates=[p for p in archive_dir.iterdir() if p.is_file() and re.fullmatch(re.escape(Path(name).stem)+r'(?:\(\d+\))?\.zip',p.name)]
            matches=[p for p in candidates if digest(p.read_bytes())==item['sha256']]
            require(matches, 'missing exact archive: '+name)
            path=sorted(matches)[0]
        else:
            path=(root/item['path']).resolve()
            require(path.is_relative_to(root.resolve()), 'archive path outside repository')
        reports.append(audit_archive(path.read_bytes(),item))
    keys=('outerCrc','manifestChecks','nestedIdentities','traceRows','adcQueries','acquisitionIds','acquisitionClocks','monitorPairs')
    totals={key:sum(r.get(key,0) for r in reports) for key in keys}
    for key,old in [('outerCrc','outerMembersCRC'),('manifestChecks','memberManifestChecks'),('nestedIdentities','nestedMemberIdentities')]:
        require(totals[key]==manifest['checks'][old],'historical aggregate mismatch: '+key)
    ratios=sorted({v for r in reports for v in r.get('ratioInputs',[])})
    directions={k:sum(r.get('ratioDirections',{}).get(k,0) for r in reports) for k in ('up','down','hold')}
    return dict(status='ARCHIVE_AUDIT_PASS',archiveCount=len(reports),totalBytes=sum(r['bytes'] for r in reports),totals=totals,
                ratioInputs=ratios,ratioDirections=directions,archives=reports,
                newNativeExecutions=0,additiveGlobalCoverage=0,
                scope='Integrity and recorded observations only; preserve each ownerStatus; no acquisition, physical or functional qualification.')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest',type=Path,default=Path(__file__).with_name('PUBLICATION_MANIFEST.json'))
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[3])
    parser.add_argument('--archive-dir',type=Path,help='Alternative local folder with original ZIPs (including numbered duplicates)')
    args=parser.parse_args()
    try:
        result=audit(json.loads(args.manifest.read_text(encoding='utf-8-sig')),args.root,args.archive_dir)
        print(json.dumps(result,indent=2))
    except (ValueError,KeyError,OSError,zipfile.BadZipFile) as exc:
        print(json.dumps({'status':'ARCHIVE_AUDIT_FAIL','error':str(exc)}),file=sys.stderr)
        return 1
    return 0


if __name__=='__main__':
    sys.exit(main())
