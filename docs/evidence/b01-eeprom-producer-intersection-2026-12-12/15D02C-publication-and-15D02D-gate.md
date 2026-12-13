# 15D02C exact archive publication and 15D02D gate — 2026-12-13

15D02C 8/8 owner native directed PASS; previous intake a219cacd137ff17cad6e82aa7f64d8d4a32eceba. Full audit JSON published 8eb0be137b8418591455a2c7851974b471ca844c, blob 9046ff6bdd7621313501aef7f6ba5bec53b2e4c2, byte length 97337. Exact original ZIP now published, superseding the original intake's archive-publication limitation:

- path: originals/B01_EEPROM_15D02C_20261212_231716_132655.zip
- size: 47538 bytes
- SHA-256: 85020f0d411884d3e4d5ba7364947eead1c4766e415394f09788ee4de57bf269
- Git blob: bf71cdab1fe60b4f56415abbf5a9252b4214bb8c
- archive commit: 61f943e3e8fe6ba0484ee3a0c1ddc21d902c5c53
- verified local digest and matching remote Git blob/tree entry size and SHA. No repackaging. Repository is public; original retains its original path metadata. No claim of separate raw native ZIP publication (not present inside the supplied C wrapper).

15D02D prepared and published at 07083b73add3046fde378c090e645b143981e247; tools/qualification/run_b01_eeprom_15d02d.py, Git blob 1a44e09b6877e857285d81512731ef4bf0e230b5, SHA-256 8b5cec3f1159fa84bad3f79870a69484a6e7f5e7aace991f285d5822f1c2b482. Derived only from verified 15D02C runner; no firmware/core/calibration edits. Matrix four ROMs x early/held x supplied high/low byte persistence = 16 distinct cases. Host syntax/self-test PASS: expected mixed words 7B6C/3AD4, exactly one changed byte in 512-byte model, outside scope unchanged, idempotent partial fixture, verified base runner. CPU executions zero. Runtime checks include full device reconstruction, readback, P1696 provenance, warm mirror consistency and no new target program after reset. Actual native execution remains OPEN. WSL launcher uses embedded verified runners, pinned local-first sources, bounded three-attempt DNS retry on transient fetch errors, and preserves both exact native ZIP and outer wrapper. This tests supplied model outcomes, not physical EEPROM interruption.

Reported ledger remains 15222 directed PASS, 417 independent historical; series 15: 140 PASS. No repeat of earlier nominal/discarded cases. Remaining natural producer completion and physical validation remain separate OPEN scope. Group 01 owns central registry and main integration.
