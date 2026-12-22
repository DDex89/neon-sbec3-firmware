# CPU16-NOMINAL-REFERENCE-ACCOUNTING-02 — cross-project reuse and standalone Node replay

2026-12-06. Reference-data tooling only. No CPU16 execution or cycle-model integration.

## Cross-repository preflight

Enumerated all 17 accessible DDex89 repositories and reviewed their latest two commit summaries (34 summaries), then selected relevant README/evidence files for closer review. This is not an exhaustive audit of all branches. Central registry had 334 researchDeltas at inspection. Four new records since ACCOUNTING-01 include the owner NOP PASS and FCC mathematical replay; neither is new timing evidence.

| Source | Transferable evidence or method | Limitation |
|---|---|---|
| [FCC ADC reference suite](https://github.com/DDex89/ECU-Test-Bench/blob/a0102e674fdf681b0662fbc7aec584b0ba02263e/validation/nominal_2026-12-06/fcc_adc_reference_suite/README.md) (private bench repository) | Dependency-free Node runner, pinned input identities, JSON results, explicit replay counting. 69,307,478 core mathematical assertions reported; separate historical pass. | Different architecture/data; not CPU16 coverage. |
| [HC11-124](https://github.com/DDex89/ECU-Test-Bench/blob/7cf4fe8da4b44bba9b24b492164da7fce30bf83a/profiles/HC11_REMAINING_PERIPHERAL_INVENTORY_124.md) (private bench repository) | Separate logical event counts from samples/slots and physical validation; missing-only routing. | HC11 timing values not transferable. |
| [Owner NOP evidence](https://github.com/DDex89/ECU-Test-Bench/blob/3ee381f7536520c3767bd4ae5fb043a1449f3952/profiles/CPU16_NOP_CCR_REGRESSION_2026-12-06.md) (private bench repository) | 8192 reported PASS steps, four candidate pins match, runner LF/CRLF identities reconciled. One additional selected full modeled CCR form: 806/842 including owner evidence, published Q03 matrix still 805/842. | Do not rerun or alter parallel authoritative matrix solely to count this. |
| [OpenPNIO](https://github.com/DDex89/OpenPNIO/blob/f4558fd2cc649394eb49cefbe642926c15b5f819/README.md) | Distinguish offline codec/configuration PASS, hardware tests and real-time interoperability. Reciprocal reuse: pinned reference data and explicit unsupported cases. | No CPU16 timing or protocol implementation transferred. |
| [visual-tracking-module](https://github.com/DDex89/visual-tracking-module/blob/f36280fbe05726d8b5781524a62636b966cc4455/README.md) | Separate unit tests from performance benchmarks. Reciprocal reuse: input identity and result provenance. | No numerical or timing coverage transferred. |
| [GS500-EFI](https://github.com/DDex89/GS500-EFI/blob/ba877aa6a544c8729e520b203baa62b89bbe81b6/README.md), [diagnostic logger](https://github.com/DDex89/arduino-automotive-diagnostic-logger/blob/013ac4dd6e96c9658a6205513483ef0ae299f599/README.md) | Preserve distinction between passive observation, reference calculations and hardware qualification. | No evidence of CPU16 bus timing; no changes to vehicle control or logger code. |
| [DinoFuel](https://github.com/DDex89/dinofuel/blob/ce54f4806472c6677e3f2e8a4868436e4fbe3031/README.md) (private DinoFuel repository), [ReCore](https://github.com/DDex89/recore-sbec3/blob/1975dd0ef88b43f1c7d457f83590c8f5127e2a5c/README.md) (private ReCore repository) | Reuse scoped simulation and byte-identity evidence, separately from physical tests. Independent timing catalogue available to later compatible CPU16 qualification. | No new stock or enhanced firmware qualification. |

Other recent commit summaries did not identify directly reusable CPU16 timing evidence. Wiki root RESEARCH_REGISTER.md could not be fetched (404); recent wiki commit summaries were reviewed. Shared register links this report for bidirectional methodological reuse; no unrelated repositories modified.

## Standalone Node regression

[Runner](https://github.com/DDex89/neon-sbec3-firmware/blob/91c7815b446aeaa9da4085c345996f3f51ad43e6/tools/cpu16_nominal_reference_accounting_test.mjs), Git blob a76163040fb5ae1dacaf91cc099612c2f557dfe1. Local Node v22.16.0 executed exact matching runner and helper blob e1141e9f83339dac424dedb2f4255760d0f088e2 with --projection. 856 assertions PASS; 842 projected rows, 793 fixed, 49 nonfixed, catalogue subtotal 4578, incomplete total null. Histogram obtained from the pinned reference through GitHub connector; projected rows contain only kind and fixed_clt. The runner verifies the helper blob and compares the histogram. Exact source readback matches the locally executed runner blob.

Direct raw.githubusercontent.com lookup failed with curl (6) Could not resolve host, so exact original JSON could not be retrieved into the local Node environment. Full exact-catalogue mode remains pending owner execution. Connector environment already ran 856 checks on actual reference rows in ACCOUNTING-01. Projection replay is not new unique coverage. Default runner reads and verifies exact reference blob 5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14 and three STD corrections before replaying 856 assertions. Run from an archive of commit 91c7815b446aeaa9da4085c345996f3f51ad43e6 to avoid Windows checkout newline conversion.

No CPU execution, integration, firmware cases, core, calibration, CI, hardware or Family G changes. S01/B03/B04 OPEN.

## Owner exact-catalogue aggregate replay (2026-12-06)

Owner supplied Windows PowerShell output from Node v24.22.1, exit code 0. Git clone succeeded; both pinned blobs were available. The command read the original reference and helper through `git cat-file blob`, imported the helper, and passed `Object.values(forms)` from the exact catalogue. Reported result: `{"node":"v24.22.1","rows":842,"fixedCount":793,"nonfixedCount":49,"fixedSubtotalClt":4578,"totalClt":null,"assertions":5,"status":"PASS"}`. Five aggregate invariants passed. This closes the exact-input aggregate replay gap only; the full standalone 856-assertion exact-catalogue runner remains unconfirmed. Owner-reported evidence, not agent-executed. No new unique coverage, CPU execution or timing integration.

## Owner full exact-catalogue replay — CLOSED (2026-12-06)

Owner supplied PowerShell transcript of Node v24.22.1 execution. Exact three Git blobs were extracted byte-for-byte using `git cat-file blob`: helper e1141e9f83339dac424dedb2f4255760d0f088e2, runner a76163040fb5ae1dacaf91cc099612c2f557dfe1, reference 5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14. Reported output: `{"status":"PASS","node":"v24.22.1","mode":"exact catalogue","helperBlob":"e1141e9f83339dac424dedb2f4255760d0f088e2","referenceBlob":"5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14","checks":856,"rows":842,"fixedRows":793,"nonfixedRows":49,"catalogueSubtotalClt":4578,"totalClt":null,"newUniqueCoverage":0}`; exit code 0. Owner-host replay, not agent-executed. Full standalone exact-catalogue reference-accounting reproducibility gap CLOSED. Prior aggregate and projection replays are not additional unique coverage. No CPU execution, timing integration, firmware or physical qualification claimed. S01/B03/B04 OPEN.
