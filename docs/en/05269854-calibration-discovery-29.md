# CAL-DISCOVERY-29 — consolidated inventory and registry reconciliation

2026-12-05. Latest commits returned at start: SBEC3 173c586e5dddab9f835d69d232914b84a271fd3d; ECU Test Bench 4f3187b5a8eb9875bb19cbb1d47c9558cdbf711e; ReCore 1975dd0ef88b43f1c7d457f83590c8f5127e2a5c. CAL26–28 references present in SBEC3 RESEARCH_REFERENCES.md and ECU Test Bench RESEARCH_REGISTER.md. Research generator blob 1e2e825afbb32eefef0d5b2c765ca1e5efd62ead, geometry validator blob 096f9e76026db4a57f832fd2ef5040971c2ced4d and curated XDF blob 5dcd713b2381518a030f12671e5039688b766122 unchanged against previous records.

## Global inventory

[Machine-readable read-only summary](05269854-calibration-discovery-29-inventory.json), commit 103c3394f1acede33c5c3b441f91998075a8c874. Four existing inventory classes combined without changing their original manifests; CAL28 selector supplement included. 347 ordinary/special table spans (7189 bytes), 194 scalar spans (228), 39 condition list spans (731), three direct-index spans (27). Total 583 spans, 8175 bytes. Executed all 169653 distinct pair comparisons, zero intersections, invalid ranges or out-of-ROM spans. 347 distinct Z addresses. All 6454 axis/value cell addresses in manifest geometry are integral, within corresponding spans and unique within their axes. No actual generated XDF comparison in this pass.

## Stock readback

Pinned historical ReCore original fetched as base64 again, same blob e61e8c99813e95d2cfb4c8327c58bb2922fd01d0 and 131072 bytes. CAL28 SHA-256 reused, not recalculated here. All 194 scalar rows (228 bytes) and all three direct-index structures (27 bytes) compared with recorded bytes; no mismatch. All 39 condition-list counts match stock header bytes and recorded size relation; this is header/layout verification only, not a new functional review of condition entries. No new calibration structure admitted; physical semantics, indirect readers and adaptation lifecycle remain open.

## Limitations and next

Native full generation and XDF validation, TunerPro, CPU16 replay and hardware not executed. Previous DNS limitation not independently retested here. CAL30: review remaining benign calibration provenance and close outstanding lifecycle questions where source evidence permits; repeat actual native XDF comparison when a checkout is available. No ASM, FLASH, calibration values, XDF, either generator, CI or hardware changes. S01 OPEN.
