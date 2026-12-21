# CPU16 nominal coordinator admission — 2026-12-11

Published group 05 snapshot: 81bbf70e6f517ed72dbb5cba0051599977bf1331. Coordinator pre-admission: 7d94365e095177fbbd81486b36aa615f28960d1f. Main eff161c65630c0f1bcf70a1e2436c0074903be0b.

Baseline 130 forms from seven reports; 218988 completed, 1783464 reference-derived nominal CLT. Read original ALU and MEMORY JSON, manifests and stdout from pinned group branch; compared 452 rows against fixed reference and plan. No runner replay or new measured timing. Source blobs: b7e50c91c317740a1aaaa89b1036506bdcbb12f1, 15bca8ec8d51803d46f7d731d916f15d417327de, 7055d137b50dbdea9d1aa18796d2de09ba20a9bf, c76bef9451c173f0a8c8cb91d18f6ae664bba1b8, 5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14.

| Predicate | Result |
|---|---|
| source blob pins | PASS |
| catalogue and baseline membership | PASS |
| historical sums | PASS |
| batch 324 identity | PASS |
| batch 324 per-row CLT | PASS |
| batch 324 sum | PASS |
| batch 324 qualification boundary | PASS |
| batch 128 identity | PASS |
| batch 128 per-row CLT | PASS |
| batch 128 sum | PASS |
| batch 128 qualification boundary | PASS |
| union and totals | PASS |

Accepted: 582/793 fixed forms; 211 remaining; 482428 completed synthetic instructions; 3339616 reference-derived nominal CLT. Prior prepared record retained historically, superseded by native ALU evidence for this scope. Observed and physical CLT null, new unique semantic coverage zero. RMW-121 prepared only; not admitted. S01 OPEN. No CI, firmware, hardware or core changes.
