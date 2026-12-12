# B01-DTC-PENDING-AGING-13B — owner-run intake, 2026-12-12

**4/4 observational NATIVE PASS**, 1020 additional foreground passes, four naturally scheduled FaultPendingAge invocations, eight actual pending counter decrements, zero expiries. No directed pending RAM injection. Existing initial synthetic SRI seed 032F retained as scenario context. Local B01 148, B02 269, total 417; additive independent full-history count 0. 13A directed matrix remains separate: 6548 executions, 6468 distinct ROM/input pairs.

## Artifact verification
Actual supplied ZIP B01_DTC_PENDING_AGING_13B_NATIVE_20261212_002551_288367.zip, 123457 bytes, SHA-256 66b79695a70d051106713e86554d580fbc8a673b2c2bd1a0ef5666f5901acd91.
- result.json: 4ddea627ed9bf610237781ade79310195329d4268b6f94be76549c9e8907a7c5
- full.log: e572f3c8c6119d141f7d625432210e9744291beb2203a4d45ab670649d9c11a3
- runner.py: dcc9e153f94535f1fb8462fcf931ec6ccdddc0b565cbc4b9ae5ab5aac4fe3747; Git blob 49a24355c71f8e7504055de9869a7103638cd61f
- aging_runner.py: 76044103451a06a51c62de102f3b6a0decebfea071c94b66cb478e673e174cf7; Git blob d67670bf9a56ad9783936b55d35883cf40460d6b
- base_runner.py: cfe2eb88eae9bbd5efdefcf6504c74ea8b115e0c734077338c514daa8a56d743; Git blob d6bffd9430d3c6cbb4c5c68e8383b094477ec845

ZIP CRC 5/5, declared hashes 4/4, Python compilation 3/3; computed runner blob identities match group HEAD 467025db5c47c32d782948067cf5ec3d6de56729. Exact JSON/log equality: 1020 samples, 1360 ReportFault records, four age records. Independently checked all 1020 counter values, four initial baseline and four 52-loop prefix digests against the reported/published pins, four state transitions and eight changed-byte writes. Prior 12B/12C raw archives not reopened in this intake; comparison uses their pinned digest representation. Recomputed 122-entry canonical Git manifest b5efc25ecb7a5edd4ddcbc695c43578df5c1e3095236e20bf371476d33d40975 matches prior verified Stock pin 804af3afbc053940aba680dd3c234df2c558ce55. ROM identity reported by runner, raw ROMs absent. No independent native rerun.

## Natural scheduling and transitions
| ROM | Caller PC | Entry PC | Entry clock | Pending IDs hex | Count1 | Count2 |
|---|---|---|---:|---|---|---|
| 04887050 | 0D170 | 1BA1A | 29192180 | 8B / 2C | 5->4 | 14->13 |
| 04887051 | 0D170 | 1BA1A | 29193424 | 0A / 2C | 5->4 | 14->13 |
| 05293013AC | 0D2B0 | 1E336 | 29199002 | 0A / 2C | 5->4 | 14->13 |
| 05293014AC | 0D2B0 | 1E336 | 29198258 | 8B / 2C | 5->4 | 14->13 |

Each invocation at additional pass 127, MainLoopCounter 80 hex, phase 00, ISR depth zero. Counter advances from 1 to 0 over 255 additional passes; exactly one natural age call per observed window. All age pre/post states match reference; replay of actual changed-byte writes reproduces final state. Write PCs A 1BA22/1BA30, B 1E33E/1E34C. Entry to RTS instruction boundary 82 model clocks each (not full call/return latency or physical timing). Both identifiers retained; work pair zero throughout age call. No natural expiry or nonzero work-pair aging observed. Distinct pending ID selections 8B versus 0A are image-local observations, not yet an explanation of monitor provenance or a verified P-code mapping. At final boundary each case has counts 20/13, P1495 target memory/set bits both true. 340 raw ReportFault records per ROM over extension, not 340 stored DTCs.

13B CLOSED for selected natural scheduling and decrement histories. Natural expiry and active work-pair lifecycle remain OPEN; 13A already covers directed branches. Next: determine feasibility of natural expiry in bounded unmodified foreground histories or proceed to freeze-frame payload provenance if no new qualifying inputs; do not re-count existing histories or assert that natural expiry was observed. Physical EEPROM persistence and remaining individual profiles OPEN. Only evidence report published, original archive retained externally. No firmware/calibration/emulator changes.
