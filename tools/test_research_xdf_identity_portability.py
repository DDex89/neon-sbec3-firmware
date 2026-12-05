"""Synthetic ledger portability checks; no ROM, XDF seed, or emulator required."""
import json, hashlib, tempfile, copy
from pathlib import Path
from xml.etree import ElementTree as ET
import research_xdf_identity as h

def make(n):
    root=ET.Element('XDFFORMAT')
    for i in range(n):
        kind=['XDFTABLE','XDFCONSTANT','XDFFLAG'][i%3]
        item=ET.SubElement(root,kind,uniqueid=hex(i+1))
        ET.SubElement(item,'title').text=f'Synthetic item {i} \u2014 \u00b0C'
        target=ET.SubElement(item,'XDFAXIS',id='z') if kind=='XDFTABLE' else item
        ET.SubElement(target,'EMBEDDEDDATA',mmedaddress=hex(0x100+i),mmedelementsizebits='8')
        ET.SubElement(target,'MATH',equation='X+1')
        if kind=='XDFFLAG': ET.SubElement(item,'mask').text='0x01'
    return root

def identity(root): return {k:(i,s) for k,(_,i,s) in h.items(root).items()}
root=make(424); seed_items=h.items(make(121)); current=h.items(root)
seed=h.validate(dict(profile=h.PROFILE,seed=h.SEED_SHA256,high_water=max(v[1] for v in seed_items.values()),entries={k:dict(id=v[1],signature=v[2],active=True) for k,v in seed_items.items()}))
ledger=h.assign(seed,current,seed)
checks=[]
def check(name,ok):
    assert ok,name; checks.append(name)
check('424 unique entries',len(ledger['entries'])==424 and len({v['id'] for v in ledger['entries'].values()})==424)
check('121 seed reservations preserved',all(ledger['entries'][k]==v for k,v in seed['entries'].items()))
check('repeat assignment stable',h.assign(ledger,current,seed)==ledger)
reordered=copy.deepcopy(root); reordered[:]=list(reversed(list(reordered)))
check('reordered XML items stable',h.assign(seed,h.items(reordered),seed)==ledger)
attrs=copy.deepcopy(root)
for n in attrs.iter():
    a=list(n.attrib.items()); n.attrib.clear(); n.attrib.update(reversed(a))
check('attribute ordering stable',identity(attrs)==identity(root))
raw=ET.tostring(root,encoding='utf-8',xml_declaration=True)
check('XML LF/CRLF identity stable',identity(ET.fromstring(raw.replace(b'\n',b'\r\n')))==identity(root))
canonical=json.dumps(ledger,sort_keys=True,indent=2)+'\n'
crlf=canonical.replace('\n','\r\n')
check('JSON LF/CRLF equivalent',h.validate(json.loads(crlf,object_pairs_hook=h.unique_fields))==ledger)
check('raw hashes distinguish line endings',hashlib.sha256(canonical.encode()).digest()!=hashlib.sha256(crlf.encode()).digest())
check('canonical JSON restores identical bytes',(json.dumps(json.loads(crlf),sort_keys=True,indent=2)+'\n')==canonical)
reduced=dict(current); key=next(k for k in current if k not in seed_items); del reduced[key]; retired=h.assign(ledger,reduced,seed)
check('retired reservation survives transfer',not retired['entries'][key]['active'] and retired['entries'][key]['id']==ledger['entries'][key]['id'])
check('reactivation restores ledger',h.assign(json.loads(json.dumps(retired)),current,seed)==ledger)
with tempfile.TemporaryDirectory() as d:
    def write(newline):
        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',newline=newline,dir=d,delete=False) as f:
            json.dump(ledger,f,sort_keys=True,indent=2); f.write('\n'); path=Path(f.name)
        return path.read_bytes()
    check('explicit LF bytes',write('\n')==canonical.encode())
    check('simulated CRLF bytes',write('\r\n')==crlf.encode())
print(json.dumps({'checks':checks,'passed':len(checks),'entries':len(ledger['entries']),'seed_entries':len(seed['entries']),'canonical_sha256':hashlib.sha256(canonical.encode()).hexdigest()},indent=2))
