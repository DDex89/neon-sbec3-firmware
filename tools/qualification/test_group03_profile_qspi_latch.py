"""Mutation tests on copies of stage 15 evidence. No model or ROM mutations."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
from verify_group03_profile_qspi_latch import verify, read_zip, catalogue, find_images, INDEX, ENABLED, sha256

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--rom-dir',type=Path,action='append',required=True)
    ap.add_argument('--summary',type=Path,required=True)
    args=ap.parse_args()
    found,_=find_images(args.rom_dir,catalogue())
    runs=json.loads(args.summary.read_text())['profiles']
    passed=0
    for pn in sorted(runs):
        ref=runs[pn]['archive']
        archive=args.summary.parent/ref['filename']
        if sha256(archive.read_bytes())!=ref['sha256']:
            raise ValueError('archive mismatch')
        r,o=read_zip(archive,'observations.json')
        image=found[pn][0]
        baseline=verify(image,pn,r,o)
        if baseline['status']!='PASS':
            raise ValueError(f'Unmodified evidence failed for {pn}')
        def reject(key,edit):
            obs=deepcopy(o)
            calls=[c for c in obs['calls'] if c['index']==INDEX]
            edit(obs,calls)
            result=verify(image,pn,r,obs)
            if result['status']!='FAIL' or result['checks'][key]:
                raise ValueError(f'{pn} accepted {key} mutation')
            print(pn,key,'rejected')
            return 1
        passed+=reject('write_chain',lambda obs,c:obs['writes'][1].update(requested=-1))
        passed+=reject('variant',lambda obs,c:obs['variants'][0].update(next_pc=-1))
        passed+=reject('snapshots',lambda obs,c:obs['calls'][0]['before'].update(mil=256))
        if pn in ENABLED:
            k=baseline['first_success']-1
            passed+=reject('threshold',lambda obs,c:c[k].update(carry=0))
            passed+=reject('duplicate',lambda obs,c:c[k+1].update(carry=0))
            passed+=reject('freeze_request',lambda obs,c:c[k].update(freeze_calls=0))
            passed+=reject('paths',lambda obs,c:obs['paths'][k].pop(1))
            passed+=reject('full_slots',lambda obs,c:c[7]['before']['pending'].__setitem__(0,183))
            passed+=reject('list_and_mil',lambda obs,c:c[k]['after'].update(mil=c[k]['before']['mil']))
        elif pn!='05269854':
            passed+=reject('control',lambda obs,c:c[0].update(carry=1))
    if passed!=29:
        raise ValueError(f'Incomplete test matrix {passed}')
    print('PASS',passed,'mutations rejected')

if __name__=='__main__':
    main()
