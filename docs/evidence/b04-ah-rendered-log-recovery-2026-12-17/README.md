# AH historical log accessibility — rendered-copy recovery

Evidence ID B04-AH-RENDERED-LOG-RECOVERY-20261217. Group 04. Input de912ea167012242c2dd4d36c953822596d02cab. Documentary archival only.

Retrieved complete owner Library rendered line ranges of three historical logs, reconstructed UTF-8 LF text with one terminal LF, and checked that the reconstructed byte sizes match the Library file metadata. Independently counted PASS lines and summed each step field. These are **rendered copies**, not independently authenticated original raw byte payloads; historical original log SHA-256 values have not been recovered. The following SHA-256 fingerprints describe the published reconstructed bytes, not an original-file authenticity claim.

| File | Bytes | Lines | PASS rows | Reported steps | SHA-256 of copy | Git blob |
|---|---:|---:|---:|---:|---|---|
| [B04_AH_STARTUP_PRE_MAIN_2026-12-10.log](B04_AH_STARTUP_PRE_MAIN_2026-12-10.log) | 72243 | 1054 | 1048 | 339520 | fc654ffc3cdc69407baf16f711763b29e61ac0286006fd278680ede60246d0c3 | 1146daffd12deff745d062d0aca1cf3d8a08ebcc |
| [B04_AH_STARTUP_TIMER_GATES_2026-12-10.log](B04_AH_STARTUP_TIMER_GATES_2026-12-10.log) | 59433 | 1141 | 1136 | 24084 | b3fe91d480588239d45120865b78cba309b614b5d28624e4054f09d1505291d5 | 710f7c7507506466ca87d29f94013716f3701eab |
| [B04_AH_FINAL_COMPOSITION_2026-12-10.log](B04_AH_FINAL_COMPOSITION_2026-12-10.log) | 4986 | 61 | 56 | 81856 | 872ab44444e4147abfe53e5e5c802e1117698023174a4edbdb6761376705ad19 | 7b8d724689d39bc6be957d27fed87cbae499f578 |

Totals: 136662 bytes, 2256 lines, 2240 distinct PASS lines within their respective logs, 445460 reported steps. All three row counts and step totals match earlier [Pre-Main/Timer recount](../b04-ah-pre-main-timer-gates-recount-2026-12-15.md) and [Final composition recount](../b04-ah-final-composition-recount-2026-12-14.md). No explicit process EXIT lines. Final composition has 48 MainLoop-entry observations and eight wait controls, not First Main execution. No new native coverage. Original report/runner and original raw log identity remain OPEN. Copies allow subsequent documentary inspection without asking the owner for the same Library files.

Group 05 dependency review: latest observed HEAD db6be2544a7d0a63694fd6b362b37d0477a6a7a0, COORDINATOR_AUDIT01 report blob 60945888facbe707afb60dbd55fb5d0e37482bec, 43 scoped fixtures and 548 assertions. Its stated diagnostic scope is not a full peripheral-data snapshot or state replay. No qualification of the specific ADC initial data availability or E2.4 applicable interface identified in this reviewed result. Warm ADC completion and E2.4–6 remain OPEN. No ROM, EEPROM, firmware, calibration, common model, CI, main, central registry or other group modifications.
