# CPU16-G05-IRQ7-ENTRY-01-20261212 — NATIVE PASS / REVIEWED

Owner archive: 05_CPU16_IRQ7_ENTRY01_20261212_140555_850927484.zip (35003 bytes), SHA-256 2ae8ae8ff685d1f2705afa458cd46d3428c0675885c44d458c7539661e03b62f. Direct ZIP inspection: CRC PASS; 3/3 listed SHA-256 PASS, exit code 0. Both pinned Git fetches succeeded. Python 3.14.4. Runner commit 95749c9c0c26d06fe2de859f313f5ade9c0db11c, reported SHA-256 7efb805b96f741ff216e908b1f7a9b6043f2487b3ec4d848c91ccd479f44de50 in launcher and native.json. Core revision afa7bdb4043e2b3341a329a5c1bcca48dba3304e.

Primary evidence: [native.json](owner_native/native.json), [launcher.log](owner_native/launcher.log), [exitcode.txt](owner_native/exitcode.txt), [SHA256SUMS.txt](owner_native/SHA256SUMS.txt). All four files published; transferred text checked against Git blob IDs computed directly from original archive members, then fetched back and matched. Native JSON: 1252181 bytes, SHA-256 36691fa605317c97f4c1c970242449f0456c878ea932c2d5f0c91c8fec1060f6, blob aee172111ea20469ff0c253494c86bb9028856b4. Primary publication complete at fb6584fd608acd7f0347f8fb28d9f8f0ef6235a6. Original ZIP remains owner attachment.

| Metric | Observed |
|---|---:|
| Accepted IRQ7 entry cases | 2048 |
| NOP retirements | 2048 |
| RTI retirements | 2048 |
| Rejected entry guards | 16 |
| Unique matrix tuples | 2048 |
| Return-address bank carry (including wrap) | 1536 |
| 20-bit return-address wraps | 96 |
| Stack bank crossings | 1024 |
| Matched CPU/RawFrameCPU pairs | 1024/1024 |

Independent Python review of the actual uploaded ZIP: recomputed all member hashes, complete Cartesian case set (no duplicates or missing rows), expected handler and stack address, entry CCR/PC/SP/steps, final CCR/PC/SP/steps, ordered two stack writes and two reads for every case. Checked all 16 guard labels/statuses, aggregate counters, null timing and ROM fields and zero out-of-scope counts. Identical serialized result pairs for both CPU variants. NOP/RTI and register preservation checks are reported by the owner runner; no reviewer CPU rerun. The compact report does not serialize full register snapshots or individual rejected guard snapshots; those checks cannot be replayed independently from JSON.

Scope: isolated accepted IRQ7 at a running boundary with explicitly supplied bank-zero handler, synthetic flat memory and qualified stack-frame/RTI behavior. Not actual arbitration-to-entry integration, IACK, vector acquisition, physical timing, wake, bus fault policy, or stock ROM. No new ISA forms or aggregate increment. Main unchanged by this review; coordinator admission separate.

Next: connect accepted IRQ7 selection to entry and track entry versus completed instruction retirement, with explicit supplied handler and separate fault/reset policy; keep unqualified vector/IACK/wake out of scope.
