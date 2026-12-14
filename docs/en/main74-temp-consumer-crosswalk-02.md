# MAIN-74 / TEMP-CONSUMER-CROSSWALK-02 — dynamic thermal publication visibility

2026-12-15. **RETROSPECTIVE SNAPSHOT CONSISTENCY PASS, 2042/2042; changed publication visibility 186/186.** Group07 only. Inspection HEAD d8279ee0438e143969b54e0ede579c0829922c90. IAC-REGULATION-07 retains its original BLOCKED_OR_FAIL; no repeat of the interrupted run or changes to division policy. Proceed with an independent outstanding documentary thermal task.

## Primary evidence and verification
Opened both actual mounted owner ZIPs using Python zipfile/csv/hashlib. All CRCs pass, complete manifest membership and 18/18 SHA-256 member matches. No archived executable run. Independently computed outer digests:
- 07_TEMP_HISTORY02_20261213_084044_643906.zip: bfb6529230b643335e3d11cd2db77155c2871b2da9c4dab0a907e58d85746de0, 821 CSV rows.
- 07_TEMP_HISTORY04_20261213_090349_946013.zip: c250f8098add1f75ff1b85f31b47722a4b3e6c6749a9a379c49ceea67f748417, 3118 CSV rows.
Reuse intake reports main74-temp-history-02.md (a8f7c0efe4d7b579933111d3c9bfb267494d2987), main74-temp-history-04.md (6bb20ba8d2c10cd576e3f754cc842b5b0cc96e51), and prior static consumer crosswalk (66f2be1fa26ffc370117caa17a38a80c76de4d7f). Source c1c27611af370f5a1e6a0342215c2caac6e066d6, fixture 095e72114092887429cb8c0abbbee068cd15514f, WSL2 Python3.14.4 per existing intake. Owner-reported exact image 05269854 SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38, independently read back in TCC45, not freshly rehashed here.

## Method
Traverse each CSV in recorded row order independently. For each IAC_MANAGER_IN and TCC_CONTROL_IN compare the pair (working_ect, working_iat) to the most recent BOOT or TEMP_PROCESS_OUT snapshot. Track BOOT separately from post-process outputs. For each changed pair at TEMP_PROCESS_OUT, search for the first matching entry of each consumer strictly before the next changed output, using row sequence order. Convert clock differences to modeled ms at 16777216 Hz. No interpolation, joining across separate episodes, or assumed acquisition timestamps. Compare the pair jointly, not two separate coverage counts.

| Profile | IAC entries matching latest snapshot | TCC entries matching latest snapshot | Changed pair publications |
|---|---:|---:|---:|
| TEMP02 | 302/302 | 301/301 | 27 |
| TEMP04 | 720/720 | 719/719 | 66 |
| Total | 1022/1022 | 1020/1020 | 93 |

Of 2042 entries, 28 refer to the BOOT snapshot (7 per consumer per profile); 2014 refer to a process output. No pair mismatch. All 93 changed publications are visible at both kinds of entry before replacement, 186/186 visibility checks. Rising profile changes: 15 joint +1/+1, 12 ECT-only +1. Falling: 45 joint -1/-1, 21 ECT-only -1. These are changes of the combined tuple, not distinct native cases.

## Timing of first matching consumer entry after changed process output
| Profile | Consumer | Changed outputs seen | Min/median/max modeled ms |
|---|---|---:|---|
| TEMP02 | IAC | 27/27 | 8.755207 / 9.450674 / 9.971857 |
| TEMP02 | TCC | 27/27 | 10.881424 / 11.723399 / 12.438297 |
| TEMP04 | IAC | 66/66 | 8.577943 / 9.447098 / 10.102391 |
| TEMP04 | TCC | 66/66 | 10.887504 / 11.778951 / 12.429357 |

This is sampled visibility delay from process return, distinct from the earlier instruction-boundary first-change timings in the history reports. No claim of actual load, first use, raw acquisition age, or physical latency.

For all entries following TEMP_PROCESS_OUT, not just first changed-value entries, snapshot ages are:
| Profile | Consumer | Count | Min/median/max modeled ms |
|---|---|---:|---|
| TEMP02 | IAC | 295 | 8.755207 / 45.752406 / 94.118476 |
| TEMP02 | TCC | 294 | 10.881424 / 48.210680 / 96.318960 |
| TEMP04 | IAC | 713 | 8.577943 / 45.658350 / 93.923807 |
| TEMP04 | TCC | 712 | 10.887504 / 48.250973 / 96.310139 |

These are age relative to latest sampled process output even if that output is unchanged, not age since last actual value change. No universal schedule bounds inferred.

## Disposition
Two reused owner trajectories, no new execution or additive global independent coverage. Entry counts already registered; new analysis is temporal pairing and visibility for every changed joint publication, not new native cases. Dynamic ECT/IAT publication-to-entry consistency closed for both profiles. Actual consumer instruction reads, causal target response, acquisition identity, physical sensor timing, upward fractional slow reference and persistence remain open. IAC overflow dependency, TPS lifecycle and original FCC V9 archive remain unresolved. No firmware, calibration, emulator, CI, XDF, hardware, central registry or other group edits. Handoff ready for group01; receipt not confirmed.
