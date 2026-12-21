# Group 03 — ROM-PROFILE-15 — Natural P1487 threshold and freeze-frame priority

Source commit `c026a839f62ef63203b4947e27656ffddf05cfff`. The CPU16 model executed each original ROM from boot for 48 candidate cycles with an imposed 150 to 1500 rpm ramp. All five runs reproduced the first 279 MainLoop pass boundaries and the complete stage 14 ReportFault, variant and watched write histories through that boundary. No forced faults, RAM seeding, direct calls or ROM edits.

## Observed behavior

| ROM | Variant visits | P1487 calls | First carry set | MilFaultCount at first success | Active and latched at end |
|---|---:|---:|---:|---|---|
| 04887050 | 42 | 42 | 39 | 1 → 2 | yes |
| 04887051 | 42 | 42 | none | — | no |
| 05293013AC | 42 | 42 | none | — | no |
| 05293014AC | 42 | 42 | 39 | 2 → 3 | yes |
| 05269854 | 42 | 0 | none | — | no |

Both C3 rows first set carry on MainLoop pass 306 (one-based). Attempts 1–7 met rows 183 and 44. Attempts 8–11 met rows 18 and 44. This corrects the initial stage 14 description. Attempts 12–39 executed 28 increments interrupted by one 7 → 6 aging decrement. The last increment took slot 1 from 26 to 27. The same call cleared slot 1 and preserved slot 2. The maximum in post-return snapshots is therefore 26. The threshold is visible in the instruction writes. Three duplicate calls per ROM returned carry set with no watched writes or further capture calls. Both 03 controls with open variant gates executed seven instructions per target call, with no watched writes. The remaining variant skipped all 42 calls.

| Threshold action | 04887050 PC | 05293014AC PC |
|---|---|---|
| INC pending count | $1BD84 | $1E6C8 |
| CLR pending count | $1BD94 | $1E6D8 |
| STAB latched bit mask $08 | $1BDC8 | $1E70C |
| INC MilFaultCount | $1BDCE | $1E712 |
| STAB active bit mask $08 | $1BDDC | $1E722 |
| STAA FreezeFrameFault | $1BDF0 | $1E736 |
| FreezeFrameCapture entry | $1F85A | $1F904 |
| LBLS to exit | $1F864 → $1F8D0 | $1F90E → $1F99A |

Both threshold frames wrote the fault list head and changed FreezeFrameFault from row 18 to 139. DiagStatusFlags stayed at $AD with bit 2 already set. The recorded instruction path inside FreezeFrameCapture took the priority exit after CMPA FreezeFrame00, before the first payload store. The existing capture survived this call. The exact stored priority and ownership of that payload were not directly sampled. A subsequent update outside these calls remains unverified. MilFaultCount is an internal count. Physical lamp output and real QSPI behavior require bench evidence.

## Verification and reproduction

Five fresh sessions, 332 passes each, 1660 total. The 1951 natural ReportFault frames include 168 P1487 entries. The runner passed 75/75 checks. Offline replay checked 11623 watched writes, 3902 call snapshots and decoded target execution paths, passing 82/82 checks. The regression suite rejected all 29 deliberately corrupted copies. Offline checks add no native sessions. Historical coverage remains 417, additive coverage 0, qualified runtime profiles 0.

- [Original summary and archive hashes](originals/GROUP03_PROFILE_QSPI_LATCH_20261221_005249_658800Z_SUMMARY.json)
- [Replay receipt and threshold writes](ROM-PROFILE-15-qspi-latch-2026-12-21.json)
- [Mutation results](originals/GROUP03_QSPI_LATCH_MUTATIONS_20261221.txt)

Run from repository root with the five exact images under ROM_DIR. Use the archived summary to verify existing evidence or substitute the new summary to verify a fresh run.

```sh
python tools/qualification/run_group03_profile_qspi_latch.py --rom-dir ROM_DIR --out NEW_OUTPUT
S=docs/evidence/b01-warm-pass-history-2026-12-11/originals/GROUP03_PROFILE_QSPI_LATCH_20261221_005249_658800Z_SUMMARY.json
python tools/qualification/verify_group03_profile_qspi_latch.py --rom-dir ROM_DIR --summary "$S" --out replay.json
python tools/qualification/test_group03_profile_qspi_latch.py --rom-dir ROM_DIR --summary "$S"
```

Future measurements should trace FreezeFrame00, FreezeFrame01 and the payload across all writers, including later processing of the update flag. Group 03 evidence remains separate from runtime and hardware qualification.
