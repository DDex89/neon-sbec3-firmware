# MAIN-50 — nominal arithmetic and reproducibility review

2026-12-05. Read-only GitHub connector review pinned to 5ff23ead6fe324aab564a732afdd6285c32d04bc. Independent numerical JavaScript checks were executed in the tool environment; no stock ROM or CPU16 execution, no local Git/DNS probe.

## Nominal digital arithmetic

Enumerated all 65,536 unsigned byte pairs for the generic clamped difference max(0, reference-measurement). Compared with conditional subtraction, checked integer byte bounds, and checked adjacent input values for monotonicity and a change of at most one count per unit step. Zero results 32,896; positive results 32,640. Range and expression comparisons: zero discrepancies. Adjacent comparisons: 130,560, zero discrepancies. This is an exhaustive numerical-domain check only, not an independent instruction-level oracle, physical calibration or actual observation timing.

## Published regression identity

The pinned recursive tree was not truncated. Fetched four published regression files and compared returned blob identities. For MAIN-41/42/43 additionally fetched the original publication commit and checked identical blob identity.

| Matrix | Published file | Git blob | Historical calls per core |
|---|---|---|---:|
| MAIN-39 | tools/stock_main39_pressure_audit.py | 87a79e7493ff52d5bd92050acac6bc163054be9a | 84800 |
| MAIN-40 | Separate derived runner not located in reviewed tree | Historical SHA-256 only | 54720 |
| MAIN-41 replacement | tools/stock_main46_g_nominal_map_audit.py | 1cc0f17212df71a1372c656ae2991f595cbddc7d | 5184 |
| MAIN-42 | tools/stock_main42_nominal_map_audit.py | 68636e5d6fd6c343027411e8d4ba10f1216e7a51 | 12672 |
| MAIN-43 replacement | tools/stock_main46_filter_nominal_audit.py | 52d2e01c0c6f36a531dba071c380e9a49a5d7f5d | 43200 |

Four separately published runner files account for 145856 of 200576 reported nominal calls per core (72.72%). This is artifact availability, not new execution coverage. MAIN-39 is confirmed at the reviewed tree, not independently matched to the historical SHA-256 here. MAIN-40 report identifies derived runner SHA-256 f019b0339f497cebd87d76e77c53f44711d946c04610181aa60a8de41a5c3008; exact executed runner should be retained separately. Absence of a separately named runner in this tree does not prove absence from other archives or branches. Historical stdout logs and private ROM inputs were not freshly fetched or independently verified here.

## Candidate and parallel work

At candidate revision d1cfc81fa772ac7c6248b5e203149f6039c14617, fetched and verified all four reported blob identities: simulator 977d31657202d6f74bb3558934840b47d6336d89, decoder 9da4a5068bda97cd35f7b0f7556c166edeee2085, frame model 2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7, ISA 7cc7427ae08bd042e4ec007aab8f3458257d5742. CLOSURE-05 report 5ff23ead6fe324aab564a732afdd6285c32d04bc records 838/842 handler paths, not complete semantic coverage. MAIN regression on this revision remains pending. CAL59 report 81101730a969dbf8ed963c6a752cfe706c3561cf reports unresolved signed interpolation hypothesis; the unsigned nominal evidence is not superseded. The CAL59 DNS result concerns that other local environment only.

No new CPU16 execution count. Historical reported MAIN-46/47/49 replay/replacement total 802304 remains unchanged and is not independently replayed in this review. No firmware, ASM, FLASH, calibration, XDF, emulator, CI or hardware changes. MAIN-50/B03/B04/S01 OPEN. Actual measurement cadence, independent physical observation and retention remain unqualified.
