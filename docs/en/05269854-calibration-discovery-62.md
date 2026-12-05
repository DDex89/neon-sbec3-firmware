# CAL-DISCOVERY-62 — aggregate numerical overlap bounds

2026-12-05. Arithmetic-only continuation of CAL61. No emulator or firmware execution in this pass. Re-read published CAL59, CAL60, CAL61 and signed observation runner; the runner emits aggregate counters, not individual case values.

Per shared-interpreter mode, N=8192, signed-reference agreement S=3766, unsigned-reference agreement U=4915. CAL61's mathematical reference comparison establishes 1629 differing-reference cases (cross-sign interiors) and 6563 equal-reference cases (3292 clamps, 284 knots, 2987 same-sign interiors). CAL59 reports all 3292 clamps match and 256/284 knots match. Therefore at least 3548 cases match both references.

Let t be the number of cases matching both. Necessarily 3548 <= t <= 3766. Exhaustively enumerated the integer overlap constraints in Python: 219 feasible t values.

| Quantity per mode | Lower bound | Upper bound |
|---|---:|---:|
| Both references match observed output | 3548 | 3766 |
| Signed only matches | 0 | 218 |
| Unsigned only matches | 1149 | 1367 |
| Neither matches, differing-reference cases | 44 | 480 |
| Neither matches, equal-reference cases | 2797 | 3015 |
| Same-sign interior matches | 0 | 218 |
| Same-sign interior signed-reference discrepancies | 2769 | 2987 |
| Cross-sign interior signed-reference discrepancies | 1411 | 1629 |

Derivation: signed-only=3766-t; unsigned-only=4915-t; neither on differing-reference cases=1629-(3766-t)-(4915-t); shared-reference failures=6563-t; same-sign interior matches=t-3548. These bounds follow from published aggregate counts and reference equality partition, not a new per-case observation. They imply at least 2769/2987 (92.70%) same-sign interior discrepancies; at least 2797 outputs fail both reference interpretations even where both predict the same numerical output. A simple signed-versus-unsigned interpretation switch cannot explain the observations. All 28 failing knots per mode necessarily disagree with both references. Individual knot identities are not recoverable from the aggregate counters.

Next evidence needed: per-case nominal numerical observations from the previously verified isolated test, starting with the exact knots. Do not claim a specific failure mechanism from aggregate counts alone.

CAL62 aggregate analysis complete; signed Lookup2D contract/root cause and S01 OPEN. No new unique test inputs, ECU calls, or hardware qualification. No ASM, FLASH, core, calibration, XDF, generator, CI or hardware changes. No full original firmware execution.
