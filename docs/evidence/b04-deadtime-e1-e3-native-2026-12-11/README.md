# B04 CalcDeadTime / E1 / E3 — complete primary evidence

Evidence ID: B04-DEADTIME-E1-E3-NATIVE-20261211. Group 04. Publication reconciliation only; no new executions.

## Results

| Scope | Passing cases | Retired instructions | Exit |
|---|---:|---:|---:|
| CalcDeadTime | 5120/5120 | 330516 | 0 |
| E1 | 80/80 | 768 | 0 |
| E3 | 4096/4096 | 370484 | 0 |
| Total (separate slices, not full trajectories) | 9296/9296 | 701768 | — |

See [original technical report](../../en/b04-deadtime-e1-e3-native-2026-12-11.md), [qualification JSON](qualification.json), [replay instructions](REPLAY.txt), and [original manifest](SHA256SUMS.txt). The report's original local-only publication limitation is superseded by this evidence directory.

## Original archive

[B04_E1_E3_NATIVE_20261211.zip](B04_E1_E3_NATIVE_20261211.zip) — 47486 bytes; SHA-256 9531514d3916135eef9c73f820774de92a3d6e6c9921153e0e0eba5697f91cb6; Git blob aca0b452d32e247ba985f25d2fea052a21ad57de. CRC PASS. All eleven original members are also present here, byte-for-byte, with their original names. The manifest covers ten members excluding itself. Exact pinned core copies are included for replay; the repository's canonical core files were not modified. The E1/E3 runner is also available at [tools/b04_e1_e3_native.py](../../../tools/b04_e1_e3_native.py).

No ROM or EEPROM binaries, hardware I/O, firmware modifications, or calibration changes. Original owner-provided ROMs are required separately for replay. Run only on an offline model. No successful cases repeated for publication. E2, continuous Reset, First Main, matched EEPROM and physical qualification remain open; B03/B04/S01 remain OPEN. Registration and integration are for group 01.

## Verify archive members

From this directory: `sha256sum -c SHA256SUMS.txt`. Follow REPLAY.txt only when a repeat is technically justified.
