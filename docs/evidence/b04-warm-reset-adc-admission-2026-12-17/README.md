# B04 — continuous warm Reset to first ADC data access admission

Evidence ID B04-WARM-RESET-ADC-ADMISSION-20261217. Group 04. Starting branch 1aa86b0574549adc8b002bd59b198685eae77d5b. Actual local CPython 3.13.5 run, exit 0. Reopened the original initial composition archive SHA-256 6d101f400229f193e71c505f9fba641df7c635844d4063d673f5230878cbc3d7 and prior [ADC entry bridge archive](../b04-warm-reset-adc-entry-2026-12-17/B04_WARM_RESET_ADC_ENTRY_20261217.zip) SHA-256 2625c42f725b642ef47e785b02ecd89fb70109f4437d947de2bbe2c4856ae8ab. Both CRCs clean; bridge manifest verified. Exact original model Git pins and all four full ROM SHA-256 identities rechecked. Replayed the 32 warm histories with unchanged original fixture guard, retaining the same CPU instance. All 32 previous prefix step counts, pre-bridge RAM digests, bridge step counts and endpoint RAM digests match. Continued from the existing ADC entry until the first explicitly rejected peripheral access. No new device response, no forced PC jump or RAM/register reseed.

| ROM | Replayed cases | Additional retired instructions | Guard stops | Completed ADC |
|---|---:|---:|---:|---:|
| AI | 8 | 32 | 8 | 0 |
| AJ | 8 | 32 | 8 | 0 |
| F | 8 | 32 | 8 | 0 |
| G | 8 | 48 | 8 | 0 |
| Total | 32 | 144 | 32 | 0 |

AI/AJ/F each complete four instructions per case. G seed 00 completes five per case, seed 55 seven per case. All 32 stop at the first ADC result-register read outside the retained Reset fixture's admitted device scope: 24 common-family and 8 G observations. Three changed RAM bytes and three recorded write events for each common-family case and G seed 00; four changed bytes and five write events per G seed 55. These are observed state changes, not evidence of rollback or fault atomicity. Original FLASH preserved 32/32. Model counter advances 176 across this new segment, including 32 interrupted instruction attempts excluded from retired totals. Prior 360888 Reset and 376 entry-bridge instructions replayed without extra coverage credit. Total completed instructions in this run 361408. No new complete ADC trajectories.

Primary [exact ZIP](B04_WARM_RESET_ADC_ADMISSION_20261217.zip), 5247 bytes, SHA-256 45f500daeaf6f077325ffab6dc7fe61e06d9902b21cac9738ee57ef4c1e20fa2, Git blob 576e7da1d44e280c24c42a63bf668c79b13fcb61. Five member CRC checks and four member SHA-256 checks PASS. Includes observer source, stdout, all 32 original result rows and summary. Original ZIP published at ee5f582407789e2d8e1dd5e1c88f6f9bff71a932 via GitHub API, exact base64 readback and local expected Git identity match. No repacking.

## Dependency handoff

The initial ADC data access is now a reproducible same-instance boundary, not a firmware defect. The historical isolated ADC fixture supplied its own initial peripheral samples; those samples were never part of the retained Reset fixture. Group 05 owns common peripheral behavior. Request a qualified model identity and input-state contract covering initial ADC result availability, data validity and subsequent conversion lifecycle with retained CPU state and explicit synthetic sample provenance. Existing generic coordinator progress is not by itself evidence of applicability. Last observed group-05 HEAD ccc8d00c94fec677569274d7446ea0a31b29349f; no claim of exhaustive review of that branch. Keep original fixture guard unchanged; no new common peripheral policy in group 04. ADC completion 0/32 OPEN, E2.4–6 OPEN, full lifecycle OPEN. Group 01 registration candidate; no direct cross-chat delivery asserted. No changes to firmware, calibration, common CPU model, CI, main or other groups.
