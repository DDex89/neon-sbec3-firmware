#!/usr/bin/env bash
# Reproducible replay. The stock directory must be the pinned source tree (or
# a reconstruction using GIT_BLOBS.txt); source/archive inputs remain read-only.
set -euo pipefail
if [[ $# != 7 ]]; then
  echo "Usage: $0 STOCK G05_EXTRACTED AUTO_ZIP DELAYED_ZIP G03_G04_ZIP_DIR EARLY_ZIP OUTPUT_DIR" >&2
  exit 2
fi
stock="$(realpath "$1")"; g05="$(realpath "$2")"; auto="$(realpath "$3")"; delayed="$(realpath "$4")"
inputs="$(realpath "$5")"; earlyzip="$(realpath "$6")"; out="$(realpath -m "$7")"
here="$(cd "$(dirname "$0")" && pwd)"
[[ ! -e "$out" ]] || { echo 'Output already exists' >&2; exit 2; }
mkdir -p "$out"
temp="$(mktemp -d)"
trap 'rm -rf -- "$temp"' EXIT
cp -a "$stock" "$temp/stock"
stock="$temp/stock"
mkdir -p "$temp/groups" "$temp/early" "$out/evidence" "$out/early"
# Inputs must be exact audited archives. Verify manifest before extraction.
python - "$inputs" "$earlyzip" "$temp" <<'PY'
import hashlib,pathlib,sys,zipfile
i,e,t=map(pathlib.Path,sys.argv[1:])
pins={
'04_FAMILY_C_REKEY_RESTORE_G05_CANDIDATE_20261218':'2db88bab133e7f5e79f18a922cd33ab81012f17c2628360b580bf18efda050f5',
'04_B04_SIBLING_G05_RESET_MAIN_20261218':'e23b29b29746362cc1ee756f3bf568df575891ac97958d360914c482c521f7b0',
'04_FAMILY_C_COMPOSITION_B04_SIBLING_20261218':'075423b75f1fead20158514aa5707efaf617e5df6e8e0c20c505155285a4a6d6',
'GROUP03_SIBLING_CANDIDATE_ADMISSION_20261217_063207_532488Z':'ae23d3979ad600c1486d9710fceb6f169dfc8c34780dbaf8fa5972cb4dc412fe',
'GROUP03_FAULT_TABLE_DELTA_20261217_194659_951819Z':'6685b3746c7be37c3dc0d913ace6ee7e43af556db3f0b431810930ef01a62dc4'}
def unpack(p,h,d):
 assert hashlib.sha256(p.read_bytes()).hexdigest()==h,p
 with zipfile.ZipFile(p) as z:
  assert all(not x.filename.startswith('/') and '..' not in pathlib.PurePosixPath(x.filename).parts for x in z.infolist())
  z.extractall(d)
for n,h in pins.items():unpack(i/(n+'.zip'),h,t/'groups'/n)
unpack(e,'f4170424e74d29dcaed7878bec73533f4657a70961457adc047a0da5ec2644b7',t/'early')
PY
for d in "$temp"/groups/* "$temp/early"; do (cd "$d" && sha256sum -c SHA256SUMS.txt >/dev/null); done
C="$temp/groups/04_FAMILY_C_REKEY_RESTORE_G05_CANDIDATE_20261218"
B="$temp/groups/04_B04_SIBLING_G05_RESET_MAIN_20261218"
cp "$C"/stock_family_c_{rekey_windows,rekey_restore,g05_restore_candidate}.py "$stock/tools/"
(cd "$stock" && python -E tools/build.py 05007038 05293148AA 05269833AH 05269833AI 05293190AC 05032017AA) >"$out/evidence/build.log"
(cd "$stock" && python -E tools/stock_family_c_g05_restore_candidate.py "$g05") >"$out/evidence/family_c_candidate.jsonl" 2>"$out/evidence/family_c_candidate.stderr"
for rom in 05269833AH 05269833AI 05293190AC 05032017AA; do
 python -E "$B/stock_b04_sibling_g05_reset.py" "$stock" "$g05" "$rom" >"$out/evidence/$rom.jsonl" 2>"$out/evidence/$rom.stderr"
 for entry in 'stock_b04_early_qspi.py:' 'stock_b04_first_main_pit_control.py:main_' 'stock_b04_first_main_pit.py:ccf_'; do
  script="${entry%:*}"; prefix="${entry#*:}"
  python -E "$temp/early/$script" "$stock" "$g05" "$rom" >"$out/early/$prefix$rom.jsonl" 2>"$out/early/$prefix$rom.stderr"
  cmp "$out/early/$prefix$rom.jsonl" "$temp/early/$prefix$rom.jsonl"
  test ! -s "$out/early/$prefix$rom.stderr"
 done
done
mkdir -p "$temp/c_verify"
cp "$C"/{rekey_windows.jsonl,rekey_restore.jsonl,verify_rekey_evidence.py} "$temp/c_verify/"
cp "$out/evidence/family_c_candidate.jsonl" "$temp/c_verify/g05_restore_candidate.jsonl"
python -E "$temp/c_verify/verify_rekey_evidence.py" >"$out/evidence/family_c_verified.txt"
python -E "$B/verify_sibling_reset.py" "$out/evidence" "$stock/build" >"$out/evidence/b04_verified.json"
python -E "$temp/early/verify_early_main.py" "$out/early" "$stock/build" >"$out/early/summary.json"
python -E "$here/run_profile_admission01.py" --stock "$stock" --g05 "$g05" --inputs "$inputs" --extracted "$temp/groups" --evidence "$out/evidence" --auto "$auto" --delayed "$delayed" >"$out/admission.json"
echo 'SCOPED PASS: exact replay and route admission only'
