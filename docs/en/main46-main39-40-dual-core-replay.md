# MAIN-46 — MAIN-39/40 dual-core nominal arithmetic replay

2026-12-05. Actual local Python runs using the existing MAIN-46 workspace, 12 canonical ROM copies previously verified in the MAIN-42 replay, and the owner's recovered stock_main39_pressure_audit.py (SHA-256 ba2a339332e5d517cd902b9b2e718ee41a8be651deea6d4336760bf495fae3a1). Rechecked all four normalized Git blobs per core: baseline 6d3b53e241085d4f686af59a06cb5a3c05315d37, candidate 4c23b87f4f9ed409f62b1309eb7bd9e23971dfb9, common decoder 9da4a5068bda97cd35f7b0f7556c166edeee2085, frames 2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7, ISA 7cc7427ae08bd042e4ec007aab8f3458257d5742. No new ROM digest in this pass; same local workspace.

The seven-ROM MAIN-39 runner was executed unchanged on each core. For MAIN-40, derived a filter-only runner from the recovered MAIN-39 script by selecting the five additional images, locating the unique byte-identical 38-byte FilterWord body in each and removing the unrelated Family C helper matrix. Derived runner SHA-256 f019b0339f497cebd87d76e77c53f44711d946c04610181aa60a8de41a5c3008; not claimed identical to original historical MAIN-40 runner.

| Matrix | Baseline calls | Candidate calls | Mismatches |
|---|---:|---:|---:|
| MAIN-39 isolated FilterWord | 64064 | 64064 | 0 |
| MAIN-39 retained histories | 12544 | 12544 | 0 |
| MAIN-39 Family C correction helpers | 8192 | 8192 | 0 |
| MAIN-40 isolated FilterWord | 45760 | 45760 | 0 |
| MAIN-40 retained histories | 8960 | 8960 | 0 |
| Total | 139520 | 139520 | 0 |

Both MAIN-39 logs byte-identical SHA-256 1336337919dea67bc4e82510ece89c9f33696230061de3121c00b1348df066ee. Both MAIN-40 logs byte-identical SHA-256 dece230e89bc5569726e4a8f912cbdb8785200501139169b51dd1581d3b337c7, matching the historical MAIN-40 stdout. All 12 FilterWord traces match historical prefix 33e39616ec13da03; Family C helper prefixes match 69f32d78ebe3d7d1 and 3b18a2339080f230. Separate controls: 96 incorrect-oracle rejections and 48 host step-limit stops per core, not included in routine call counts. The existing fixtures pass their isolated state preservation assertions. No instruction-level division trace or additional autonomous scheduling qualification.

Combined with the already documented MAIN-42 replay (25344 calls), MAIN-46 now records 304384 replay calls across both cores; 152192 of the historical 200576 calls have corresponding candidate replay (75.8775%). Remaining historical matrices MAIN-41 (5184) and MAIN-43 (43200). No new independent historical coverage claimed. Original MAIN-43 runners not sought; a future replacement is separately identified. Main emulator remains unmerged. MAIN-45/46/B03/B04/S01 OPEN. No ASM, FLASH, calibration, XDF, CI or hardware changes, no private binaries published.
