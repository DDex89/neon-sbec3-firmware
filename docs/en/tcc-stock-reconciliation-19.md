# TCC-19 — nominal TPS initialization and retention evidence reconciliation

Date: 2026-12-06. Scope: read-only catalogue and documentary comparison; no new CPU execution. Preflight shared register blob 047b8c6a341441addb34cbf57c3879f77fd6eba6 (352 deltas); TCC-18 present; TCC-19 path absent. Physical qualification deferred to final stage.

## Catalogue comparison

Seven representative catalogue blobs match TCC-12 pins. Automatically parsed three exact scalar names, checking declared one-byte size and decimal raw value. No physical units assigned by catalogue. Eighteen present entries out of 21 name/ROM checks.

| Family | ThrottleClosedDefault | ThrottleClosedResetMargin | ThrottleFilterInit |
|---|---:|---:|---:|
| A | 92 | 3 | not named |
| B | 92 | 3 | not named |
| C | 61 | 3 | not named |
| D | 92 | 3 | 8 |
| E | 92 | 3 | 8 |
| F | 92 | 3 | 8 |
| G | 92 | 3 | 14 |

C default differs from the other representatives by 31 raw counts (33.695652 percent relative to 92). G initial filter state differs by six raw counts (75 percent relative to 8). This is arithmetic on catalogue values, not physical throttle travel or response-rate equivalence. Reset margin is identical across all seven representatives. Missing names are not evidence of zero values or absent behavior. Fourteen of the entries overlap TCC-18 inventory; four ThrottleFilterInit entries are newly included by name in this scoped inventory. No previous inventory totals altered.

## Initialization and retention evidence

FCC docs/en/reset-retention-audit.md blob 2bc2a091a62be80846bdb83fc28dfb6ba2f9a0a6 explicitly documents MINTHR cold initialization and common TPS acquisition initialization. Existing general reset and retention regressions are not automatically TPS-learning regressions. SBEC3 docs/en/reset-128k-context.md blob e6a592c22c50a4d69d764ca87f3fc92190f14937 and docs/en/eeprom-128k-audit.md blob 6a15a1b4e3437a7c81cd940ac3b4b96a95889655 were checked for TPS-specific evidence; no dedicated learned-position persistence qualification identified. This is a scoped negative documentary finding, not proof that retention is absent. SBEC3 docs/en/open-questions.md blob 11eba94699cd7ccb39e55959de436ba1e2dd9db3 explicitly marks two learning-state annotations as probable; keep them provisional. Do not equate calibrated default, filter initialization, learned minimum, processed throttle or retained state. The owner EEPROM is not interpreted in this pass.

## Disposition

CLOSED for catalogue comparison and scoped documentary evidence inventory. Overall TCC-19 PARTIAL: specific stock learning lifecycle and cold/warm learned-position recovery, 05269854 exact annotation correspondence, processed TPS producer integration and TCC dynamics remain OPEN. No new native execution or original-image reread; no source, calibration, CI, emulator, hardware or profile edits. Physical qualification deferred to final stage.
