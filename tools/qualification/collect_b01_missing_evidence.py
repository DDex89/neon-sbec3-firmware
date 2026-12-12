#!/usr/bin/env python3
"""Read-only collection of seven historical B01 result archives; no ROM execution."""
import argparse, hashlib, io, json, os, re, sys, tempfile, zipfile
from datetime import datetime, timezone
from pathlib import Path

TARGETS = {
 '09B': ('31633f4f56064b355b1223041f5e1685f0953b1d67c508850cf2a431b7465357', '09b'),
 '10A': ('d11d92b660082d0b44f2db83a2d6517822fa2c9142762e6dad2c5aa1931d214d', '10a'),
 '11B': ('512a8a533469da64ad7b74d5f12d18c47d0bedadd4680b4fd2ecd7b5fc09d6de', '11b'),
 '11C': ('b1960ff8b37f4d50b206330ba558062d4027fb538d7c327f8f1900ddab1fce19', '11c'),
 '12A': ('ddc174c5906868543875e5a839741883e25661290c1a6543737f684c03031163', '12a'),
 '12B': ('17ebd010349b1b08ba4168e50bed3a7c02861f2d1328dd9b1434bbf1aac868c1', '12b'),
 '12C': ('1827f0d719b50e2457816d58d6c0dac0008ce34e08c56b733bf9607d38265952', '12c'),
}
MAX_FILES=30000; MAX_HEADERS=30000; MAX_ZIPS=500; MAX_DEPTH=2; MAX_SIZE=64*1024*1024; MAX_READ=512*1024*1024

def sha(b): return hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--windows-home',type=Path,default=Path('/mnt/c/Users/HellF'))
 p.add_argument('--root',action='append',type=Path,default=[],help='Additional evidence folder, optional')
 p.add_argument('--output',type=Path,help='Defaults to Windows Desktop')
 a=p.parse_args(); out=a.output or a.windows_home/'Desktop'
 if not out.is_dir(): p.error(f'Output directory does not exist: {out}')
 roots=[a.windows_home/'Downloads',a.windows_home/'Desktop',*a.root]
 roots=list(dict.fromkeys(x.resolve() for x in roots if x.is_dir()))
 if not roots:p.error('No input directories found')
 by_hash={v[0]:k for k,v in TARGETS.items()}; found={}; messages=[]; rejected=[]; unsupported=[]; seen=set(); metrics={'files':0,'archives':0,'headers':0,'bytes_read':0}; limits=[]
 def note(s): messages.append(s)
 def candidate(name):
  n=name.lower(); return ('b01' in n and any(v[1] in n for v in TARGETS.values()))
 def relevant(name):
  n=name.lower();return 'b01' in n or 'evidence' in n or 'sbec' in n or 'neon' in n or 'ecu' in n
 def read_ok(size):
  if size<0 or size>MAX_SIZE: return False
  if metrics['bytes_read']+size>MAX_READ:
   if 'read budget' not in limits:limits.append('read budget')
   return False
  metrics['bytes_read']+=size;return True
 with tempfile.TemporaryDirectory(prefix='b01_recovery_') as td:
  tmp=Path(td)
  def inspect(raw,origin,name,depth):
   digest=sha(raw); key=by_hash.get(digest)
   if key:
    if key in found:return
    try:
     with zipfile.ZipFile(io.BytesIO(raw)) as z:
      infos=z.infolist()
      if sum(i.file_size for i in infos)>MAX_SIZE or len(infos)>MAX_HEADERS: raise ValueError('oversized target archive')
      if z.testzip() is not None:raise ValueError('CRC failure')
    except (OSError,ValueError,RuntimeError,zipfile.BadZipFile) as e:
     rejected.append({'source':origin,'sha256':digest,'reason':str(e)});return
    dest=tmp/f'B01_{key}_{digest[:16]}.zip';dest.write_bytes(raw)
    found[key]={'source':origin,'filename':dest.name,'sha256':digest,'bytes':len(raw),'crc':'PASS'}
    note(f'FOUND {key} SHA256/CRC PASS | {origin}');return
   if candidate(name): rejected.append({'source':origin,'sha256':digest,'reason':'not an expected historical archive SHA-256'})
   if depth>=MAX_DEPTH or digest in seen:return
   seen.add(digest)
   if metrics['archives']>=MAX_ZIPS:
    if 'archive limit' not in limits:limits.append('archive limit')
    return
   metrics['archives']+=1
   try:
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
     for i in z.infolist():
      if metrics['headers']>=MAX_HEADERS:
       if 'header limit' not in limits:limits.append('header limit')
       break
      metrics['headers']+=1
      if i.is_dir() or not i.filename.lower().endswith('.zip'):continue
      if not read_ok(i.file_size):continue
      try:inspect(z.read(i),origin+'!'+i.filename,i.filename,depth+1)
      except (RuntimeError,OSError,ValueError,zipfile.BadZipFile) as e:note(f'SKIP member {origin}!{i.filename}: {e}')
      if len(found)==len(TARGETS):return
   except (OSError,ValueError,RuntimeError,zipfile.BadZipFile) as e:note(f'SKIP archive {origin}: {e}')
  # First pass: filenames suggesting a target; second pass: other ZIP containers.
  direct=[]; other=[]; scanned=set(); stop=False
  for root in roots:
   if stop:break
   for base,dirs,files in os.walk(root,followlinks=False):
    dirs[:]=sorted(d for d in dirs if not d.startswith('.') and d.lower() not in {'node_modules','__pycache__','windows'})
    for name in sorted(files):
     if metrics['files']>=MAX_FILES:
      limits.append('file limit');stop=True;break
     metrics['files']+=1; f=Path(base)/name
     if f.is_symlink() or f in scanned:continue
     scanned.add(f)
     if name.lower().endswith('.zip'):
      (direct if candidate(name) else other).append(f)
     elif name.lower().endswith(('.rar','.7z')) and relevant(name):unsupported.append(str(f))
    if stop:break
  other.sort(key=lambda f:not relevant(f.name))
  for f in direct+other:
   if len(found)==len(TARGETS):break
   if metrics['archives']>=MAX_ZIPS:
    if 'archive limit' not in limits:limits.append('archive limit')
    break
   try:
    if not read_ok(f.stat().st_size):continue
    inspect(f.read_bytes(),str(f),f.name,0)
   except (OSError,ValueError) as e:note(f'SKIP {f}: {e}')
  missing=[k for k in TARGETS if k not in found]
  manifest={'purpose':'historical archive recovery only; zero new native executions','expected':{k:v[0] for k,v in TARGETS.items()},'found':found,'missing':missing,'rejected_candidates':rejected,'unsupported_containers':unsupported,'roots':[str(x) for x in roots],'metrics':metrics,'limits_reached':limits}
  note(f'SUMMARY {len(found)}/{len(TARGETS)} SHA256/CRC PASS; missing={",".join(missing) or "none"}; no test execution')
  if unsupported:note('RAR/7z not inspected; list in manifest. Supply originals or unpack separately.')
  if limits:note('Search bounded: '+', '.join(limits))
  stamp=datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%f');dest=out/f'B01_EVIDENCE_RECOVERY_{stamp}.zip'
  with zipfile.ZipFile(dest,'x',zipfile.ZIP_DEFLATED) as z:
   for info in found.values():z.write(tmp/info['filename'], 'originals/'+info['filename'])
   z.writestr('manifest.json',json.dumps(manifest,indent=2,ensure_ascii=False)+'\n');z.writestr('full.log','\n'.join(messages)+'\n')
  for s in messages[-10:]:print(s)
  print('RESULT ZIP:',dest)
 return 0 if not missing else 2
if __name__=='__main__':sys.exit(main())
