#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
rev=afa7bdb4043e2b3341a329a5c1bcca48dba3304e
stamp=$(date +%Y%m%d_%H%M%S)
desktop=/mnt/c/Users/HellF/Desktop
report="$desktop/cpu16_first_main_execution_$stamp"
mkdir -p "$report"
set +e
(
 set -e
 sha256sum -c SHA256SUMS.txt
 repo="${1:-}"
 if [ -z "$repo" ]; then
   for path in /tmp/cpu16_clean.*/firmware "$HOME/.cache/cpu16_group05/repos/neon-sbec3-firmware"; do
     if git -C "$path" cat-file -e "$rev:tools/cpu16sim.py" 2>/dev/null; then repo="$path"; break; fi
   done
 fi
 if [ -z "$repo" ]; then
   repo=$(mktemp -d /tmp/cpu16_main_repo.XXXXXX)
   git clone --no-checkout --branch qualification/cpu16-division-reference-01 https://github.com/DDex89/neon-sbec3-firmware.git "$repo"
 fi
 echo "firmware: $repo"
 python3 -B -u run_native.py --firmware-repo "$repo" --report "$report"
) 2>&1 | tee "$report/launcher.log"
rc=${PIPESTATUS[0]}
set -e
printf '%s\n' "$rc" > "$report/exitcode.txt"
(cd "$report"; sha256sum launcher.log exitcode.txt $(test ! -f native.json || echo native.json) > results.sha256)
(cd "$desktop"; zip -qr "cpu16_first_main_execution_$stamp.zip" "cpu16_first_main_execution_$stamp")
echo "result: $report.zip; exit: $rc"
exit "$rc"
