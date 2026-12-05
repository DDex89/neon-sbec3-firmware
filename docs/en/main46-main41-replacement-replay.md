# MAIN-46 — MAIN-41 nominal replacement replay

2026-12-05. Local Python replay in the existing MAIN-46 workspace, original 05032017AA image SHA-256 0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4. The baseline and division-reference candidate core blobs are 6d3b53e241085d4f686af59a06cb5a3c05315d37 and 4c23b87f4f9ed409f62b1309eb7bd9e23971dfb9; common decoder, frames and ISA IDs match previous MAIN-46 logs. The later ISA-closure candidate is separate, not tested in this pass.

Reconstructed nominal runner from MAIN-42; published at 68620663df46af37042ba9841fbd20879bb2b7b3, exact executed Git blob 1cc0f17212df71a1372c656ae2991f595cbddc7d, SHA-256 572430ec6a06a4b15e594295dd2318fd9f60c2fb329c958123b15ce0bcaef0c0. Initial exploratory assertion failed because the MAIN-42 fixed scaling oracle did not describe the G variant; corrected the reference to use original G scaling data, not modified calibration. The exploratory failure is not counted as a passing execution, nor established as a firmware defect.

| Core | Pairs | Routine calls | Discrepancies |
|---|---:|---:|---:|
| Baseline | 2592 | 5184 | 0 |
| Division candidate | 2592 | 5184 | 0 |
| Total | 5184 | 10368 | 0 |

The replacement contains 108 nominal histories per frame mode and twelve paired observations per history. Both logs agree on selected output trace prefix 572b55317e0ba983 and maximum instruction counts 38/28. Baseline stdout SHA-256 d7b23139837df6305ebc2d7dee939c67adbc97a9486532d6ff21562c4acc4aac; candidate stdout SHA-256 c9fabddf9e1395195d9ef14cbb298ed0c54f26b900d882b2f7e215f60e84dc84. No claim of identity with the unavailable original MAIN-41 matrix or its historical trace. Selected nominal measurements only; no actual scheduler, hardware timing, peripheral lifecycle, or physical qualification.

MAIN-46 actual documented replay/replacement executions total 314752 across the two cores. Historical exact-or-reconstructed-equivalent replay remains 152192/200576; the separate G replacement covers 5184 nominal calls per core, not a literal replay of historical scenarios. Equivalent scope accounting including the replacement is 157376/200576 (78.46%), not a count of identical cases. MAIN-43 remains open. No new unique historical coverage count. No ASM, FLASH, calibration, XDF, emulator merge, CI configuration or hardware changes. MAIN-45/46/B03/B04/S01 OPEN.
