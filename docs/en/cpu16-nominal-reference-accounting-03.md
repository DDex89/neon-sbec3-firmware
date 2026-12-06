# CPU16-NOMINAL-REFERENCE-ACCOUNTING-03 — reference-data format comparison

2026-12-06. Standalone documentary JSON accounting only; no CPU execution or timing integration.

Pinned catalogue Git blob: 5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14. Connector read verified 842 form objects, six fields per observed schema (mnemonic, mode, bytes, kind, fixed_clt, reference), and agreement between declared and independently counted categories. All fixed values were positive even safe integers; all nonfixed scalars were explicitly null. Histogram independently obtained from the exact catalogue: fixed values 2:124, 4:71, 6:444, 8:126, 10:15, 12:6, 14:1, 16:2, 22:2, 24:1, 38:1; remaining categories conditional 30, parameterized 2, entry-only 1, restricted-source-order 14, restricted-iteration 1, not-applicable 1.

Python 3.13.5 independent calculation on histogram projection: 842 rows, 793 fixed, 49 nonfixed, fixed subtotal 4578, total None (JSON null). 17/17 checks passed: full aggregate, reverse order, JSON roundtrip, empty aggregate, fixed-only aggregate, and 12 malformed-input rejection cases. Projection is not exact original JSON execution; an initial manual ordered-projection transcription was incomplete and discarded before the histogram replay.

Cross-language format decisions: preserve explicit null rather than a missing field; exclude Python bool from scalar integers; maintain the JS safe-integer ceiling 9007199254740991 for individual values and totals. Python prototype deliberately accepts integer-typed JSON scalars only; JS also accepts integer-valued floating-point representations. General numeric representation equivalence is therefore not established. Exact-catalogue Python replay pending. No new unique CPU coverage, core, firmware, calibration, CI or hardware changes. S01/B03/B04 OPEN.

## Owner exact-catalogue Python replay (2026-12-06)

Owner supplied Python 3.14.3 output, exit code 0, from a read-only calculation on original Git blob 5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14. Reported JSON: `{"status":"PASS","python":"3.14.3","referenceBlob":"5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14","rows":842,"fixedCount":793,"nonfixedCount":49,"fixedSubtotalClt":4578,"totalClt":null}`. Aggregate agrees with the full exact-catalogue Node v24.22.1 replay. Exact-catalogue aggregate parity CLOSED; arbitrary input numeric representation equivalence, emulator integration and physical qualification are not established. Owner-host evidence, not agent-executed. No new unique CPU coverage or firmware changes.
