# TCC-MAIN-OBS-01 — owner archive review (2026-12-12)

**PARTIAL: scoped stationary RESET/MAIN observation and call order PASS; original strict phase-continuity assertion FAIL.** No replacement of the original assertion or claim of uninterrupted phase continuity.

- Source: c1c27611af370f5a1e6a0342215c2caac6e066d6.
- Runner commit 91a9b9c7e0d12e8576be0b01f370dfc3a8e31e13, blob de790eccdbe5f472991e1d3540c50c1940f8d662, SHA-256 6714997a4edafd6586d2bd9e46989ab678a2ecfcbac060237f5d1c1a43afab7a.
- Owner ZIP 07_TCC_MAIN_OBS_01_20261212_015202_357348.zip, SHA-256 9dfb509b18dd9157aa3231b9084166e9602318c21ddfc52afedec03867bb1954; four CRCs pass. CSV SHA-256 145b23cf0984de73492bf540281f42b5fba1db70bd04d4dc9249df065c0c9e5e; full.log SHA-256 ab16089853865e266d06cc07378e5add59f7a6035e1f7f8f1631995f67e59268.
- Offline review log 07_TCC_MAIN_OBS_01_REVIEW_20261212.log SHA-256 9770a3709ec7c47d24f8107efe7d9952ae32dc42a5e3e8323ab438cb350a0f04.
- Owner WSL Python 3.14.4, fixture blob 095e72114092887429cb8c0abbbee068cd15514f. Nine dependency checks and exact original 05269854 SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38 PASS in owner log; underlying ROM and dependencies absent from archive, not independently rehashed. Review Python 3.13.5; no execution of owner code.

## Observed trajectory

RESET reached MAIN and simulation ran to the planned 5.8 modeled seconds at 800 rpm. No reported cam errors or division overflow. 1461 CSV rows, 485 completed control calls and 243 completed monitor calls. All 485 observed groups have control entry/return then monitor entry/return exactly on odd observed phases; all within-group phases match. Consecutive control entry phases advance modulo 256 in 482/484 intervals. Exceptions (clock, phase -> clock, phase): (653548,3 -> 854408,1), (1455698,4 -> 1674022,0). Bank0 lines 5483 and 5538 explicitly clear the overlapping word at RAM offset 010B in crank/cam-related interrupt paths. This refutes a universal uninterrupted phase invariant, but the actual writers of the two observed discontinuities are not traced. Preserve the original result BLOCKED_OR_FAIL and its traceback.

| Input MAP/TPS | Control calls | Processed MAP (counts) | Working TPS | Baseline | Relative |
|---|---:|---|---:|---:|---:|
| 77/40 | 168 | 95 (168) | 40 | 3 | 37 |
| 55/65 | 167 | 95 (2), 74 (165) | 65 | 3 | 62 |
| 95/40 | 150 | 74 (1), 112 (149) | 40 | 3 | 37 |

All 485 control outputs are logical Release, delay zero, MAP latch bits clear. Prior MAP snapshot and conditional reference refresh match source at 485/485 calls; 60 calls occur at refresh phases. All 243 monitor calls have zero test/failure/stability counters. Both Blend16 outputs match the prior mathematical reference at all 486 observed output values; this is a trace comparison, not additional standalone arithmetic coverage. Median control-entry interval 200862 clocks (11.972308 modeled ms), monitor-entry interval 401328 clocks (23.921013 modeled ms); approximate fixture clock, no physical timing.

## Disposition

One new owner trajectory with completed execution and a failed overly strict assertion; scoped call-order and stationary release observations accepted, no overall native PASS. No repeated native execution or global additive coverage increment from review. Exact phase-write provenance OPEN. Moving Apply/Hold/Release OPEN: speed zero, drive flags zero, processed coolant 154; qualify VSS, P/N input and temperature admission before moving-state observation. Full physical qualification DEFERRED. No stock firmware, emulator, calibration, CI or hardware changes. This report is documentation only on group 07 branch.
