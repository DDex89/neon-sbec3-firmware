# TCC-39 / MAIN-74 — TPS baseline admission and observability (2026-12-13)

**STATIC PASS for selected ordinary update paths; documentary trace cross-check PASS; active learning and retention remain OPEN.** Group 07 only. Inspection HEAD 03e2fe948d511e696b8d12aeac7c64563c31bacc. Target 05269854; bank0 blob a29905d26d99f79d36cf41ae991b0f764dea5b11; bank1 d52ae25c07425b84b3b70d4dba4e6aa60cfc4d26; equates e510d3e87bda0bd149d810dd883fd147888086f1. Reuse the TCC-38 owner ROM SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38 and fixture c1c27611af370f5a1e6a0342215c2caac6e066d6. No new raw ROM read or CPU execution.

## Selected source paths

Re-read the ordinary ThrottleInputs routine and startup windows, not an exhaustive census of overlapping RAM writes. Separate three ordinary runtime baseline update sites from initial assignment and a fault-associated fallback. The first ordinary site is a conditional downward step with closed-state, lower working value and further eligibility/countdown checks. A separate upward step is associated with the closed-to-open transition and its own latch; a third bounded increment has separate latch, switch-state, RPM and MAP comparisons. The third is not established by throttle opening alone. The relative publication follows the selected update sites and implements max(0, working TPS minus baseline). The zero-baseline handling in the downward path is distinct from plain saturating subtraction; no unconditional global baseline update equation is established. Treat individual flag semantics as scoped branch roles, not fully qualified physical names. Keep unindexed calibration operands distinct from indexed working RAM at the same numerical offset. The TCC-38 sampled vbat column is not a calibration-limit read. No firmware, calibration, diagnostic or actuator edits.

## Direct archive reconciliation

Reopened 07_TCC38_20261213_031706_295192.zip as inert data, CRC PASS, SHA-256 d419e1e8af996c68dcbc1f374b61cfb7ce583c887a1433f844137544ea223a36. Recomputed the following from trace.csv, not just its report. Of 1901 records from BOOT onward:
- 1901/1901 have baseline 3 and flags 0x90 (bit 7 set, bit 4 set, bit 3 clear).
- Working TPS ranges 20..55; 0/1901 samples have working TPS below baseline.
- 627/627 CONTROL_OUT show MAP 95, coolant 154, drive flags 0; RPM code zero for seven samples and 23 for the other 620.
- The recorded flags and working/baseline relation are inconsistent with admission of the selected downward branch *at those sampled states*. They also show the transition-associated increment's blocking latch/state at those observations. These are not branch-entry observations; transient gate state between records is not excluded.
- The separate switch-state byte for the third path, its exact branch-time values and the calibration operands are not all recorded. DriveFlags=0 cannot substitute for the independent switch-state operand. Thus no causal blocker identification for the third path is claimed.

The lack of postboot baseline updates in TCC-38 is explained only in this limited observational sense. No claim of failed learning algorithm, exact complete admission contract, or real throttle position. The result remains HOLD_ONLY, one prior trajectory reused without recount.

## Next distinct evidence gate

Use the previously qualified TCC-PN-01 and TCC-ECT-01 input paths as dependencies, not new coverage. First inspect existing group07 composition evidence for baseline and actual eligibility observations; if it is insufficient, instrument ordinary offline routine entry/exit and read-only gate snapshots in a distinct normal profile. Preserve raw and working TPS, baseline, relative output, state and relevant qualification inputs on one clock. Do not force flags, bypass eligibility, alter firmware or drive a real actuator. Distinguish observation of baseline holding, an actually observed ordinary postboot change with writer provenance, and normal restart recovery. Request shared lifecycle fixture only after the ordinary change is demonstrated. No repeat of TCC-38, no new native cases, no additive global coverage, no shared registry or other group changes.
