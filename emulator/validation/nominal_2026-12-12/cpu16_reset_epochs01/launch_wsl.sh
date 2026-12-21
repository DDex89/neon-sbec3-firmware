#!/usr/bin/env bash
# CPU16 reset epochs: pinned offline source bundle + exact core archive recovery.
set -euo pipefail
export GIT_TERMINAL_PROMPT=0
for x in python3 git zip unzip sha256sum timeout powershell.exe wslpath; do command -v "$x" >/dev/null || { echo "Missing $x" >&2; exit 127; }; done
DESKTOP=$(wslpath "$(timeout 20s powershell.exe -NoProfile -Command '[Environment]::GetFolderPath("DesktopDirectory")' | tr -d '\r')")
PROFILE=$(wslpath "$(timeout 20s powershell.exe -NoProfile -Command '[Environment]::GetFolderPath("UserProfile")' | tr -d '\r')")
test -d "$DESKTOP"
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
OUT="$DESKTOP/05_CPU16_RESET_EPOCHS_$(date +%Y%m%d_%H%M%S_%N).zip"
mkdir -p "$T/report/sources" "$T/report/core"
set +e
(
set -euo pipefail
# Embedded source bytes, no extraction of arbitrary archive paths.
python3 - "$T/report/sources" <<'PY'
import base64,gzip,io,zipfile,sys,hashlib
from pathlib import Path
p=Path(sys.argv[1]);blob=base64.b64decode('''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''')
assert hashlib.sha256(blob).hexdigest()=='1b2f3c49ffe88cdc0e207b0becb890de3ce1ba4a1c08d45bfd43552330f7ab4d'
expected={
 'run_reset_epochs.py':'225ae07894bd4f722eb208a03c6ba1c32110d19c6f1a908c6fad805b16cb1bce',
 'run_reset.py':'3e31af153ced9bf53c126a551d4caac0191ae1abd60d197599b5a33cbd978a9d',
 'run_entry.py':'7efb805b96f741ff216e908b1f7a9b6043f2487b3ec4d848c91ccd479f44de50'}
with zipfile.ZipFile(io.BytesIO(gzip.decompress(blob))) as z:
    assert set(z.namelist())==set(expected)
    for name,h in expected.items():
        b=z.read(name);assert hashlib.sha256(b).hexdigest()==h,name
        (p/name).write_bytes(b);print('SOURCE PASS',name)
PY
S=afa7bdb4043e2b3341a329a5c1bcca48dba3304e
# Search only named result packages. Validate each recovered core file by SHA-256.
if timeout -k 5s 70s python3 - "$T/report/core" "$PROFILE/Downloads" "$DESKTOP" "$HOME" <<'PY'
from pathlib import Path
import os,sys,hashlib,zipfile
out=Path(sys.argv[1]);pins={
'cpu16sim.py':'e25e892c6c3335bcdff2a11519dc8727e1ea3d53041223c1eaa7be21f888f479',
'cpu16frames.py':'ffd8ab86932565e82c53d6a0ee9687afcf5d64515006efd54a158621c511701a',
'cpu16.py':'b4f2055a5c6beb8e3e8428bfd698806967778ee0251c32931803bf4dd173554b',
'cpu16_isa.json':'21282fd2a52d9b0154bedbe3c6099a89894c5b79b00e6c7f53bca81b8a39d96f'}
found={};seen=0
for root in map(Path,sys.argv[2:]):
    if not root.is_dir():continue
    for d,dirs,files in os.walk(root):
        depth=len(Path(d).relative_to(root).parts)
        dirs[:]=[n for n in dirs if depth<3 and not n.startswith('.') and n not in ('node_modules','venv','AppData')]
        for n in files:
            if not (n.startswith(('05_CPU16_WAI_WAKE_INTEGRATION','05_CPU16_LPSTOP_CPU_INTEGRATION','05_CPU16_RESET_EPOCHS')) and n.lower().endswith('.zip')):continue
            p=Path(d)/n;seen+=1
            if seen>100:sys.exit(1)
            try:
                with zipfile.ZipFile(p) as z:
                    for info in z.infolist():
                        name=Path(info.filename).name
                        if name not in pins or name in found or info.file_size>2_000_000:continue
                        b=z.read(info)
                        if hashlib.sha256(b).hexdigest()==pins[name]:found[name]=b;print('RECOVERED',name,'from',p,flush=True)
                if len(found)==len(pins):
                    for name,b in found.items():(out/name).write_bytes(b)
                    sys.exit(0)
            except (OSError,zipfile.BadZipFile,RuntimeError):continue
sys.exit(1)
PY
then
 echo 'All four core sources recovered and verified.'
else
 echo 'No complete verified archive found; fetching pinned firmware revision.'
 git init -q "$T/firmware"
 git -C "$T/firmware" remote add origin https://github.com/DDex89/neon-sbec3-firmware.git
 fetched=0
 if timeout -k 5s 90s git -C "$T/firmware" fetch --depth=1 origin "$S"; then fetched=1; fi
 if (( fetched==0 )); then
   for root in "$PROFILE/Downloads" "$DESKTOP" "$PROFILE/Documents" "$HOME"; do
      test -d "$root" || continue
      while IFS= read -r -d '' localgit; do
        if timeout 5s git -C "$(dirname "$localgit")" cat-file -e "$S^{commit}" 2>/dev/null && timeout -k 5s 60s git -C "$T/firmware" fetch --depth=1 "$(dirname "$localgit")" "$S"; then fetched=1;break; fi
      done < <(timeout 15s find "$root" -maxdepth 4 -name .git -print0 -prune 2>/dev/null || true)
      (( fetched==0 )) || break
   done
 fi
 if (( fetched==0 )); then
   ip=$(timeout 30s powershell.exe -NoProfile -Command '$ErrorActionPreference="Stop";foreach($server in @("","8.8.8.8","1.1.1.1")){try{if($server -eq ""){$r=Resolve-DnsName github.com -Type A -DnsOnly}else{$r=Resolve-DnsName github.com -Type A -DnsOnly -Server $server};$ip=$r|Where-Object {$_.IPAddress}|Select-Object -First 1 -ExpandProperty IPAddress;if($ip){Write-Output $ip;exit 0}}catch{}};exit 1' | tr -d '\r')
   [[ "$ip" =~ ^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$ ]]
   timeout -k 5s 90s git -c "http.curloptResolve=github.com:443:$ip" -C "$T/firmware" fetch --depth=1 origin "$S"
 fi
 for f in cpu16sim.py cpu16frames.py cpu16.py cpu16_isa.json; do git -C "$T/firmware" show "$S:tools/$f" > "$T/report/core/$f"; done
fi
(cd "$T/report/core"; sha256sum -c <<'CORE'
e25e892c6c3335bcdff2a11519dc8727e1ea3d53041223c1eaa7be21f888f479  cpu16sim.py
ffd8ab86932565e82c53d6a0ee9687afcf5d64515006efd54a158621c511701a  cpu16frames.py
b4f2055a5c6beb8e3e8428bfd698806967778ee0251c32931803bf4dd173554b  cpu16.py
21282fd2a52d9b0154bedbe3c6099a89894c5b79b00e6c7f53bca81b8a39d96f  cpu16_isa.json
CORE
)
printf 'firmware=%s\nrunnerSHA256=%s\n' "$S" 225ae07894bd4f722eb208a03c6ba1c32110d19c6f1a908c6fad805b16cb1bce > "$T/report/revisions.txt"
python3 - "$T/report/sources" <<'PY'
import ast,sys
from pathlib import Path
for p in Path(sys.argv[1]).glob('*.py'):ast.parse(p.read_text());print('STATIC PASS',p.name)
PY
timeout -k 10s 600s python3 -B -u "$T/report/sources/run_reset_epochs.py" --core-dir "$T/report/core" --report "$T/report"
) > "$T/report/launcher.log" 2>&1
RC=$?
set -e
printf '%s\n' "$RC" > "$T/report/exitcode.txt"
(cd "$T/report"; find . -type f ! -name SHA256SUMS.txt -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS.txt; zip -qr "$T/result.zip" .)
unzip -tq "$T/result.zip"
cp "$T/result.zip" "$OUT"
sha256sum "$OUT"
tail -n 12 "$T/report/launcher.log"
echo "EXIT CODE: $RC"
echo "RESULT: $OUT"
exit "$RC"
