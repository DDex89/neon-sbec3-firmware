# CAL-DISCOVERY-49 — adaptation index and bounded-step arithmetic

2026-12-05. Read-only continuation of CAL48. Fetched pinned source revision 6a128c3eb135f90bfbaf6e77cb61612e8c0db0f5: bank0 blob a29905d26d99f79d36cf41ae991b0f764dea5b11, bank1 blob d52ae25c07425b84b3b70d4dba4e6aa60cfc4d26. Re-fetched the original ROM via ReCore revision 93e9658ba48077c5a859d703110e9eca15de09ad, decoded 131072 bytes, returned blob e61e8c99813e95d2cfb4c8327c58bb2922fd01d0. No fresh independent ROM digest.

## Source and model evidence

Bank0 12965–13005 computes and publishes a bounded selected index before the later indexed access branches at 13051–13099. One index is selected and the other is assigned an inactive sentinel. Lexical examination of both source banks found the explicit index stores and later reads in the reviewed bank0 routine; no matching literal references in bank1. The scan does not exclude computed aliases, broad writes, interrupts or other state producers. Stock array-enable option remains inactive in the original ROM. This is distinct from whether the encompassing routine and its other state updates run.

Independent JavaScript loop model and first-matching-threshold expression, using actual stock threshold metadata and the complete prior-byte/input-byte domain, repeated for two selection states: 131072 model cases, zero mismatches, zero out-of-range selected indices, zero inactive-sentinel mismatches. Three distinct selected indices observed for the stock constants within this unconstrained input domain. This is not physical or actual runtime reachability; the index-only 65536-case domain overlaps CAL28 and the two selection cases repeat that arithmetic domain. No new unique CPU16 executions.

Reviewed bounded-step helper at bank0 15700–15710. Compared source-derived conditional one-step arithmetic against independent signed-distance expression over all byte pairs and two gate states: 131072 model cases, zero discrepancies, zero byte-range failures, zero distance/step-limit failures. This model tests ordinary byte arithmetic only; it does not execute the helper, test its real register/CCR side effects, stack, timing, caller scheduling or actual interrupts. Combined 262144 modeled evaluations, not an independent cumulative native regression count.

## Disposition

Selected-index and step arithmetic consistent in the isolated model. Full dynamic ownership, first-use correctness and actual retained RAM behavior remain open. No fresh native CPU16 execution, hardware, TunerPro, generation or DNS check. No changes to firmware, ASM, FLASH, stock calibration values, XDF, generators, CI or hardware. S01 OPEN.
