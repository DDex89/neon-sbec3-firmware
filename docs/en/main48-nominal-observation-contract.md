# MAIN-48 — synthetic observation provenance reference

2026-12-05. Executed a standalone Python reference model with no ECU, ROM, hardware, IRQ or actual scheduler model. All cadences are invented dimensionless fixture ticks, not observed or inferred ECU timing. Distinguishes source observation identity, publication and observation of derived values. Uses three input profiles (constant, gradual, and stepped) and 27 abstract cadence combinations. Compares stepwise observation tracking with independent closed-form calendar calculations and verifies range and provenance consistency.

| Measure | Count |
|---|---:|
| Fixture sequences | 81 |
| State observations | 7776 |
| Derived publications | 4536 |
| Discrepancies | 0 |

Published tools/nominal_observation_contract.py at b612e3616c0c091d87c24fbbafab70fa5e70fd8d. Initial local copy differed in two blank lines; normalized formatting to exact published blob 9901d3b91ad02ac4743cc51a956f9da34aac7eab and executed again, same result. Exact script SHA-256 f600e8f8bee099058c6f693d2fa5ea307f0fd4bac98c67f7c434f986eb10bd26; log SHA-256 05d7bc90ab48556f6b748e7ddeadf7caee968f41a24daa879cb6fd0170963b2f; trace SHA-256 fb8cfc12a75c5d2d80fea4f0a169b083723b84c659c081d4ac34e07a13433232. Preliminary run not counted again. The fixture model provides a generic observation contract only; no conclusions on actual firmware scheduling or age bounds.

Rehashed all five retained local ISA-CLOSURE-02 MAIN-47 stdout files; all five match the published MAIN-47 log SHA-256 values. No rerun of CPU16 in this pass. Concurrent ISA-CLOSURE-03 e0d05c208d54712c9303cd0b696a4253c6bc43f2 reports 832/842 bundled forms with handler paths including raw-only RTI and 10 missing, with model policy uncertainties. Not integrated or tested in MAIN-48. CAL57 4337720d648325ba48ce6cc19317636623c2046e reports separate nominal output-contract evidence and a source/decoder annotation discrepancy; no addition to MAIN counters. Historical MAIN-46/47 replay/replacement total remains 601728. Natural scheduling, actual measurement age, RAM ownership and physical retention open. No firmware, ASM, FLASH, calibration, XDF, core, CI or hardware changes. B03/B04/S01 OPEN.
