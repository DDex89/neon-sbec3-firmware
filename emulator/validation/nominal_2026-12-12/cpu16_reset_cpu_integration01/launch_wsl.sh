#!/usr/bin/env bash
set -Eeuo pipefail
WIN=${CPU16_WIN_HOME:-/mnt/c/Users/HellF}
DESKTOP="$WIN/Desktop"
DOWNLOADS="$WIN/Downloads"
BR=5410d2001a45b192e2911b03890f7caf83afccd2
FR=afa7bdb4043e2b3341a329a5c1bcca48dba3304e
RUNNER_SHA=87beca178e7ffa1e959af4611913b8e4f24425ceff2f10e1c4eaef14f0aabaf4
PREFIX=05_CPU16_RESET_CPU_INTEGRATION01
export GIT_TERMINAL_PROMPT=0 GCM_INTERACTIVE=Never PYTHONDONTWRITEBYTECODE=1 LC_ALL=C
for cmd in git python3 timeout sha256sum find tee mktemp; do
    command -v "$cmd" >/dev/null || { echo "ERROR: missing $cmd"; exit 127; }
done
[ -d "$DESKTOP" ] || DESKTOP="$WIN/OneDrive/Desktop"
[ -d "$DESKTOP" ] || { echo 'ERROR: Desktop not found'; exit 1; }
T=$(mktemp -d -t cpu16_reset_cpu.XXXXXXXX)
OUT="$DESKTOP/${PREFIX}_$(date +%Y%m%d_%H%M%S_%N).zip"
trap 'rm -rf -- "$T"' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
mkdir -p "$T/src" "$T/report"
printf '=== CPU16 RESET CPU INTEGRATION ===\nDesktop: %s\nTemp: %s\n' "$DESKTOP" "$T"
cat > "$T/verify.py" <<'PY'
import sys,json,hashlib,zipfile
from pathlib import Path
expected={"cases":56,"events":748,"assert":56,"release":56,"vector":200,"reject":374,"commit":28,"blocked":28,"step":14,"owner_probe":20}
def verify(d):
    assert d['id']=='CPU16-G05-RESET-CPU-INTEGRATION-01-20261212' and d['status']=='PASS'
    assert d['firmwareRevision']=='afa7bdb4043e2b3341a329a5c1bcca48dba3304e'
    assert d['runnerSha256']=='87beca178e7ffa1e959af4611913b8e4f24425ceff2f10e1c4eaef14f0aabaf4'
    assert d['newISAForms']==d['physicalIackCount']==0
    for k,v in expected.items():
        assert d['totals'][k]==v,(k,d['totals'][k],v)
        print('PASS',k,v)
    rows=d['cases']; assert len(rows)==56
    pairs={}
    for r in rows:
        key=(r['kind'],r['case']);p=pairs.setdefault(key,{})
        assert r['cpu'] not in p
        p[r['cpu']]={k:v for k,v in r.items() if k!='cpu'}
    assert set(pairs)=={(k,n) for k in ('warm','por') for n in ('idle','offered','await_iack','await_fetch','handler','retired','blocked','fault0','fault2','fault4','fault6','reserved','odd_pc','odd_sp')}
    for key,p in pairs.items():
        assert set(p)=={'CPU','RawFrameCPU'} and p['CPU']==p['RawFrameCPU'],key
    print('PASS core pairs 28/28')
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
cpu16_reset_cpu_integration01|run_reset_cpu.py|87beca178e7ffa1e959af4611913b8e4f24425ceff2f10e1c4eaef14f0aabaf4
cpu16_reset_contract01|run_reset.py|3e31af153ced9bf53c126a551d4caac0191ae1abd60d197599b5a33cbd978a9d
cpu16_iarb_unified_cpu01|run_composite.py|937c109948e90b163ea90283ba58dfd0ba2653a8af775cf1f40b17f28df86075
cpu16_irq_unified_integration01|run_unified.py|7afa2f4beff41645064b8654fb8bd5b9c7a5569460f82ff8cda2da0ee4b49f46
cpu16_iarb_iack_integration01|run_ownership.py|a2ab44fcfec701c8cc9dcc1a7b8124f58fe6c54acc8a5c448f2f469a70ae9978
cpu16_iarb_contract01|run_iarb.py|d3dbf081d2ab610efcbc4339840bf4909c83520f5a7f5c49c5cd59842ab72379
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
files=sorted(Path(sys.argv[1]).glob('*.py'));assert len(files)==13
for p in files:
    ast.parse(p.read_text(),filename=str(p));print('STATIC PASS:',p.name)
PY
    echo '=== RUN ONLY NEW 56 CASES ==='
    timeout -k 15s 900s python3 -B -u "$T/src/run_reset_cpu.py" --firmware-repo "$T/firmware" --report "$T/report" </dev/null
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
