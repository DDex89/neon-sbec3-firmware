# B04 AH — Pre-Main and Timer Gates historical log reconciliation

Evidence ID B04-AH-PRE-MAIN-TIMER-GATES-RECOUNT-20261215. Group 04. Input revision 11057a8b6f0a564b2570ce5b9896a0838f9edadc. Documentary verification of historical offline tests only.

The AH evidence index lists 1048 Pre-Main cases and 1136 Timer Gates cases. Read all rendered records of two owner Library logs: B04_AH_STARTUP_PRE_MAIN_2026-12-10.log (1054 lines, reported 72243 bytes) and B04_AH_STARTUP_TIMER_GATES_2026-12-10.log (1141 lines, reported 59433 bytes). Both headers report the same ROM SHA-256 and three CPU model pins as the historical AH index. Parsed all PASS records and summed their step fields independently of the TOTAL records.

| Log category | PASS records | Reported steps |
|---|---:|---:|
| Pre-Main table | 1024 | 99192 |
| Pre-Main wait | 24 | 240328 |
| Pre-Main subtotal | 1048 | 339520 |
| Timer initialization | 1024 | 11264 |
| TCNT | 80 | 2140 |
| SLOCK | 32 | 10680 |
| Timer Gates subtotal | 1136 | 24084 |
| Combined | 2184 | 363604 |

All five category counts and step sums match the original TOTAL records. No unparsed PASS records or identical PASS lines within either log. These are logged observations, not independently proven unique full-state trajectories. Historical reports count 8 expired Pre-Main waits, 20 TCNT waits and 8 lock waits in their respective log summaries; these are included in the totals, not additional cases. The separate tests and wait controls do not constitute an uninterrupted Reset-to-Main trajectory. No new execution, no additional coverage credit. No explicit process exit line in either retrieved log. Original report digest and source identity not independently established; exact-title report search returned logs only. Original raw log bytes not obtained in this pass.

Recount PASS for both evidence IDs; original report/log/runner byte archival remains OPEN. No changes to firmware, calibration, common model, CI, main, or other groups. No hardware or EEPROM qualification. B03/B04/S01 full lifecycle remains OPEN. Group 01 registration candidate only.
