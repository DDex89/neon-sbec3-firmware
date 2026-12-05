# MAIN-45 — nominal Family C lookup-domain review

2026-12-05. Read-only analysis of the published calibration difference document at b379d92d9efe2f799c55bf4b55d810e12e55664e. This follows the MAIN-45 annotation and division-dependency reviews. No firmware, emulator or calibration changes.

## Published table domain check

Parsed the two pair-form table entries in docs/diffs/05293148AA_05007038.md, including unchanged-byte markers, in the explicitly documented direction 05293148AA -> 05007038. Checked strictly increasing axes and classified all 256 unsigned input values for each of four variant/table combinations. Used exact integer numerators to compare weighted-endpoint linear interpolation with the equivalent difference-based rational expression and verify endpoint bounds on interior inputs. This is a numerical reference check, not an execution of the OEM lookup or a claim about its rounding.

| Source | Historical table label | Points | Positive intervals | Exact knots | Interior inputs | Outside axis | Interior discrepancies |
|---|---|---:|---:|---:|---:|---:|---:|
| 05293148AA | BaroFuel | 5 | 4 | 5 | 154 | 97 | 0 |
| 05007038 | BaroFuel | 5 | 4 | 5 | 154 | 97 | 0 |
| 05293148AA | InjectorDeadTime | 4 | 3 | 4 | 78 | 174 | 0 |
| 05007038 | InjectorDeadTime | 4 | 3 | 4 | 78 | 174 | 0 |
| Total | | 18 | 14 | 18 | 464 | 542 | 0 |

All 14 adjacent axis intervals are positive. Of 1,024 classified input/table cases, 464 received the independent rational arithmetic comparison. Exact knots and outside-axis inputs were counted, not executed through the stock routine. The result is limited to the published table data; no independent ROM hash or physical-unit claim. The nominal interpolation interval property does not prove every actual divisor, intermediate state or instruction flag encountered by firmware. The prior 8,192 Family C modeled calls are retained as historical evidence, not counted again.

## Candidate CPU16 status

Concurrent commit eda64ccb669c6782dd5ee00b32d11bbc35b1052a reports selected stock regression on baseline and candidate: 85,268 completed simtest comparisons plus 4,340 Family C fixtures per core, totaling 179,216 across both; six complete simtest ROMs and one partial G run. The selected stock runs observed IDIV and no other division mnemonic. G stopped at a missing annotation key on both versions. This supports continued ordinary stock-regression work, but does not rerun the MAIN-39 correction matrix or MAIN-41/42/43 composition matrices. Candidate remains unmerged. CAL53 separately reports 131,584 nominal routine calls in a sparse-image model with the baseline core; do not include these in MAIN totals.

## Disposition

No original MAIN-43 runner is necessary to establish this independent numerical table-domain evidence. Full MAIN replay against the corrected interpreter, OEM instruction-level arithmetic, actual sensor publication timing and physical retention remain unqualified. No new CPU16 execution in this pass. Historical MAIN count remains 200,576. MAIN-45/B03/B04/S01 OPEN. No ASM/FLASH/XDF/calibration/emulator/CI/hardware changes.
