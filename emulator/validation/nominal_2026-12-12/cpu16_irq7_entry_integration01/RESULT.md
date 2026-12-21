# CPU16-G05-IRQ7-ENTRY-INTEGRATION-01-20261212 — NATIVE PASS / REVIEWED

Owner ZIP 05_CPU16_IRQ7_ENTRY_INTEGRATION01_20261212_142102_911676969.zip, 11575 bytes, SHA-256 2b3bf727d53612b5e45d46fcb4f47ac81af60f946bfe3c727aa432d70b3db464. Direct Python ZIP inspection: CRC PASS, all 3 listed SHA-256 PASS, exit code 0. Both pinned Git fetches succeeded; five runner dependency checks OK in launcher. Runner 7301de70c77565bacee8456a04f3de356d23e30b, SHA-256 e207643d86d5e26019b03375a516eab22726825ca05605be9ba2312ce3b653e3, firmware afa7bdb4043e2b3341a329a5c1bcca48dba3304e. Python 3.14.4.

Primary evidence: [native.json](owner_native/native.json), [launcher.log](owner_native/launcher.log), [exitcode.txt](owner_native/exitcode.txt), [SHA256SUMS.txt](owner_native/SHA256SUMS.txt). Original archive members inspected directly; text transfer reconstructed from extracted data and matched exact original member Git blob IDs before publication and after readback. Native JSON 339152 bytes, SHA-256 b59ea96d97abd20b58fd6910bc4c6bd798fc853f18ac877564dbfb193f422b2b, blob 2858709d539ecd0ae7e7218cc4765fd16650aa10. Primary publication complete at b12abf625e63177d038ebd05682a62f70ada139c. Original ZIP retained as owner attachment. Concurrent branch changes observed; all four canonical blobs rechecked without overwriting separate repeat evidence.

| Metric | Observed |
|---|---:|
| Cases | 18 |
| Events | 172 |
| Entry | 16 |
| Completed NOP / RTI | 16 / 16 |
| Rejected entries | 18 |
| Samples / offers | 72 / 32 |
| Synthetic fault guards | 2 |

Independent Python replay directly from original native JSON: 297 grouped checks PASS (172 full event state comparisons, 32 offers, 32 retirements, 18 rejected entry checks including recomputed SHA-256 of synthetic memory before/after, 18 final states, 16 entry transitions, 9 matched CPU/RawFrameCPU scenario pairs). Independently reconstructed frame words, trace, register snapshot, PC/SP/CCR, recognition histories, boundary and revision for every event. Verified held-IP retrigger, first-handler guard, nested entry and return, stale priority, invalid-handler non-consumption, suspended and fault guards. Foreign epoch token identity not serialized; owner runner exercised rejection, replay checked unchanged state and memory, not object identity. No reviewer CPU rerun.

PASS restricted to synthetic running-boundary IRQ7 entry with supplied bank-zero handler. Fresh session is not hardware reset; fault guard is synthetic, not physical fault qualification. No actual IACK, vector lookup, hardware wake, LPSTOP, entry fault recovery, physical timing, stock ROM, or new ISA forms. No aggregate increment. Group branch only; main untouched by this review.

Next: vector/IACK reference and explicit contract, separate from physical bus cycles and derivative-specific peripheral behavior; then integrate only qualified semantics.
