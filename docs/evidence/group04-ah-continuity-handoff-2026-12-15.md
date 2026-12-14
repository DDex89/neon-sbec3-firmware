# Group 04 — AH continuity and shared-model dependency reconciliation

Evidence ID GROUP04-AH-CONTINUITY-HANDOFF-20261215. Input 483ea5dcad7e2df07a37fe20d0c32152dc1ff8e4. Documentary gate review; no new CPU execution.

Crank/Purge historical ID B04-AH-CRANK-PURGE-20261210: AH evidence index records 528 cases and historical report SHA-256 6045f3f5c830f1c677c53fffe0aa69997c09c7d97984341a9dfa2af7a9a27768. Exact-title search for the expected report, log and runner did not recover any of these three. No new primary verification or completion claim. Expected report/log names to locate: B04_AH_CRANK_PURGE_2026-12-10.md and B04_AH_CRANK_PURGE_2026-12-10.log (names inferred from ID and naming conventions; report digest is recorded, log digest unavailable). Do not substitute the four-ROM CrankFuel archive for AH.

## Evidence intake candidates

| Historical evidence | Reported cases | Reported steps independently recounted | Group 04 evidence |
|---|---:|---:|---|
| AH Final Composition | 56 | 81856 | [recount](b04-ah-final-composition-recount-2026-12-14.md) |
| AH O2/OBD | 1584 | 655864 | [recount](b04-ah-o2-obd-recount-2026-12-14.md) |
| AH Startup Diagnostics | 67840 | 474845 | [recount](b04-ah-startup-diag-recount-2026-12-14.md) |
| AH Startup NV | 14848 | 1360896 | [report/log/runner recovery](b04-ah-startup-nv-recovery-2026-12-15/README.md) |
| AH Pre-Main and Timer Gates | 2184 | 363604 | [recount](b04-ah-pre-main-timer-gates-recount-2026-12-15.md) |
| Arithmetic sum only | 86512 | 2937065 | No new coverage credit |

Counts are not unique lifecycle trajectories; diagnostic grouped records and bounded waits retain their original limitations. Only NV has the complete original report/log/runner archival closure in this table. Final-tail log records 48 MainLoop-entry observations and eight waits; no First Main execution asserted. The AH continuity gap remains OPEN.

Group 01: compared Bench main a4c99e614dd7d69fbaa5a2050acb9d56919884c7 RESEARCH_REGISTER.md (ca51aa5815e2236ff1b496f9a375d74fa2863c54) and STOCK_S01_WORKLIST.md (d5fe528044eb8ca539c67a7c1b11d344330835cb). All 13 inspected exact IDs absent from both files: B04-AH-CRANK-PURGE-20261210, B04-AH-STARTUP-TEMPERATURE-20261209, B04-AH-STARTUP-AUX-TEMP-20261209, B04-AH-STARTUP-TPS-20261210, B04-AH-STARTUP-PRE-MAIN-20261210, B04-AH-STARTUP-TIMER-GATES-20261210, B04-AH-STARTUP-NV-20261210, B04-AH-STARTUP-DIAG-20261210, B04-AH-STARTUP-O2-OBD-20261210, B04-AH-FINAL-COMPOSITION-20261210, B04-E2-CHAIN-AUDIT-20261213, B04-AH-STARTUP-NV-RUNNER-RECOVERY-20261215, B04-AH-PRE-MAIN-TIMER-GATES-RECOUNT-20261215. Exact-ID absence is not equivalent to no technical coverage; group 01 should deduplicate against existing equivalent records. This file is a candidate handoff, not a central registry write.

## Group 05 dependency

Located actual Bench branch ecu/05-cpu16-emulator, HEAD 82afb0c21c88f70adc930e1c5b4178d93f3bf9fc, 67 ahead / 1 behind Bench main. Compared with previous referenced group-05 revision 0cdc333e3a3e40b9129591d4e0a83bafdb286240 (109 ahead, 0 behind); inspected returned report filenames, and read latest MEMORY_RETIREMENT01 result blob 909a450e29011844d5acfb15254da572ea36a20a. It reports 4182 synthetic RAM schedules, 200736 assertions and no MMIO/peripheral synchronization or fault rollback qualification. It does not establish group-04 E2.4 acceptance. No applicable new E2.4 qualification identified in reviewed scope; no assertion of global absence.

Stock main a12746d82580438387eb2fbb419f24ff79db10bb and group-04 input retain all three exact historical model blobs: cpu16sim.py 6d3b53e241085d4f686af59a06cb5a3c05315d37, cpu16.py 9da4a5068bda97cd35f7b0f7556c166edeee2085, cpu16_isa.json 7cc7427ae08bd042e4ec007aab8f3458257d5742. No model change triggering regression. Prior E2.1–3 selected 16 trajectories remain PASS, E2.4 0/16 completed, E2.5–6 OPEN. Request group 05 documented applicable peripheral-model acceptance, not a modification in group 04.

B03 original inputs 05007038.bin and 05293148AA.bin remain missing from current mounted files; paired EEPROM not supplied. Original five B04 FLASH private archive remains local, publication OPEN. Full Reset-to-First-Main and lifecycle OPEN; physical DEFERRED. No firmware, core, CI, main, other group or central registry changes.
