# CPU16 nominal ALU qualification — 324 forms

Research ID: CPU16-NOMINAL-ALU-324-NATIVE-20261209. Owner: group 05.

Pinned CPU16 candidate: aa1984f1721dd60c5e3ed302baf710b3c7124658. Pinned Bench runner: [73ceb8d](https://github.com/DDex89/ECU-Test-Bench/tree/73ceb8dcf7cb665ca81eff690f4b8927159b0109), blob 13e3396178edd506a6c01fb247164724009311b6. Bench base: 246a0a8aa927f2cdce9d70451a3419b50165c09f. The four candidate source files, the published reference, collector, and both normalized baselines matched their pinned Git blobs. The [manifest](manifest.json) gives input and output SHA-256 values.

## Native result

CPython 3.13.5 on Windows. Command: `python cpu16_nominal_alu_regression.py <numeric-cache-parent> <new-report-directory>`. The exact published runner executed against the reconstructed byte-verified cache. Exit 0, empty stderr, [stdout](native.stdout.log) and [per-form output](alu.json).

Independent reconciliation against the pinned remaining-evidence plan matched all 324 per-form rows with zero overlap against the 130 admitted forms. Every row completed 648 instruction steps. Four forms used a nominal CLT of 4 and 320 used 6.

| Metric | Native batch | Candidate cumulative after admission |
|---|---:|---:|
| Unique fixed forms | 324 | 454 of 793 |
| Completed instruction steps | 209,952 | 428,940 |
| Reference-derived nominal CLT | 1,254,528 | 3,037,992 |

The run reuses existing synthetic ALU semantics, CCR and ordinary-model access assertions. New unique semantic coverage is zero. Observed CLT and physical CLT are null. No firmware image was required. No core, calibration, CI or hardware changes.

## Registration for group 01

Admit the 324 disjoint fixed forms from `alu.json` against aggregate blob `c76bef9451c173f0a8c8cb91d18f6ae664bba1b8` and plan blob `7055d137b50dbdea9d1aa18796d2de09ba20a9bf`. This supersedes PREPARED for the ALU-324 batch. Reconcile with the current shared aggregate before recording the cumulative totals. The group branch carries evidence. Shared coordination records are owned by group 01.

339 fixed forms remain in the reconciled snapshot. The next ordinary batch in the plan is the 128-form load/store regression.
