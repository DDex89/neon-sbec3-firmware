# MAIN-56 — constant-input filter settling reference

2026-12-05. Owner directed postponement of the disputed Lookup2D provenance/format question while continuing independent work. CAL63–66 evidence and BLOCKED_PROVENANCE disposition remain intact; no further excerpt recovery, execution, or format hypotheses in this pass.

Actual local execution of a standalone mathematical Python model, with no ECU interpreter, ROM, production calibration, hardware or scheduler. For word w in 0..65535, byte target t in 0..255 and coefficient c in 0..255, the nominal recurrence is w'=256t if c=0, otherwise w'=w+c(t-floor(w/256)). Settling means floor(w/256)=t, not equality of the entire fixed-point word. For rising inputs, the positive distance to the target byte interval is 256t-w; for falling inputs it is w-(256t+255). Every positive distance d is at most 65280. For c>0, the next positive distance, if any, is d-ceil(d/256)c. This is strictly smaller than d, and the update cannot cross the target byte interval. Thus the finite dynamic program covers the constant-target distance/coefficient domain, with equivalent translated rising/falling cases. The zero coefficient sets the entire word to 256t in one update.

| Metric | Count |
|---|---:|
| Positive distance/coefficient states | 16646400 |
| Direct word-trajectory comparisons | 12623 |
| Zero-coefficient checks | 2048 |
| Assertion discrepancies | 0 |

Worst update counts for coefficients 1, 2, 16, 32, 64, 128, 192, 255 respectively: 1564, 781, 96, 46, 22, 9, 5, 2. At c=0 maximum is one. An initially matching high byte needs zero updates; for c>0 the low byte can remain nonzero. No time-unit interpretation: actual scheduling frequency and conditions permitting a filter update are unqualified. Constant target and constant coefficient only, not arbitrary varying inputs. This mathematical proof and sampled direct recurrence cross-check do not establish new stock execution coverage or verify firmware instructions.

Published exact executed portable runner tools/filter_settling_reference.py at b3ca1173c4b009d11124f8f54be5fb74e8e7fc5e; local and independently re-fetched Git blob da0c3c09894d12455774df42ca1fe27976dbe314, local SHA-256 a71bb5c1a8422659871c3044b25d9a8517408707fb1d11448b3cbea022092496. Actual local rerun exit 0; stdout byte-identical to initial run (cmp exit 0), stdout SHA-256 8aaebb5ab4e292d9d701f6b1758bcfabc9c888c1f0f9b8f6ceaf66e391379f85; summary digest f17e03783b2a706896563f5796d7d92bc94e00269ac5cf4bb97c4c8035e11eb3. Counts are not doubled for the rerun.

Remaining independent work: distinguish qualified nominal arithmetic from actual measurement cadence, document unresolved adaptation lifecycle and retention evidence, complete non-Lookup2D auxiliary functional qualification where evidence permits. Physical work remains TODO. No new CPU16 executions; previously reported MAIN aggregate remains 1057600. No stock firmware, ASM, FLASH, calibration, XDF, emulator, CI or hardware changes. MAIN-56 mathematical contract PASS; full MAIN lifecycle and B03/B04/S01 OPEN.
