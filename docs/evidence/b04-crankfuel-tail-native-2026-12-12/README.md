# B04 CrankFuel arithmetic-tail native acceptance

Evidence ID B04-CRANKFUEL-TAIL-NATIVE-20261212. Group 04. Owner-run WSL Python 3.14.4, pinned execution base c548eef03b684d5e6c139f48031a73309a48f830. At acceptance group and main both observed b250d2f25dda0bd774d8d1fb6555018993a9297c, descendant of execution base (ahead 26, behind 0); no replay on newer main or modified core is claimed.

Original uploaded B04_CRANKFUEL_TAIL_NATIVE_20261212_041741_886571.zip: 70001 bytes, SHA-256 05ddb311aedb49f10cf8c4b424b9e722a4df0db3fae82ef4cb2cff1a0eb1ddae. Independently inspected original archive in Python: CRC 9/9, manifest SHA-256 8/8, exact membership, source/core Git blob hashes 7/7 compared with pinned GitHub revision. All 9 exact internal files published in this directory; original ZIP container retained in conversation, not uploaded as a binary. CRANKFUEL_TAIL.log (589026 bytes, SHA-256 a67a454e9dd7724f158259fcfab3e86787ac4790bfa063e89b71cffd89e89ebf, Git blob 6a190f926d2c99d15352ef9f2a669032bc70d984) transferred losslessly from independently inspected row/header data and verified against the original Git blob hash before branch publication. Manifest blob 332d115b84593da1f5149cab79fa42119db79c0e. No claim of byte-identical ZIP reconstruction.

| ROM | Cases | Retired instructions | Saturated cases | Original tail SHA-256 |
|---|---:|---:|---:|---|
| AI | 4096 | 230400 | 1024 | e624141ead182add2379fb266eaba9297b2f48d311a60348adf7924b64a6ea4b |
| AJ | 4096 | 230400 | 1024 | e624141ead182add2379fb266eaba9297b2f48d311a60348adf7924b64a6ea4b |
| F | 4096 | 230400 | 1024 | 042f456576562aa9e8884241b280058a3c995f68e693caf0756ecaa849a8e683 |
| G | 4096 | 287824 | 1024 | 0def4ee10d8d0bd2a8dd15a56203b227d76f35befc773e2fa42fa8dba78a8ec2 |
| Total | 16384 | 979024 | 4096 | |

Independent receiver arithmetic recount from original logs, using quotient/remainder rounding and independently checked saturation, compared all four output fields (CrankPulse, bank, coolant, Scratch8) at every unique (ROM, vector, coolant) tuple: 65536 field comparisons, no discrepancy. Recomputed per-ROM and total retirement/saturation counts match reported totals. Vectors 10/11 yield pulse 16383, bank 65532; vector 12 yields pulse 16386, bank 65535, across all coolant codes. Original run reports ORACLE_SELFTEST PASS 393216 Q16 65536 SATURATION and EXIT=0. Four ROM hashes admitted; stock four-cylinder configuration and final Lookup2D admission checked by pinned runner. RAM/register/stack/FLASH/guard checks are local execution assertions, not independently replayed. Original ROM bytes not present in receiving environment.

Arithmetic tail PASS for isolated synthetic inputs only, including wrap and saturation; no claim of all states reachable at reset, full CrankFuel, physical fuel delivery, or timing qualification. No new CPU instructions executed by receiver. Next: upstream nominal operand-production contract with real stock tables and original entry/return, then composition with Late Join. Keep original control behavior and inhibitions unchanged. B03/B04/S01 OPEN; physical DEFERRED. No firmware/calibration/core/CI/main/registry changes by this acceptance. Group 01 owns integration/registration. Prior Lookup3D archival remains a distinct item.

Verify exact original members with sha256sum -c SHA256SUMS.txt.
