# CPU16-G05-IRQ-ARBITRATION-INTEGRATION-01-20261212

PREPARED / NATIVE PENDING. Reuses reviewed arbitration contract (5395 assertions) and pinned recognition and fault adapters. No previous qualification repeated. Runner commit 34abe3bca533268b298752628ebdaa2b15a4e5ad, Git blob edb47dde7f0d48acb4ebb9d8388eb34d1cd73851. Core revision afa7bdb4043e2b3341a329a5c1bcca48dba3304e; no core edits.

Ten synthetic scenarios per CPU / RawFrameCPU: priority change and withdrawal; held IRQ7 IP drop with post-mask delay and denied step; supplied RTI frame drop and hold; access fault and latched denial; warm reset with fresh epoch and foreign offer rejection; WAI, BGND, LPSTOP; nonboundary guards. Actual CPU instruction retirements drive recognition histories. Mock commit must not mutate CPU snapshots; only completed retirement reopens a boundary. Expected 20 cases, 26 step receipts (20 completed, 2 denied, 2 access_fault, 2 latched_denial), 2 warm resets. Zero new ISA forms.

No actual IRQ entry, IACK, same-level IARB, vector selection, hardware wake, LPSTOP qualification, CLT or stock ROM. CPU16RM IRQ7 profile only. Test preparation and Git readback completed; native execution not observed. Main unchanged by this work. Owner launch must preserve full logs, partial results on failure, and checksum manifest. Prior canonical arbitration evidence remains separate; no aggregate increment.
