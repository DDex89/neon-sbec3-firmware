# CPU16-G05-IRQ-RECOGNITION-INTEGRATION-01-20261212 — NATIVE PASS / REVIEWED

Owner archive: 05_CPU16_IRQ_RECOGNITION_20261212_060900_648193639.zip (8872 bytes).
SHA-256: d277fb60a279ca95a0de5d966e299bf7a9e004058303c389c93957ef566ff4e1.
ZIP CRC PASS; 3/3 listed member SHA-256 PASS; exit code 0; 26 PASS lines; Python 3.14.4.
Primary members:
- native.json (213969 bytes): e32a85ec9858bec8339f8adc2e3dc9c5b3b91a82814c4c8bfe915e209a122d24
- launcher.log (1308 bytes): f9f052b15f3ee6c0e103b4472ee25888826352f0bf2786eae0b100589fcf4bde
- exitcode.txt (2 bytes): 9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa

Runner 313b61b6340904c6914385a59c9ec1ee5351c51d, Git blob 7d7234996d2387c1a086598f18eb3da672a0a0b0 fetched independently from group branch; reported SHA-256 9c2162d0be9cae038bfa5ffcb527de9504090887d1032c98961bb3b3b6941da4 matches prepared pin and launcher hash check. Prior runner 223c4197c99ce569ec50c8bb3c85736227074660, SHA-256 7d03de20b52a0ede9086b1ec0c15dd04eab181ceeb2c1b8913bfd9a6e7254bbd. IRQ contract SHA-256 93c22a96b5c65307261acf0ec625f9e9a8c43daa61a800e82812c58a89929af9. Firmware revision afa7bdb4043e2b3341a329a5c1bcca48dba3304e; reported four core pins and nine dependency digests agree with preparation and previous reviewed MMIO fault requalification. No new reviewer CPU execution.

| Metric | Observed |
|---|---:|
| Cases | 26 |
| Normalized samples | 88 |
| Recognition decisions | 148 |
| Step receipts | 66 |
| Completed instructions | 46 |
| Admission denials | 8 |
| Access faults | 2 |
| Internal faults | 2 |
| Boundary faults | 2 |
| Latched denials | 6 |
| IRQ entries | 0 |

Independent offline replay of all 302 events PASS: consecutive samples and intersection qualification (88); retirement increments, delay preservation/release, fault latch and no-dispatch receipts (66); independently recomputed effective IP, eligible levels, blocker order, unchanged recognition state and null timing (148). All 26 final states match replay. All 13 CPU/RawFrameCPU event-history pairs are identical. Warm-reset history combines old and new epochs; per-case final-session totals omit old-epoch step, so aggregate must be reconstructed from all events (46 completed, not 44 from final-session totals). No previous native runs repeated.

Cases per CPU: delay_ANDP, delay_ORP, delay_TAP, delay_TDP, delay_chain, access_fault, internal_fault, boundary_fault, wai, lpstop, bgnd, lpstop_inhibited, warm_reset_epoch. Eligibility only; no IRQ7, arbitration, vector/exception entry or wake. Higher exception and first-handler windows remain caller-supplied. Synthetic normalized input, not physical pin timing. New ISA forms 0; nominal/observed/physical CLT null; stock ROM null. No aggregate increment. Coordinator admission pending; full primary archive remains attached to owner conversation, not yet published to Git. Next distinct block: IRQ7 recognition contract; then arbitration and actual entry integration separately.
