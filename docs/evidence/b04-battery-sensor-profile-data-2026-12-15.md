# B03/B04 — battery sensor profile data comparison

Evidence ID B04-BATTERY-SENSOR-PROFILE-DATA-20261215. Group 04. Input 16253792e4ed1a4370fa96ece279869afb5aefbd. Read-only stock data verification for per-ROM reference profiles, independent of the pending common peripheral integration.

Local Python read all seven FLASH members from the owner archive SBEC3-S01-RING-IRQ-evidence.zip. Recomputed sizes and SHA-256 of each; all seven match the identities in [lifecycle matrix](group04-lifecycle-acceptance-matrix-2026-12-15.md). Read 11 battery-temperature/voltage reference constants per D/E/F/G original and the voltage filter scalar from both C originals. Multi-byte values interpreted big endian. Compared named catalogue fields from the exact pinned revision for AH, AI, F and G (11 each) and 05007038 (one field). AJ and 05293148AA lack independently confirmed catalogue mappings in this review: checked candidate corresponding positions against the original bytes separately, not counted as named attribution PASS.

| Stock reference parameter | AH/AI/F (each) | AJ candidate | G |
|---|---:|---:|---:|
| BattTempSoakStep | 6 | 6 | 6 |
| BattTempOffTimeMax | 10 | 10 | 10 |
| BattTempModelUpCount | 32970 | 32970 | 32970 |
| BattTempModelDownCount | 32566 | 32566 | 32566 |
| BattTempDriveSpeedMin | 0 | 0 | 36 |
| BattTempDriveCountMin | 0 | 0 | 56 |
| BattTempDriveCountMax | 0 | 0 | 75 |
| BattTempStartTime | 0 | 0 | 0 |
| BattTempOffTimeMin | 0 | 0 | 120 |
| BatteryVoltsFilter | 128 | 128 | 32 |
| BatteryVoltsDwellFilter | 192 | 192 | 192 |

Both C original byte observations for BatteryVoltsFilter equal 128, one catalogue-confirmed and one candidate. In the eleven B04 fields, six are identical across the five images and five differ in G; all eleven candidate AJ values match AI. Total 57 scalar observations, 45/45 named catalogue matches and 12 candidate-layout observations (11 AJ, one C). These are data observations, not executions or physical sensor measurements. Identical values do not prove equivalent callers; differences motivate separate reference profiles. No changes to stock calibration.

Catalogue Git blob pins: 05007038 d8244a80591ddf082fb44c6fe4a56f397521f5cf; AH 1e811fc52fe7a20ffefdaadd0aff949b5c6b61a1; AI 36ed4c9b8d48e6ed35ebe5925061856b94dc20ea; F 2fe789b594689b195294d2adb7e88cc700932bfc; G 2f98798e6384a784272f30ea187ab381b632b77e.

## Group 05 dependency

Reviewed latest observed Bench group-05 HEAD 7dce28235071c8a7ee070bedfdd800c051da24c9 and validation/nominal_2026-12-15/cpu16_event_domain_closure01/RESULT.md (blob 5fdb077dddebe73fc2a887264bb6de53e4ad3e2d). EVENT_DOMAIN_CLOSURE01 reports 6 fixtures / 18 epochs, 774 assertions, 0 actual CPU and 0 actual device executions. Eighteen complete generated prefixes comprise six known epochs and twelve unknown/unanchored epochs; not eighteen complete elapsed-time domains. The report explicitly excludes live enforced transitions and actual CPU/peripheral integration. No applicable new E2.4 acceptance demonstrated by this reviewed report. E2.4–6, B03 natural composition and full lifecycle remain OPEN. No new native runs, paired EEPROM or hardware observations. Exact primary Initial Reset Composition package remains pending; no repeated local archive search performed this cycle. Group 01 intake candidate. No firmware, calibration, shared model, CI, main or other-group changes.
