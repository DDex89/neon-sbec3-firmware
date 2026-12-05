# MAIN-46 — MAIN-43 replacement nominal filter regression

2026-12-05. Executed offline Python in recovered MAIN-46 workspace with 12 existing canonical ROM copies. No fresh ROM hash in this pass. Baseline interpreter Git blob 6d3b53e241085d4f686af59a06cb5a3c05315d37, division candidate 4c23b87f4f9ed409f62b1309eb7bd9e23971dfb9; shared decoder, frames, ISA blobs respectively 9da4a5068bda97cd35f7b0f7556c166edeee2085, 2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7, 7cc7427ae08bd042e4ec007aab8f3458257d5742. Later ISA-closure candidate not tested here.

Published executed [replacement runner](https://github.com/DDex89/neon-sbec3-firmware/blob/d0ff007d46fa738f133bea450f3e0b00d9baa15b/tools/stock_main46_filter_nominal_audit.py), Git blob 52d2e01c0c6f36a531dba071c380e9a49a5d7f5d verified after publication; local SHA-256 d30724930c31fba04688879ecf929b86dae5a58afab758dede3cf1d7f5e3088c. This new matrix is not an identity reproduction of the unavailable exploratory MAIN-43 scripts. Original ROM table pairs supply independent integer interpolation and filter arithmetic; nominal supplied measurements, selected coefficients, foreground and event call modes, and periodic coolant-history updates. Related source variants are checked for routine-body identity before using shared labels.

| Matrix | Baseline calls | Candidate calls | Discrepancies |
|---|---:|---:|---:|
| Isolated | 5760 | 5760 | 0 |
| Sequential | 37440 | 37440 | 0 |
| Total | 43200 | 43200 | 0 |

All 12 ROMs pass in both shared-interpreter frame modes and both cores. Per-ROM ordered state trace hashes and maximum instruction counts (224–235) agree across cores. Baseline stdout SHA-256 18caea4b096ee4db711fb57a1109ba8c3092d801d04aae6c03a8c423768c5b25; candidate stdout SHA-256 5fd5d63ae2cc35d3b176ee9707c9943750c0c68595d2e6a99716af8dc5ad96f2. Diff after four interpreter-identity headers empty. Supplied measurements, restored SP and unchanged FLASH checked. The runner checks selected routine state, not complete intermediate CCR or instruction traces, natural scheduler admission, hardware timing, physical sensor conversion or EEPROM retention.

MAIN-46 accounting: 152192 historical corresponding replay calls per core plus 5184 MAIN-41 and 43200 MAIN-43 replacement calls per core, total 200576 per core / 401152 both cores. Numerical replacement scope equals the historical 200576 count; not proof that every original case was reproduced. Historical original matrix replay remains 75.88%, remainder replaced. No additive unique-case claim. Nominal replay/replacement milestone complete for division candidate; full MAIN-45/46 lifecycle, B03/B04/S01 remain OPEN. No stock ASM, FLASH, calibration, XDF, main emulator, CI configuration or hardware changes.
