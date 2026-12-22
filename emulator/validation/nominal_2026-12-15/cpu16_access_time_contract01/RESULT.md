# ACCESS_TIME_CONTRACT01 — standalone native PASS / source and primary logs published

Group 05. Selected gap after MEMORY_RETIREMENT01: separate ordinal access records from nominal retirement and unknown absolute time. Reviewed the prior RAM retirement result, generic duration projection and MMIO requalification report. In particular the latter retains partial state effects and reports some callback mutations without a successful-transfer trace. This new ledger therefore preserves only supplied access labels; it does not infer missing device effects or imply rollback.

Exact runner verify_access_time.mjs (Git blob eb7ff75f2a1021b0e4b8ae894b6893bc0b7c25a3, SHA-256 168bf1e1061fd1db6085a484c77f0fa1bd70feccec60cd45a6824f19961b8155) executed in connector JavaScript, then independently reconstructed and Git-pinned in isolated Linux Node v22.16.0. Native exit 0, empty stderr, identical stdout. Count the tests once. Five abstract record types (known-duration read/write completions, unknown-duration completion, incomplete record with supplied accesses, denied record), all sequences of length 0–5 at three origins including safe-integer boundary. Independent BigInt prefix and flattened event-order oracle.

| Metric | Result |
|---|---:|
| Histories | 11718 |
| Prefixes | 55665 |
| Supplied access labels | 66798 |
| Unknown-coordinate prefixes | 39726 |
| Incomplete-record prefixes | 11133 |
| Denied-record prefixes | 11133 |
| Assertions | 721904 |
| Invalid-input rejection controls | 13 |
| Actual CPU executions | 0 |

Completion is counted only for completed records; incomplete durations are unknown, not zero; denied records have no accesses and add no elapsed duration in this isolated contract. Absolute nominal coordinates remain null after an unknown-duration record; known subtotals remain separately available. Access ordinals preserve order but both nominal and observed per-access timestamps remain null. A completed instruction boundary is not a bus-access phase. No device callback, actual MMIO, fault handling, production scheduling, rollback or measured time was tested. No new ISA or fixed-form credit.

Runner commit 98bc839b1d3cdcfddb857296f07351e38b5cc1d5; primary publication bc35250f182f9d624ca9af9b2a3aa55adc74d3f1. Five new primary paths checked by Git blob readback, plus earlier exact runner readback. Native stdout blob 4242862f02960f6050c3df23aba132ff33e82db5 SHA-256 3b6d08fd31e20e6ae531ffe34248af0e21ca89c14cd4b5024941b6712f461712. Source, full stdout, empty stderr, exit code, manifest and machine-readable report are in Git; no standalone ZIP created for this pure contract.

Publication reconciliation: prior MMIO requalification original archive is present on group branch (Git blob ef97bd7f131764fa3e29f1ee3bcb2ab44b3e92cd); older RESULT.md's publication-pending statement does not reflect that ZIP's current presence. Separate native.json extraction and independent verification remain open; no archive decompression claimed this cycle.

Next: reconcile exact MMIO primary evidence and evaluate a bounded trace-to-ledger adapter using existing synthetic evidence, without treating absent trace events as evidence of absent effects. Independent device clock integration, actual bus timestamps, epoch anchoring and physical qualification remain open. Fixed 793/793 and 842/842 dispositions unchanged, central admission separate. No main, firmware, production core, central register or other-group edits.
