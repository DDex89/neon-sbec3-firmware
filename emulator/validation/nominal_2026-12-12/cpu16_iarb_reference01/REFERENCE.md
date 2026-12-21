# CPU16-G05-IARB-REFERENCE-01-20261212

Status: REFERENCE REVIEWED / CONTRACT PENDING. Baseline b77f685f10e1513d306006685f20bf6d5ab3a164. The guarded IRQ entry qualification is already published; no repeat needed.

## Primary reference

- Motorola MC68HC16Y3/MC68HC916Y3 User's Manual (1997 preliminary), section 5.8.3 and 5.8.4, printed 5-57 through 5-59, PDF pages 164–166 (zero-based), screenshots inspected: https://www.nxp.com/docs/en/user-guide/MC68HC16Y3UM.pdf
- Motorola MC68HC16Y1 Technical Summary Rev. 1, section 3.7.1, printed 54, PDF page 53 (zero-based), screenshot inspected: https://www.nxp.com/docs/en/data-sheet/MC68HC16Y1TS.pdf

Both references support a distinct module arbitration phase during IACK, after IRQ-level selection. Among eligible modules sharing the acknowledged level, nonzero IARB values determine precedence, 15 highest and 1 lowest. A lone requester still participates. Equal nonzero priorities are prohibited by the references; hardware outcome is not deterministic. Zero IARB with no contender leads to the spurious exception. External requests are represented by SCIM/SCIM2 for arbitration. Y3 additionally describes local PIT precedence over same-level external IRQ and internal module vector responses; this is a derivative-specific rule. Do not assign the documented Y1/Y3 reset values or module map to SBEC3 without evidence.

## Proposed bounded synthetic contract

Use an immutable snapshot of module identity, IRQ level, asserted request and IARB at the logical acknowledge stage. Retain the existing qualified level selector and IACK/vector contract unmodified. Distinguish module ownership from IRQ level and vector value; no inference of actual register mapping or device response. Only contenders at the acknowledged level are eligible. Single positive or distinct positive same-level requests may produce a unique owner. A no-contention all-zero request maps to the documented normalized spurious outcome; an empty/withdrawn snapshot is not equated to that case without a separate source qualification. Duplicate nonzero configuration and mixed zero/nonzero at the acknowledged level are conservative blocked/out-of-scope outcomes rather than invented silicon behavior. A losing request is not implicitly cleared. Module-internal source priority, physical arbitration timing, response ownership integration and actual SBEC3 derivative remain separate gates.

## Independently enumerated proposed matrix

Two labeled, asserted modules at the same already-selected level; all 16 x 16 IARB assignments and seven levels:
- 1470 distinct positive pairs: unique owner.
- 105 equal nonzero pairs: invalid configuration / blocked.
- 210 mixed zero/nonzero pairs: deferred / blocked host policy.
- 7 all-zero pairs: no-contention case.
Total 1792.

Single asserted module, 16 values x seven levels: 105 positive, seven zero, total 112. Total 1904 proposed matrix rows. Counts independently enumerated in this review; not an executed CPU or contract test. Additional ownership, level filtering, input validation, order invariance and stale-snapshot scenarios to be separately enumerated when implementing the contract.

No firmware, core, main, coverage counters or hardware modified. No new ISA credit. Reference applicability to actual SBEC3 silicon remains open; this does not close IARB implementation or native qualification. Next: reviewed standalone synthetic contract and its independent matrix oracle, then composition with the existing IACK stage.
