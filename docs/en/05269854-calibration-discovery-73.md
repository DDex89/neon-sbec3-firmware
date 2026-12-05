# CAL-DISCOVERY-73 — physical metadata disposition and post-S01 scheduling

2026-12-05. User agreed to defer native Windows and TunerPro qualification until after S01. Set both DEFERRED_POST_S01, not closed; do not suppress the strict full XDF geometry failure. S01 remains OPEN.

Re-read exact CAL23 metadata blob 363d54ed236c20c253d69147d2cfa6936b5ef393. Executed read-only JavaScript aggregation of the 50 records with digital-qualified-physical-open status. 50 unique addresses, all one-byte and raw, 18 distinct declared domains. 48 nominalReference objects present, two absent. No new arithmetic replay of CAL47, no physical promotion.

Planning groups (partition of existing metadata domains, not new physical qualification):
- MAP absolute/boundary/base/learned-limit domains: 18 (11+4+1+2).
- BARO absolute domain: 5.
- Pressure difference, margin and offset domains with nominal references: 17.
- Corrected voltage and voltage-margin domains: 8 (5+2+1).
- Special domains without nominal references: 2.

The grouping is for evidence collection and must not imply identical physical scale for all records in a group. Absolute pressure, differences and offsets cannot be assumed interchangeable. Physical sensor and diagnostic display correlation requires independent evidence. Preserve raw representation and prior digital classification; no new editable definitions.

Next independent work: seek existing sensor documentation and stationary read-only measurement evidence for physical units; if absent, identify a controlled measurement dependency and move to other independent S01 documentation tasks. No repeated arithmetic-only qualification. Native Windows and TunerPro deferred until S01 closure, with prior tests retained. Full XDF strict geometry FAIL, Lookup2D BLOCKED_PROVENANCE, adaptation lifecycle OPEN. No native emulator, generator, hardware measurement or CI execution. No changes to ASM, FLASH, core, calibration values, metadata manifests, XDF, generators, validators or hardware.
