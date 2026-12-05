# CAL-DISCOVERY-59 — nominal signed interpolation review and DNS recheck

2026-12-05. Local container probe at 11:20:20 UTC: configured resolver 168.63.129.16; getent ahostsv4 returned no address for github.com, api.github.com, raw.githubusercontent.com; curl HTTPS github.com exit 6 (could not resolve host); git ls-remote on public octocat/Hello-World returned exit 128 (could not resolve host). These observations concern this local execution environment, not the user's computer, platform-wide status, or the cause of the restriction. GitHub connector reads/writes still work separately. Retained CAL53–58 work directories present.

## Inputs and execution

Local Git hashes of retained CPU16 files match CAL58 pins: cpu16.py 9da4a5068bda97cd35f7b0f7556c166edeee2085; cpu16sim.py 6d3b53e241085d4f686af59a06cb5a3c05315d37; cpu16frames.py 2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7; cpu16_isa.json 7cc7427ae08bd042e4ec007aab8f3458257d5742. Retained 272-byte Lookup2D excerpt SHA-256 ffed57c7c833dcc2f7460d89ed9614486e42effbcc93b0710f1cab2a5273c0c0. No new full-ROM fetch or hash.

Reused 32 deterministic valid synthetic axis/output fixtures from CAL56; translated outputs to signed byte values and selected the annotated signed format as a hypothesis. No production calibration data, malformed input, ECU I/O, or changes to the firmware. Tested all 256 input values per fixture in both CPU and RawFrameCPU. Compared accumulator A interpreted as signed byte against the prior independent integer interpolation formula applied to signed endpoints. Same underlying CPU interpreter, not independent CPU implementations.

| Class | Per mode cases | Per mode mismatch | Both modes cases | Both modes mismatch |
|---|---:|---:|---:|---:|
| Clamped | 3292 | 0 | 6584 | 0 |
| Exact knot | 284 | 28 | 568 | 56 |
| Interior | 4616 | 4398 | 9232 | 8796 |
| Total | 8192 | 4426 | 16384 | 8852 |

Both modes executed 443196 instructions each, total 886392. Both have 3766 matching cases each (7532 total). Interior same-sign and cross-sign subsets both contain disagreements. Max absolute numerical difference 255. Alternative unsigned endpoint arithmetic also does not universally agree (4915/8192 matches per mode). All checked E/Y/Z/K/SP/SK preservation and code/input-table integrity assertions show zero discrepancy. These are ordinary nominal numerical observations, not a full write-set audit.

Exact-knot mismatches exclude a rounding-only explanation. The signed format identification, annotation/decoder correspondence and instruction-level semantics require reconciliation; no proven core or stock firmware defect is claimed. CAL56 unsigned nominal evidence unchanged. No sign-format admission or tuning change.

## Reproducibility

Published tools/stock_05269854_lookup_signed_review.py at commit 3c5c378dff58ab5e3bfc556a7291d953032ed723, exact local and re-fetched remote Git blob 6c5b0fbad4bf5592cbe80171d11fcffec9b61234. SHA-256 3c8debe6bb29d306516f60b96b45c30793a07500efa552052e29b5ab57bf11c4. Local py_compile PASS; executed portable script against the verified excerpt, exit 1 deliberately signaling unresolved numerical discrepancy, full aggregate log SHA-256 ca7a645c9bade36cbe6a13e4b73c43249a710f991391d41e5b29780efc3918cc. Earlier exploratory and classification runs omitted from counts. 8192 distinct fixture/input tuples per mode, not independent historical coverage.

## Disposition

Signed-format hypothesis OPEN; three of twelve startup callees retain partial nominal qualification only. Full startup, IRQ, timing, indirect ownership, physical retention and full ROM execution remain open. No core, firmware, ASM, FLASH, calibration values, XDF, generator, CI or hardware changes. S01 OPEN.
