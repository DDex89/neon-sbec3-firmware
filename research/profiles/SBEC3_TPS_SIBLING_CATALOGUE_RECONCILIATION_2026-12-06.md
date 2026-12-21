# SBEC3 — TPS sibling catalogue reconciliation
2026-12-06. Read-only catalogue and published difference-report scope. Shared register preflight 391 entries, blob bfdc5fdbee85f33a75f54de125cdaf963dd24df4. Reuse the seven-family TPS catalogue comparison and TCC-15/18/19; no repeat of their coverage.

## Alternative documentary sources
Stock docs/en/porting.md blob f7e2552bbf88efbf0032b475d8923bfd36f9cb97 and docs/en/sbec3-bench-validation.md blob a2dd313e94cefc53e7d2f3f5488d09deb792785f identify the sibling comparison workflow. Four expected standalone catalogue paths returned 404 in both Stock and ReCore; five ReCore paths including 05269854 returned 404. Stock publishes the following four difference reports.

| Sibling | Representative | Difference report (docs/diffs/) | Blob | Reported changed code bytes | Other/unclassified differing bytes |
|---|---|---|---|---:|---:|
| 04887051 | 04887050 | 04887050_04887051.md | ca1dbcfc1612f6846bd102d446833470460b9a73 | 0 | 201 |
| 05293014AC | 05293013AC | 05293013AC_05293014AC.md | 83d7631c6f3008d1865bceacb98b7e447a6340f9 | 0 | 201 |
| 05293148AA | 05007038 | 05293148AA_05007038.md | 8b72765f5785b6b51230774c652b0ba0976da2a2 | 0 | 366 |
| 05269834AJ | 05269833AI | 05269833AI_05269834AJ.md | 6b0695444425b28182956d9c518500a4275b887f | 0 | 212 |

All four reports omit the selected named TPS diagnostic availability field. The reports include other differing bytes outside the listed tables, constants and code. Absence of a named field is insufficient to establish unchanged calibration or the live diagnostic value. The reported code identity is historical documentary evidence, not independently reverified here; use it only within its source scope. Stock 05269854 catalogue blob 0f42e07a91d4a9464de3ac3fde53e40c4f14f615 and CAL-UNITS-15 blob 856afeeef9680563e2d197b2449b15347fcc007e do not contain an explicit TPS PID description in the targeted search. No inference from other diagnostic parameters.

## Disposition
Four alternative comparison documents identified, four sibling-specific catalogue paths reconciled; exact TPS availability remains unresolved for all five variants. Seven representative family observations from the earlier report retained once. No new runtime/model cases or ROM reconstruction. Actual data provenance and physical characteristics open. F02/S01 OPEN. No firmware, calibration, CI, XDF, model or hardware changes.
