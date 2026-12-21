#!/usr/bin/env bash
set -Eeuo pipefail
WIN=${CPU16_WIN_HOME:-/mnt/c/Users/HellF}
DESKTOP="$WIN/Desktop"
DOWNLOADS="$WIN/Downloads"
BR=002d5c8f0da9a318c3f342720b8ccc481312f88a
FR=afa7bdb4043e2b3341a329a5c1bcca48dba3304e
RUNNER_SHA=cd7d7ed6a5f3693f48c46b24310ebf5c7a27bb91f52596975ade51c45d15838b
PREFIX=05_CPU16_WAI_WAKE_INTEGRATION01
export GIT_TERMINAL_PROMPT=0 GCM_INTERACTIVE=Never PYTHONDONTWRITEBYTECODE=1 LC_ALL=C
for cmd in git python3 timeout sha256sum find tee mktemp; do
    command -v "$cmd" >/dev/null || { echo "ERROR: missing $cmd"; exit 127; }
done
[ -d "$DESKTOP" ] || DESKTOP="$WIN/OneDrive/Desktop"
[ -d "$DESKTOP" ] || { echo 'ERROR: Desktop not found'; exit 1; }
T=$(mktemp -d -t cpu16_wai_wake.XXXXXXXX)
OUT="$DESKTOP/${PREFIX}_$(date +%Y%m%d_%H%M%S_%N).zip"
trap 'rm -rf -- "$T"' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
mkdir -p "$T/src" "$T/report"
printf '=== CPU16 WAI WAKE INTEGRATION ===\nDesktop: %s\nTemp: %s\n' "$DESKTOP" "$T"
cat > "$T/verify.py" <<'PY'
import sys,json,hashlib,zipfile
from pathlib import Path
expected={"cases":112,"events":1960,"wai":112,"wake":56,"iack":112,"fetch":56,"step":168,"reject":840,"sample":392,"offer":224}
def verify(d):
    assert d['id']=='CPU16-G05-WAI-WAKE-INTEGRATION-01-20261212' and d['status']=='PASS'
    assert d['firmwareRevision']=='afa7bdb4043e2b3341a329a5c1bcca48dba3304e'
    assert d['runnerSha256']=='cd7d7ed6a5f3693f48c46b24310ebf5c7a27bb91f52596975ade51c45d15838b'
    assert d['newISAForms']==d['physicalIackCount']==0
    for k,v in expected.items():
        assert d['totals'][k]==v,(k,d['totals'][k],v)
        print('PASS',k,v)
    assert d['totals']['outcomes']=={'returned':56,'masked':54,'irq7_ip7_deferred':2}
    rows=d['cases']; assert len(rows)==112
    pairs={}
    for r in rows:
        key=(r['ip'],r['level']);p=pairs.setdefault(key,{})
        assert r['cpu'] not in p
        p[r['cpu']]={k:v for k,v in r.items() if k!='cpu'}
    assert set(pairs)=={(ip,l) for ip in range(8) for l in range(1,8)}
    for key,p in pairs.items():
        assert set(p)=={'CPU','RawFrameCPU'} and p['CPU']==p['RawFrameCPU'],key
    print('PASS core pairs 56/56')
p=Path(sys.argv[1])
if p.suffix.lower()=='.zip':
    with zipfile.ZipFile(p) as z:
        names=z.namelist(); assert len(names)==len(set(names))
        assert sum(i.file_size for i in z.infolist())<300_000_000 and z.testzip() is None
        files={n.removeprefix('./'):n for n in names}; seen=set()
        for line in z.read(files['SHA256SUMS.txt']).decode().splitlines():
            h,n=line.split(maxsplit=1);n=n.lstrip('*').removeprefix('./')
            assert n not in seen and hashlib.sha256(z.read(files[n])).hexdigest()==h,n
            seen.add(n)
        assert {'native.json','exitcode.txt','launcher.log'}<=seen
        assert z.read(files['exitcode.txt']).strip()==b'0'
        verify(json.loads(z.read(files['native.json'])))
else: verify(json.loads(p.read_text()))
PY
run(){
    for root in "$DOWNLOADS" "$DESKTOP"; do
        [ -d "$root" ] || continue
        timeout -k 5s 30s find "$root" -maxdepth 3 -type f -iname "${PREFIX}*.zip" -print0 2>/dev/null || true
    done > "$T/candidates"
    count=0
    while IFS= read -r -d '' file; do
        count=$((count+1)); [ "$count" -le 10 ] || break
        echo "Checking: $file"
        if timeout -k 5s 30s python3 "$T/verify.py" "$file"; then
            cp -- "$file" "$T/reuse.zip"; return 0
        fi
    done < "$T/candidates"
    echo '=== FETCH PINNED SOURCES ==='
    git init -q "$T/bench"; git init -q "$T/firmware"
    timeout -k 10s 180s git -C "$T/bench" -c http.lowSpeedLimit=1024 -c http.lowSpeedTime=30 fetch --depth=1 --no-tags https://github.com/DDex89/ECU-Test-Bench.git "$BR" </dev/null
    timeout -k 10s 180s git -C "$T/firmware" -c http.lowSpeedLimit=1024 -c http.lowSpeedTime=30 fetch --depth=1 --no-tags https://github.com/DDex89/neon-sbec3-firmware.git "$FR" </dev/null
    while IFS='|' read -r dir file hash; do
        git -C "$T/bench" show "$BR:validation/nominal_2026-12-12/$dir/$file" > "$T/src/$file"
        printf '%s  %s\n' "$hash" "$T/src/$file" | sha256sum -c -
    done <<'FILES'
cpu16_wai_wake_integration01|run_wai.py|cd7d7ed6a5f3693f48c46b24310ebf5c7a27bb91f52596975ade51c45d15838b
cpu16_irq_arbitration_contract01|run_arbitration.py|9e54115fca085fbd0663528c9df742258bc8344f7d4c1b35d09eae6ab9a68338
cpu16_irq_recognition_integration01|run_irq.py|9c2162d0be9cae038bfa5ffcb527de9504090887d1032c98961bb3b3b6941da4
cpu16_irq7_contract01|run_irq7_contract.py|26fc6eb770aa1ff30b317b43706c5cbb4e3f9b799155d39ee55d2a18e6721f11
cpu16_mmio_fault_requal01|run_requal.py|7d03de20b52a0ede9086b1ec0c15dd04eab181ceeb2c1b8913bfd9a6e7254bbd
cpu16_iack_vector_integration01|run_integration.py|f5842342513020c71726bf47e0c61934f59b1be2e809b138d8308250fef96d71
cpu16_iack_vector_contract01|run_iack.py|560d14f54270c844806728afdc9e169a91a0183c0c5577cfbd8c9f8f390479f4
cpu16_irq7_entry01|run_entry.py|7efb805b96f741ff216e908b1f7a9b6043f2487b3ec4d848c91ccd479f44de50
FILES
    python3 - "$T/src" <<'PY'
import ast,sys
from pathlib import Path
files=sorted(Path(sys.argv[1]).glob('*.py'));assert len(files)==8
for p in files:
    ast.parse(p.read_text(),filename=str(p));print('STATIC PASS:',p.name)
PY
    mkdir -p "$T/report/sources/bench" "$T/report/sources/core"
    cp "$T/src/"*.py "$T/report/sources/bench/"
    while IFS='|' read -r file hash; do
        git -C "$T/firmware" show "$FR:tools/$file" > "$T/report/sources/core/$file"
        printf '%s  %s\n' "$hash" "$T/report/sources/core/$file" | sha256sum -c -
    done <<'CORE'
cpu16sim.py|e25e892c6c3335bcdff2a11519dc8727e1ea3d53041223c1eaa7be21f888f479
cpu16frames.py|ffd8ab86932565e82c53d6a0ee9687afcf5d64515006efd54a158621c511701a
cpu16.py|b4f2055a5c6beb8e3e8428bfd698806967778ee0251c32931803bf4dd173554b
cpu16_isa.json|21282fd2a52d9b0154bedbe3c6099a89894c5b79b00e6c7f53bca81b8a39d96f
CORE
    echo '=== RUN ONLY NEW 112 CASES ==='
    timeout -k 15s 900s python3 -B -u "$T/src/run_wai.py" --firmware-repo "$T/firmware" --report "$T/report" </dev/null
    python3 "$T/verify.py" "$T/report/native.json"
}
set +e
( set -Eeuo pipefail; trap 'echo "ERROR line $LINENO rc=$? command=$BASH_COMMAND" >&2' ERR; run ) 2>&1 | tee "$T/report/launcher.log"
status=("${PIPESTATUS[@]}"); RC=${status[0]}
[ "${status[1]}" -eq 0 ] || RC=${status[1]}
set -e
if [ "$RC" -eq 0 ] && [ -f "$T/reuse.zip" ]; then
    cp -- "$T/reuse.zip" "$OUT"
else
    printf '%s\n' "$RC" > "$T/report/exitcode.txt"
    printf 'Bench: %s\nFirmware: %s\nRunner SHA256: %s\n' "$BR" "$FR" "$RUNNER_SHA" > "$T/report/revisions.txt"
    ( cd "$T/report"; find . -type f ! -name SHA256SUMS.txt -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS.txt )
    if ! python3 - "$T/report" "$OUT" <<'PY'
import sys,zipfile
from pathlib import Path
root,out=map(Path,sys.argv[1:]);tmp=out.with_suffix('.zip.tmp')
with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(root.rglob('*')):
        if p.is_file():z.write(p,p.relative_to(root))
with zipfile.ZipFile(tmp) as z:assert z.testzip() is None
tmp.replace(out);print('ZIP CRC PASS')
PY
    then
        trap - EXIT
        echo "ERROR packaging; diagnostics retained at $T/report" >&2
        exit 1
    fi
fi
printf '\n=== FINAL SUMMARY ===\nEXIT CODE: %s\nRESULT: %s\n' "$RC" "$OUT"
sha256sum "$OUT"
rm -rf -- "$T"
[ ! -e "$T" ] && echo "TEMP CLEANUP: PASS"
exit "$RC"
