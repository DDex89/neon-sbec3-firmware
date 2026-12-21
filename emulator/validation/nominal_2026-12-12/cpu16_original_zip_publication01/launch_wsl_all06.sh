#!/usr/bin/env bash
set -Eeuo pipefail
WIN=${CPU16_WIN_HOME:-/mnt/c/Users/HellF}
D="$WIN/Desktop"
[ -d "$D" ] || D="$WIN/OneDrive/Desktop"
[ -d "$D" ] || { echo 'ERROR: Desktop not found'; exit 1; }
for cmd in git python3 timeout tee mktemp; do
    command -v "$cmd" >/dev/null || { echo "ERROR: missing $cmd"; exit 127; }
done
URL=https://github.com/DDex89/ECU-Test-Bench.git
REV=484d58f0f7e9ef5ffecb0c1bcf2c0991940bc9ff
BLOB=105a0403b0b780dcca0a3849bc58d31e265ed7bd
P=validation/nominal_2026-12-12/cpu16_original_zip_publication01/publish_archives_all06.py
export GIT_TERMINAL_PROMPT=0 GCM_INTERACTIVE=Never PYTHONDONTWRITEBYTECODE=1
T=$(mktemp -d -t cpu16_publish.XXXXXXXX)
trap 'rm -rf -- "$T"' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
mkdir -p "$T/report"
OUT="$D/05_CPU16_ORIGINAL_ZIP_PUBLICATION_ALL06_$(date +%Y%m%d_%H%M%S_%N).zip"
run() {
    echo "=== DOWNLOAD PINNED PUBLISHER ==="
    echo "Archive directory: $D/repo"
    git init -q "$T/downloader"
    local attempt
    for attempt in 1 2 3 4 5; do
        if timeout -k 10s 180s git -C "$T/downloader" fetch --depth=1 --no-tags "$URL" "$REV" </dev/null; then
            break
        fi
        echo "Download attempt $attempt/5 failed"
        [ "$attempt" -lt 5 ] || return 1
        sleep "$((3 * attempt))"
    done
    git -C "$T/downloader" show "$REV:$P" > "$T/publisher.py"
    [ "$(git hash-object --no-filters "$T/publisher.py")" = "$BLOB" ] || { echo 'ERROR: publisher blob mismatch'; return 1; }
    echo 'PUBLISHER BLOB PASS'
    python3 -c 'import ast,sys; ast.parse(open(sys.argv[1]).read())' "$T/publisher.py"
    python3 -B -u "$T/publisher.py" "$T" "$D" "$WIN" </dev/null
}
set +e
( set -Eeuo pipefail; run ) 2>&1 | tee "$T/report/launcher.log"
status=("${PIPESTATUS[@]}")
rc=${status[0]}
[ "${status[1]}" -eq 0 ] || rc=${status[1]}
set -e
printf '%s\n' "$rc" > "$T/report/exitcode.txt"
printf 'Publisher commit: %s\nPublisher blob: %s\n' "$REV" "$BLOB" > "$T/report/publisher_revision.txt"
if ! python3 - "$T/report" "$OUT" <<'PY'
from pathlib import Path
import sys, hashlib, zipfile
root, out = map(Path, sys.argv[1:])
files = sorted(p for p in root.iterdir() if p.is_file())
manifest = root/'SHA256SUMS.txt'
manifest.write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name+'\n' for p in files))
tmp = out.with_suffix('.zip.tmp')
with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as z:
    for p in files+[manifest]: z.write(p,p.name)
with zipfile.ZipFile(tmp) as z:
    if z.testzip() is not None: raise RuntimeError('CRC failure')
    for line in z.read('SHA256SUMS.txt').decode().splitlines():
        h,n=line.split('  ',1)
        if hashlib.sha256(z.read(n)).hexdigest()!=h: raise RuntimeError(n)
tmp.replace(out)
print('REPORT ZIP CRC + SHA256 PASS')
PY
then
    cp "$T/report/launcher.log" "$D/05_CPU16_PUBLICATION_ERROR_$(date +%Y%m%d_%H%M%S_%N).log" || true
    rm -f -- "${OUT%.zip}.zip.tmp"
    exit 1
fi
printf '\nEXIT CODE: %s\nRESULT: %s\n' "$rc" "$OUT"
rm -rf -- "$T"
[ ! -e "$T" ] && echo 'TEMP CLEANUP: PASS'
exit "$rc"
