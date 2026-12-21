# CPU16-G05-IRQ7-INTEGRATION-01-20261212

PREPARED / NATIVE PENDING. Reuses reviewed IRQ7 unit contract (c980c718bba0e46626110200ecbaef780e1e3dc3) and prior fault/session fixture, without rerunning prior qualification. Core revision afa7bdb4043e2b3341a329a5c1bcca48dba3304e unchanged.

Runner commit 2aa2c45e8acff31c7a67bc461d663980c9ad1b98, blob 62d7ee44e4e5793bc0894e814c210f1042f6ed36, SHA256 07a276db2ec0976d9ab5e29e3d24f28fe35b0698faaef665eaadf3a0570c65aa. Dependencies: IRQ7 contract commit a2caa3027da0b68acee1b8b044aaf02769820870 SHA256 26fc6eb770aa1ff30b317b43706c5cbb4e3f9b799155d39ee55d2a18e6721f11; fault runner 223c4197c99ce569ec50c8bb3c85736227074660 SHA256 7d03de20b52a0ede9086b1ec0c15dd04eab181ceeb2c1b8913bfd9a6e7254bbd. All three fetched and SHA256 checked during preparation.

Expected 24 cases (12 per CPU), 38 completed instructions, four denied admissions, two access faults, two latched denials, 46 step receipts, two warm resets. Actual ANDP, ORP, TAP, TDP, NOP, RTI, WAI, BGND, LPSTOP and faulting store. RTI uses a synthetic supplied frame (not IRQ7 entry); two reads per RTI. Known IP derived from CPU CCR at successful retirement. Mock acceptance consumes host token without modifying CPU. No real IACK, vector entry, priority arbitration, hardware wake or timing. LPSTOP only exercises conservative exclusion. Higher-exception windows are supplied, not derived. No stock ROM, no new ISA forms or aggregate increment. Prior coverage 582/793 unchanged. Native execution pending; primary output native.json or partial.json plus launcher.log and exitcode.

Group 05 diverged from concurrently advancing main at preparation; no force push or main edits. Coordinator to reconcile after evidence review.
