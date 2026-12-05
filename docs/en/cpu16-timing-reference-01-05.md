# CPU16-TIMING-REFERENCE-01–05 — retrospective reconciliation

Date: 2026-12-05. Status: DOCUMENTARY / PARTIAL; not a new native run.

## Provenance and deduplication

Source: [Motorola CPU16RM](https://www.nxp.com/docs/en/reference-manual/CPU16RM.pdf), table 6-36 and section 8. Historical chat review used ISA blob `63f0b9ba88564ec65ea8768e58d8545180a14047` at [CLOSURE-06](https://github.com/DDex89/neon-sbec3-firmware/tree/0c64813cf9ad46e2a727165f70505770373a4e1c). This blob is still present in the candidate branch at reconciliation. The subsequent Work qualification matrix is the canonical per-opcode data source: [QUALIFICATION-01](https://github.com/DDex89/neon-sbec3-firmware/blob/aa1984f1721dd60c5e3ed302baf710b3c7124658/docs/en/cpu16-qualification-01-opcodes.csv), [latest verified bit-reconciled matrix](https://github.com/DDex89/neon-sbec3-firmware/blob/cb9e2a5181662bfc76e262c83209baf6a9800155/docs/en/cpu16-qualification-02-bit-reconciled-opcodes.csv). Do not replace it with the preliminary chat table or rerun checks solely because this retrospective record was missing.

| Historical pass | Recorded scope | Disposition |
|---|---|---|
| 01 | 842 forms / 261 mnemonics inventoried; preliminary timing classification | Inventory complete; values provisional, not independent per-form conformance |
| 02 | Documentary review of table 6-36; three STD corrections; LBRN initial proposed correction withdrawn | Historical corrections recorded; canonical matrix must remain authoritative |
| 03 | Review of CPU16RM section 8, internal/program/operand components and nominal bus assumptions | Documentary only |
| 04 | Arithmetic consistency review of ambiguous bit-branch reference values and parameterized families | 14 bit-branch forms remain unresolved; BGND lacks a scalar; RMAC policy remains open |
| 05 | Programmatic arithmetic screen of 637 ordinary forms using preliminary nominal timing and assumed access counts | Zero negative residuals observed; not independent validation of assumed counts or per-form reference values |

Pass 05 disjoint groups: ALU 360, load 71, store 63, read-modify-write 121, clear 11, test 11; total 637/842 (75.65%). The screen found zero negative residuals, **not** proof of correct timing. Remaining 205 forms have no recorded equivalent screen. No new emulator executions or firmware cases. The preliminary result is not a cycle model.

ISA inventory: 435 two-byte, 389 four-byte, 18 six-byte forms (842 total). Earlier report of 100% timing coverage means classification only, not verification. The first-pass timing histogram is superseded by later corrections and should not be used as a verified distribution.

## Current handoff

Reuse existing documentary evidence and the published Work matrix. Record separately: per-form manual reference verification, unresolved source conflicts, nominal model, hardware timing. Do not count historical documentary checks as native executions. Do not treat all 637 forms as independently validated. Continue only the outstanding evidence gaps after checking the latest Work manifest. No merge, core, ROM, calibration, Family G, CI or hardware changes in this retrospective synchronization.
