# Group 04 — remote evidence integrity and dependency delta, 2026-12-17

Evidence ID GROUP04-REMOTE-EVIDENCE-DEPENDENCY-AUDIT-20261217. Input branch HEAD 92fe6b679fa8f70c4bf6bc5efa09483f79250eaa; main a12746d82580438387eb2fbb419f24ff79db10bb, merge base equals main, 79 ahead / 0 behind, changed paths recorded in GitHub compare response. Previous checkpoint de912ea167012242c2dd4d36c953822596d02cab is an ancestor, one additional documentary commit. No rebase or merge.

## Independent remote byte readback

Fetched five complete GitHub contents payloads at the pinned input SHA, decoded base64 and independently calculated SHA-256 using a JavaScript implementation checked against the standard abc test vector. All five declared hashes and byte counts match.

| Artifact | Bytes | SHA-256 | Result |
|---|---:|---|---|
| ADC ENTRY ZIP | 4227 | 2625c42f725b642ef47e785b02ecd89fb70109f4437d947de2bbe2c4856ae8ab | MATCH |
| ADC ADMISSION ZIP | 5247 | 45f500daeaf6f077325ffab6dc7fe61e06d9902b21cac9738ee57ef4c1e20fa2 | MATCH |
| AH PRE_MAIN rendered log | 72243 | fc654ffc3cdc69407baf16f711763b29e61ac0286006fd278680ede60246d0c3 | MATCH |
| AH TIMER_GATES rendered log | 59433 | b3fe91d480588239d45120865b78cba309b614b5d28624e4054f09d1505291d5 | MATCH |
| AH FINAL_COMPOSITION rendered log | 4986 | 872ab44444e4147abfe53e5e5c802e1117698023174a4edbdb6761376705ad19 | MATCH |

[ADC entry](b04-warm-reset-adc-entry-2026-12-17/README.md), [ADC admission](b04-warm-reset-adc-admission-2026-12-17/README.md), [AH rendered recovery](b04-ah-rendered-log-recovery-2026-12-17/README.md). ZIP member decompression/CRC and internal manifests not independently rerun in this pass. Remote hash equality verifies published bytes against declared hashes, not the provenance of original historical log bytes.

## AH independent row recount

Parsed complete decoded remote log bytes: lines starting PASS followed by space, exactly one extracted steps value per counted line (no missing values); unique full PASS lines per file.

| Log | PASS | Distinct full lines | Steps | Explicit EXIT lines |
|---|---:|---:|---:|---:|
| PRE_MAIN | 1048 | 1048 | 339520 | 0 |
| TIMER_GATES | 1136 | 1136 | 24084 | 0 |
| FINAL_COMPOSITION | 56 | 56 | 81856 | 0 |
| Total | 2240 | 2240 within respective logs | 445460 | 0 |

Matches prior recovery report. Historical rendered evidence only, not extra execution coverage or original authenticity. Final composition 48 entry observations and 8 waits per historical totals, not First Main execution.

## Group 05 dependency delta

ECU-Test-Bench ecu/05-cpu16-emulator HEAD 0262ef4d471056922ae2cbb7f320495cc5fda417, 13 ahead / 0 behind relative to ccc8d00c94fec677569274d7446ea0a31b29349f. Reviewed changed-path list and three RESULT.md files (COORDINATOR_AUDIT01: 43 fixtures / 548 assertions; HARDENED01: 98 / 590; IACK01: 120 / 3326). These are group 05 scoped reported native results, not rerun here. Diagnostic receipts, boundary integrity, logical interrupt handoff do not demonstrate the specific retained-reset ADC data availability or E2.4 peripheral contract. No applicable qualification identified in this delta; not an exhaustive audit of all historical group 05 files.

Group 04 requests explicit qualified model identity, initial ADC result validity and availability from retained reset state, subsequent conversion lifecycle and synthetic sample provenance, plus applicable E2.4 peripheral response contract. Keep guard unchanged until dependency admission. Warm reset ADC entry 32/32; first ADC data access guard stops 32/32; complete ADC 0/32. Additional completed steps 376 + 144 across same 32 histories; no repeated-prefix credit. E2.4 0/16 separately seeded histories; do not merge denominators. Full lifecycle OPEN 7/7, paired EEPROM admission 0/7, physical deferred.

Registration candidate for group 01. No direct inter-chat delivery, new CPU execution, firmware/calibration/common-model changes, CI run or main merge.
