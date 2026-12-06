# TCC-18 — TPS processing evidence and catalogue coverage reconciliation

Date: 2026-12-06. Scope: documentary reconciliation of ordinary stock sensor processing, no new processor execution. Preflight shared JSON register blob 3cab70932c7caaaa7b9a4098cc814db2bc0818a8 (348 deltas); TCC-17 present, TCC-18 absent. Physical verification remains deferred to the final stage.

## Reuse of existing MAIN-43 qualification

Current docs/en/shutdown-256k-audit.md blob 6f4c1814ca92c26582f917edced8bd8ff32b4ec3 reports the historical exact-ROM instruction-model comparison of MapTpsFilters on all twelve original ROMs: 5760 isolated calls and 37440 sequential calls, total 43200, zero discrepancies against the selected independent arithmetic. Two frame modes share the instruction interpreter. Supplied call order and ordinary selected measurement states; not proof of autonomous scheduling or complete firmware behavior. Historical exploratory runners not published as standalone regressions in that report. No rerun or increment of execution totals here.

Nine previously compared standalone source bodies group into six 66-instruction variants (A/B/854/C pair/D) and three 75-instruction variants (E/F/G); five lexical FilterWord call sites per body. E/F/G have an additional PurgeLoad-dependent coefficient path. Preserve this distinction rather than assuming full filter equivalence. The earlier fixed-TPS MAP composition and subsequent varying-TPS filter matrices cover different scopes; do not sum them as independent TPS learning coverage.

## New catalogue inventory

Automatically parsed seven current representative catalogue blobs (same pins as TCC-12), selecting exact case-sensitive prefixes ThrottleClose, TpsFilter, ThrottleClosed and ThrottleOpen in the named-record column. Results are catalogue entries, not new runtime cases or independently verified physical units.

| Family | Selected named entries | Common entries |
|---|---:|---:|
| A | 4 | 4 |
| B | 4 | 4 |
| C | 4 | 4 |
| D | 11 | 4 |
| E | 11 | 4 |
| F | 11 | 4 |
| G | 11 | 4 |
| Total | 56 | 28 |

Four common names: TpsFilterRiseCoolant, TpsFilterFallCoolant, ThrottleClosedResetMargin, ThrottleClosedDefault. Seven additional names per D/E/F/G = 28 entries. Absence by name from A/B/C is not evidence of absent behavior. No values, control modifications, or fault-state behavior inferred. This narrows the documentary coverage gap in the learned-position domain.

## FCC, Bench and owner archive

FCC src/code/32_throttle_baro.asm blob 7bfb8b600faf2914ff6a91e3bb0810cc187ab12f documents minimum-throttle learning MINTHR. FCC docs/en/io_map.md blob ba4d0eb26d1105c896b0bab8c92885a0f7f22eae identifies the ordinary TPS input and LastTpsVolts. Neither is a physical angle qualification. ECU-Test-Bench studio/Studio/SensorProfile.cs blob 56798729a8b886394eb08ab20a919d2f7a8d6755 defines TPS percent via an explicit monotonic sensor curve with no extrapolation; studio/README.md blob 98de246f93dfa32ebe72532d8db96d97531a81ca separates nominal versus physical voltage basis and ADC calibration. Do not substitute the bench's operator-defined TPS percentage for an ECU processed count.

Read two exact archive members from p05269854-audit.rar using libarchive, no scripts executed:
- recore/docs/catalogue/05269854-recore-preflight.md, 30153 bytes, SHA-256 0f0c7b4b895a26c9430e54833071bf02d6750fcf611ba79c0381003398e061d6: three lines match TPS/throttle search, includes historical supplied-throttle replay, no independent closed-position learning qualification found.
- sbec3/docs/en/shutdown-256k-audit.md, 4772 bytes, SHA-256 31ccb6ced01a2360adced6f8a106e63347a3051776876907382c93917214a334: no TPS/throttle/MapTpsFilters/ThrottleClosedLearn lexical matches. Current GitHub document is more complete for this topic. Archive-wide integrity not tested.

## Disposition

CLOSED for catalogue inventory and documentary filter evidence reuse. Selected nominal filter arithmetic already qualified historically; complete learned-position processing, producer integration, exact cross-family speed scaling, dynamic TCC qualification remain OPEN. No new stock execution, no count inflation, no source/calibration/CI/hardware/emulator/profile changes. Physical measurements deferred to final stage.
