"""Historical record (2026-12-12): identity-model regression of the 05269854 XDFs as they stood that day.

It pins the SHA-256 of a generated candidate of 2026-12-12 that was never committed, and its structure checks
(one extra table, 423/424 ledger entries) describe that candidate, so it no longer runs against the files in
this repository and is kept only as the record of that review. For the current state use
tools/test_research_xdf_current_05269854.py (docs/en/05269854-generated-xdf-candidate.md, "Checks").
"""
import argparse, json, hashlib, re, random
import copy
from pathlib import Path
from xml.etree import ElementTree as ET
parser=argparse.ArgumentParser(description="Historical (2026-12-12) read-only XDF identity-model regression; see the module docstring.")
for name in ("canonical", "curated", "generated", "geometry"):
    parser.add_argument(name, type=Path)
args=parser.parse_args()
G=args.generated
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(args.canonical)=='95009d634b8a7d3b9b480c3eaf80d45f25aebcd32f473e9c25d60d08b0d1043b'
assert sha(args.curated)=='335a0922a360dfa05a284bed586a1c500a794646eee898c90eb74ee515f6f0b8'
assert sha(args.geometry)=='5eb3fd7355cf55c90aade1cfc31db3e199dd9991855d007412b7fdc7780dbe7e'
assert sha(G)=='ad4e29470fb3ea59821b4b8630d846c1405b97402608a9c1208caeaba6f6d645'

def parse(root):
    items={}; ids=set()
    for item in root:
        if item.tag not in ('XDFTABLE','XDFCONSTANT','XDFFLAG'): continue
        id=int(item.get('uniqueid'),0)
        if id<=0 or id in ids: raise ValueError('duplicate or invalid source ID')
        ids.add(id)
        axis=item.find("XDFAXIS[@id='z']") if item.tag=='XDFTABLE' else item
        data=axis.findall('EMBEDDEDDATA')
        if len(data)!=1: raise ValueError('ambiguous embedded data')
        addr=int(data[0].get('mmedaddress'),0)
        if not 0<=addr<131072: raise ValueError('address outside stock profile')
        key=f'{item.tag}:{addr:05X}'
        if item.tag=='XDFFLAG':
            mask=int(item.findtext('mask'),0)
            if not 1<=mask<=255: raise ValueError('mask outside byte')
            key+=f':{mask:02X}'
        if key in items: raise ValueError('duplicate key')
        embedded=[]
        for a in (item.findall('XDFAXIS') if item.tag=='XDFTABLE' else [item]):
            for e in a.findall('EMBEDDEDDATA'):
                embedded.append((a.get('id','value'),sorted(e.attrib.items())))
        # Deliberately do not fingerprint descriptions, label presentation, or IDs.
        # Preserve compared embedded geometry and formula metadata as review guards.
        signature=json.dumps([sorted(embedded),[sorted(m.attrib.items()) for m in item.iter('MATH')]],separators=(',',':'))
        items[key]={'id':id,'title':item.findtext('title'),'signature':hashlib.sha256(signature.encode()).hexdigest()}
    return items

KEY=re.compile(r'^(?:XDF(?:TABLE|CONSTANT):[0-9A-F]{5}|XDFFLAG:[0-9A-F]{5}:[0-9A-F]{2})$')
HEX=re.compile(r'^[0-9a-f]{64}$')
def validate(ledger):
    if set(ledger)!={'schema','profile','entries','high_water'} or ledger['schema']!=1 or ledger['profile']!='05269854-research-model': raise ValueError('ledger schema')
    entries=ledger['entries']; ids=set()
    if not isinstance(entries,dict): raise ValueError('entries type')
    for key,r in entries.items():
        if not KEY.fullmatch(key) or int(key.split(':')[1],16)>=131072 or (key.startswith('XDFFLAG:') and int(key.split(':')[2],16)==0): raise ValueError('key')
        if set(r)!={'id','signature','active'} or type(r['id']) is not int or r['id']<=0 or r['id'] in ids or type(r['active']) is not bool or not HEX.fullmatch(r['signature']): raise ValueError('record')
        ids.add(r['id'])
    if type(ledger['high_water']) is not int or ledger['high_water']!=max(ids,default=0): raise ValueError('high water')
    return ledger

def update(ledger, items):
    validate(ledger)
    out=json.loads(json.dumps(ledger)); entries=out['entries']
    for key,r in entries.items():
        if key in items and r['signature']!=items[key]['signature']: raise ValueError('same-key metadata drift')
        r['active']=key in items
    for key in sorted(set(items)-set(entries)):
        out['high_water']+=1
        entries[key]={'id':out['high_water'],'signature':items[key]['signature'],'active':True}
    return validate(out)

def load(s):
    def unique(pairs):
        result={}
        for k,v in pairs:
            if k in result: raise ValueError('duplicate JSON field')
            result[k]=v
        return result
    return validate(json.loads(s,object_pairs_hook=unique))

def initial(items):
    return validate({'schema':1,'profile':'05269854-research-model','entries':{k:{'id':v['id'],'signature':v['signature'],'active':True} for k,v in items.items()},'high_water':max(v['id'] for v in items.values())})

A,B,C=[parse(ET.parse(x).getroot()) for x in [args.canonical,args.curated,G]]
M=json.loads(args.geometry.read_text())
expected={'XDFTABLE:'+format(int(t['embedded']['z']['address'],16),'05X') for t in M['tables']}
extra=set(k for k in C if k.startswith('XDFTABLE:'))-expected
assert len(extra)==1 and expected <= C.keys()
# Diagnostic identity model excludes the extra node; strict geometry gate is not modified.
D={k:v for k,v in C.items() if k not in extra}
base=initial(B); result=update(base,D); full=update(base,C)
assert len(result['entries'])==423 and len(full['entries'])==424
ids=lambda l:{k:v['id'] for k,v in l['entries'].items()}
signature=lambda k:hashlib.sha256(k.encode()).hexdigest()
checks=[]
def good(name,condition):
    assert condition,name; checks.append(name)
def rejects(name,fn):
    try:fn()
    except (ValueError,TypeError,KeyError): checks.append(name); return
    raise AssertionError(name)
clone=lambda x:json.loads(json.dumps(x))
good('canonical 37 IDs retained',all(ids(result)[k]==v['id'] for k,v in A.items()))
good('curated 121 IDs retained',all(ids(result)[k]==v['id'] for k,v in B.items()))
good('423 unique ledger IDs',len(set(ids(result).values()))==423)
good('424 unique diagnostic full IDs',len(set(ids(full).values()))==424)
good('shared 121 storage/formula fingerprints unchanged',all(C[k]['signature']==v['signature'] for k,v in B.items()))
good('JSON roundtrip',load(json.dumps(result))==result)
good('reload and repeat idempotence',update(load(json.dumps(result)),D)==result)
for seed in range(32):
    rows=list(D.items()); random.Random(seed).shuffle(rows)
    assert update(base,dict(rows))==result
checks.append('32 permutations stable')
key=next(k for k in D if k not in B); missing={k:v for k,v in D.items() if k!=key}
retired=update(result,missing)
good('retirement preserves ID and marks inactive',ids(retired)==ids(result) and not retired['entries'][key]['active'])
good('reactivation restores ledger',update(retired,D)==result)
new={f'XDFTABLE:{x:05X}':{'signature':signature(str(x))} for x in range(64) if f'XDFTABLE:{x:05X}' not in D}
expanded=update(retired,missing|new)
good('64 synthetic additions no reserved reuse',len(new)==64 and all(ids(expanded)[k]==v for k,v in ids(retired).items()) and len(set(ids(expanded).values()))==487)
good('restore after additions',update(expanded,D|new)['entries'][key]['id']==ids(result)[key])
bad=clone(D); bad[key]['signature']='0'*64
rejects('same-key storage/formula drift',lambda:update(result,bad))
bad=clone(result); bad['high_water']-=1
rejects('high-water rollback',lambda:validate(bad))
bad=clone(result); ks=list(bad['entries']); bad['entries'][ks[1]]['id']=bad['entries'][ks[0]]['id']
rejects('duplicate ID in persisted ledger',lambda:validate(bad))
bad=clone(result); bad['schema']=2
rejects('unknown schema',lambda:validate(bad))
bad=clone(result); bad['profile']='other'
rejects('wrong profile',lambda:validate(bad))
rejects('duplicate JSON field',lambda:load('{"schema":1,"schema":1}'))
bad=clone(result); bad['entries'][ks[0]]['active']=1
rejects('nonboolean active state',lambda:validate(bad))
bad=clone(result); bad['entries'][ks[0]]['signature']='invalid'
rejects('malformed review fingerprint',lambda:validate(bad))
bad=clone(result); bad['entries'][ks[0]]['id']=True
rejects('boolean ID',lambda:validate(bad))
root=ET.parse(args.curated).getroot()
node=next(n for n in root if n.tag=='XDFTABLE')
r=copy.deepcopy(root); r.append(copy.deepcopy(node))
rejects('duplicate source item ID',lambda:parse(r))
r=copy.deepcopy(root); n=copy.deepcopy(node); n.set('uniqueid','0xFFFF'); r.append(n)
rejects('duplicate source identity',lambda:parse(r))
bad=clone(result); bad['entries']['XDFTABLE:20000']=bad['entries'].pop(ks[0])
rejects('out of profile address',lambda:validate(bad))
print(json.dumps({'inputs':{'canonical':len(A),'curated':len(B),'actual_generated':len(C)},'known_model':len(D),'diagnostic_full_model':len(C),'tests_passed':len(checks),'checks':checks,'permutations':32,'synthetic_additions':len(new),'retired':sum(not v['active'] for v in retired['entries'].values()),'id_high_water':result['high_water'],'strict_extra_count':len(extra),'published_files_modified':False},indent=2))
