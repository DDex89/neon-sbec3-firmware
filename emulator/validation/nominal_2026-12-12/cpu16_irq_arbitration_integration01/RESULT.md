# CPU16-G05-IRQ-ARBITRATION-INTEGRATION-01-20261212 — NATIVE PASS / REVIEWED

Owner archive: 05_CPU16_IRQ_ARBITRATION_INTEGRATION01_20261212_070743_002111831.zip, 9702 bytes, SHA-256 63ab9ac193d0dec62ef826fd0d1fc686e2c1cdad5c080a29c8a7491de0788356. ZIP CRC PASS, 3/3 listed SHA-256 PASS, exit code 0. Twenty PASS scenario lines. Both pinned Git fetches succeeded without fallback. Python 3.14.4. Runner 34abe3bca533268b298752628ebdaa2b15a4e5ad, SHA-256 a4bde46f3556a5b7f72233a2943b83c9503fe45771123fe6427443808444c464, matches launcher and native report; dependency checks logged OK. Core revision afa7bdb4043e2b3341a329a5c1bcca48dba3304e.

Primary evidence: [native.json](owner_native/native.json), [launcher.log](owner_native/launcher.log), [exitcode.txt](owner_native/exitcode.txt), [SHA256SUMS.txt](owner_native/SHA256SUMS.txt). All four text files transferred using extracted contents/event data, Git blob IDs matched original archive bytes before publication and after readback. Native JSON 254622 bytes, SHA-256 067237cd4442ec50821c14d5e32325ede6204d9282653b9a31bbd3214369e821, Git blob 644af40caa1c3d0abfaae07d2cf2e39296476811. Evidence commit d8aa970ecdb809213fb3680434d5cf2f0a36d6a4. Original ZIP remains owner attachment. No reviewer rerun of CPU execution.

| Metric | Observed |
|---|---:|
| Cases | 20 |
| Events | 214 |
| Normalized samples | 76 |
| Offers | 56 |
| Mock commits | 46 |
| Accepted IRQ7 / IRQ6 | 22 / 2 |
| Rejected commits | 22 |
| Step receipts | 26 |
| Completed / denied / access fault / latched denial | 20 / 2 / 2 / 2 |
| Warm reset / window changes | 2 / 8 |

Independent offline Python review: 599 assertions PASS: 214 complete recognition state matches, 214 boundary/PC/step/revision matches, 56 offer recomputations, 24 accepted-priority checks, 22 rejected-receipt checks, 26 before-boundary receipt matches, 20 final states, 4 denial invariants, 4 RTI return/trace checks, 2 fault receipts, 2 reset receipts, 10 identical CPU/RawFrameCPU scenario pairs and 1 aggregate recount. Rejected offer identities themselves are not serialized; rejection receipts and absence of state changes checked, not reconstructed token identity. RTI uses supplied synthetic frame. Warm reset opens fresh epoch. WAI/BGND/LPSTOP guard cases retain no-wake scope.

PASS restricted to synthetic CPU retirement + host arbitration integration. Zero new ISA forms. No actual IRQ entry, IACK, same-level IARB, vector selection, hardware wake, LPSTOP qualification, CLT or stock ROM. CPU16RM IRQ7 profile only; derivative discrepancy remains unresolved. No aggregate increment. Group 05 branch publication; main unchanged by this review, coordinator admission pending.

Next: IRQ7 exception entry reference and qualification, separate from physical IACK/vector generation and wake behavior.
