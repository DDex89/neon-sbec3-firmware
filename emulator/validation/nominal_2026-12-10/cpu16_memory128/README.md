# CPU16 nominal load/store qualification — 128 forms

Research ID CPU16-NOMINAL-MEMORY-128-NATIVE-20261210. Owner group 05.

Pinned firmware candidate aa1984f1721dd60c5e3ed302baf710b3c7124658. Historical memory fixture blob dcb7be8b64589e401dcf19a9725eb3d89d525b84 and Q01 manifest blob 2c4fd09038e22f70fd58418e37c90f563c1611a7. Reference blob 5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14. Prior group evidence [ALU-324](https://github.com/DDex89/ECU-Test-Bench/commit/2211a236f96a8679a8b2843bfc223c2a7fe225fb).

## Native result

- CPython 3.13.5 on Windows. Exact historical fixture retained, selected ISA entries restricted to ordinary 128 load/store forms. Four pre-covered immediate identities (3735, 37B5, 75, F5) excluded before execution.
- 53,488 completed synthetic instructions across 128 forms, 16 mnemonics, in both frame modes. Exit 0, stderr empty. Complete architectural checks from the historical fixture passed, including result, CCR, PC, preserved stack bank and ordinary model data access sets.
- All 128 per-form completion counts agree with the pinned Q01 manifest. Membership and nominal values checked against the pinned reference and the remaining-evidence plan blob 7055d137b50dbdea9d1aa18796d2de09ba20a9bf. No overlap with the 454-form reconciled baseline.
- Reference-derived total 301,624 CLT. 97 selected forms have 6 CLT and 31 have 4 CLT. Observed CLT and physical CLT remain null. No new unique semantic coverage or ECU ROM execution.

| Metric | This batch | Prospective cumulative |
|---|---:|---:|
| Unique fixed forms | 128 | 582/793 |
| Completed instructions | 53,488 | 482,428 |
| Nominal CLT | 301,624 | 3,339,616 |

The companion [memory.json](memory.json) preserves exact inputs, hashes, runner identity and per-form rows. [manifest.json](manifest.json) records the independent reconciliation, exit code and log hashes. [Native stdout](native.stdout.log) is the original process output.

## Reproduction

Run the [adapter](cpu16_nominal_memory128.py) with the exact candidate tools directory and these pinned inputs. The [selection](memory128-selection.json) was derived from the existing remaining-evidence plan and previous ALU evidence.

```text
python cpu16_nominal_memory128.py --source <candidate-tools> --reference <reference-v1.json> --history <Q01-manifest.json> --selection memory128-selection.json --report <new-report-dir>
```

## Registration for group 01

Accept the 128 disjoint identities after reconciling against the latest shared aggregate. The 454-form baseline here comprises the historical 130 forms plus the published ALU-324 batch. The group branch carries the evidence. Shared coordination records are left to group 01. The residual in this snapshot is 211 fixed forms, including the next 121-form ordinary RMW group.

No core, firmware, calibration, CI or hardware changes.
