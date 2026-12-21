# CPU16 timing reference accounting — owner replay reconciliation (2026-12-06)

[Updated ACCOUNTING-02 owner evidence](https://github.com/DDex89/neon-sbec3-firmware/blob/5f017ccc28730a70d89e31bf0910dbad458a12e3/docs/en/cpu16-nominal-reference-accounting-02.md) supersedes the pending exact-catalogue status in the [semantic/timing reference reconciliation](https://github.com/DDex89/ECU-Test-Bench/blob/acf1fcce2f44a42d3c5024126af6593f82286a01/profiles/CPU16_SEMANTIC_TIMING_REFERENCE_RECONCILIATION_2026-12-06.md).

Owner Windows CLI, Node v24.22.1: 856 assertions PASS, exit 0, exact helper blob e1141e9f83339dac424dedb2f4255760d0f088e2, runner a76163040fb5ae1dacaf91cc099612c2f557dfe1 and reference 5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14. 842 reference rows, 793 fixed, 49 nonfixed, fixed catalogue subtotal 4578 CLT, total null. Full exact-catalogue accounting reproducibility CLOSED. Previous aggregate, projection and connector replays are not additive. No new unique coverage, CPU execution or firmware cases; owner-reported evidence.

## Next evidence gate

Reference lookup and actual timing measurements must remain separate. Establish the clock domain, measurement provenance and repeatability of ordinary fixed-duration cases before claiming measured timing qualification. Keep conditional and source-restricted entries separate. Timing integration and independent measurement OPEN. Existing joined matrix unchanged. No source, calibration, CI or hardware changes.

Previous report update encountered a concurrent Git conflict; this separate reconciliation avoids overwriting the historical report.