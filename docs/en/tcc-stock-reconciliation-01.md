# TCC-01 — stock 31TH documentation and source reconciliation (2026-12-05)

Status: scoped static source comparison complete; full functional qualification OPEN. No new CPU execution, hardware observations or calibration changes.

## FCC source equivalence

Pinned FCC revision [df00d359](https://github.com/DDex89/neon-fcc-firmware/tree/df00d3591c12704d6bc3779eacc268f9ab744c80). Read the complete 25_torque_converter.asm module for each stock code base; removed comments and empty lines, normalized whitespace, compared statements in sequence. Each module contains 114 nonempty statements, including 95 instructions. Only the ORG directive differs between the four normalized modules; every instruction including symbolic operands and all label definitions match.

| Code base | Source path | Git blob SHA |
|---|---|---|
| B4CC | src/code/25_torque_converter.asm | f5ba3c287c858123fe431ea5858efba54590c3e7 |
| B559 | src_b559/code/25_torque_converter.asm | c46238742d57ab8805c9a8a5f4c0db8b3fb1fe9d |
| B4F3 | src_b4f3/code/25_torque_converter.asm | 9291b331ff0694ad77dc06da7c600eb20b21f8e4 |
| B4C2 | src_b4c2/code/25_torque_converter.asm | 44f361ab09a29185aaf2c862a4c2504ad56d8e2a |

This permits reuse of a common structural description; it does not establish identical linked binaries, calibration data, scheduler conditions, hardware or vehicle behavior. Existing FCC routine annotation describes PTU only at name level; source comparison provides stronger structural evidence.

## SBEC3 stock source inventory

Pinned [bf99a7d5](https://github.com/DDex89/neon-sbec3-firmware/tree/bf99a7d59eed86b9a377d3c978234457a6d1174d). Compared the labeled TccLockupControl-to-TccMonitor span of bank1.asm; counted nonempty statements after stripping comments, instruction lines excluding labels, and JSR/BSR targets whose names begin with Lookup.

| ROM | Family | Statements | Instructions | Lookup call sites | Git blob SHA |
|---|---|---:|---:|---:|---|
| 04887050 | A | 105 | 86 | 2 | acb4b0098910df5926d04e63c2bb121c0c3bfc66 |
| 05269854 | A | 105 | 86 | 2 | d52ae25c07425b84b3b70d4dba4e6aa60cfc4d26 |
| 05007038 | C | 108 | 91 | 4 | 0f1598661145e1fe54101e79036f4786defbb21b |

The two A spans have identical ordered mnemonic and label-definition patterns, with 30 textual operand differences (unchanged count after ordinal local-label normalization). Do not infer equal operand semantics or identical calibrations from this metric. Family C has a distinct source structure. The named entry was not located by the same search in B's bank1, and 05293148AA was not present at the selected historic pin; neither observation establishes absence of a function. D/E/F/G source comparisons not performed in this pass.

## Existing evidence reused, not counted as new tests

- [SBEC3 open questions](open-questions.md), [family C notes](../../annotations/hand/05007038/routines.md), and [ROM identification](images.md): TCC is a transmission function, distinct from air conditioning; 05269854 is owner-identified 1996 Neon SOHC 3-speed ATX. The reference family C 05293148AA is catalogued as manual; calibration table similarity is not a stock automatic operating demonstration.
- [Existing 256 KiB monitor qualification](fault-obd-qualification.md#torque-converter-clutch) reports 1,040 TCC caller cases and five enable controls as part of 8,926 aggregate monitor cases. Preserve that limited monitor evidence; it is not a normal full lockup trajectory.
- [Existing 854 option cross-references](05269854-option-xrefs.md) identify both TCC control and monitor; they are static references rather than dynamic acceptance.
- [R&D ATX review](../../edited/mix-sohc-mp-egr/atx_review.md) contains prior simulation and calibration comparisons for an edited configuration. Do not attribute that evidence to stock 05269854.

## Disposition

FCC structural equivalence: PASS within the normalized source scope. A sibling structure: PASS for mnemonic sequence/count only. C: distinct structure recorded. Exact stock operating behavior, calibration equivalence, broader family applicability, physical measurements and monitor behavior outside existing evidence remain OPEN. No new CPU executions, no CI, no change to stock firmware, calibration, hardware or active Stock-first order.
