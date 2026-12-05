# CAL-DISCOVERY-61 — nominal numerical representation hypothesis screening

2026-12-05. Partial arithmetic-only continuation of [CAL60](05269854-calibration-discovery-60.md). Reconstructed the fixture generator from tools/stock_05269854_lookup_nominal.py (seed 562026, 32 strictly ordered synthetic tables, all 256 nominal input values). Used exact rational arithmetic with directional truncation as reference. 8192 cases, of which 5016 have integral references. No firmware excerpt or interpreter executed in this pass.

| Mathematical hypothesis | Mismatch | Integral mismatch | Outside floor/ceil | Error >1 |
|---|---:|---:|---:|---:|
| CAL60 observed, per interpreter mode | 4426 | 1467 | 4415 | 3225 |
| Unsigned byte interpolation, signed result | 1629 | 133 | 1629 | 1629 |
| Unsigned byte interpolation, offset-binary result | 8187 | 5011 | 8155 | 8155 |
| Offset-binary input, signed result | 8192 | 5016 | 8192 | 8192 |
| Signed endpoints, unsigned 8-bit delta, signed result | 1723 | 159 | 1723 | 1723 |
| Signed endpoints, signed 8-bit delta, signed result | 1276 | 124 | 1276 | 1276 |

Each candidate uses the same reference and synthetic domain; these are independent mathematical countermodels, not observed ECU outputs. The unsigned-interpolation model has 1629/1629 cross-sign interior mismatches, 0/2987 same-sign interior mismatches and 0/3576 endpoint/clamp/knot mismatches. The candidate aggregate signatures differ from CAL60; none alone explains the published observations. This does not rule out combinations or alternative contracts. It does not establish an interpreter defect.

CAL59 already reports 0/3292 clamped, 28/284 knot and 4398/4616 interior mismatches per mode, with disagreements in both same-sign and cross-sign interiors. This independently rules out the unsigned-interpolation-only countermodel (zero knot and same-sign mismatches). The 4915/8192 unsigned-endpoint agreement in CAL59 is an observed comparison with actual outputs, distinct from the countermodel-versus-reference comparisons above. Next: obtain per-case observed numeric results, starting with the 28 mismatching exact knots; distinguish the first numerical divergence in normal interpolation. Published aggregate counts do not identify individual cases or the cause. No new independent input cases or ECU execution coverage claimed.

Status: CAL61 partial, signed Lookup2D OPEN, root cause OPEN, S01 OPEN. No ASM, FLASH, core, calibrations, XDF, generators, CI or hardware changes. No full original firmware execution.
