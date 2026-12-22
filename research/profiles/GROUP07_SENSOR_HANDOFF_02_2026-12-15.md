# GROUP07-SENSOR-HANDOFF-02 — existing evidence availability and representation audit

2026-12-15. **DOCUMENTARY AUDIT PASS; primary acquisition-to-consumer qualification OPEN.** Exact SBEC3 target 05269854 only. FCC historical evidence is retained separately, not a new ROM qualification. Bench inspection HEAD 00807cf914f52578f475a28146ef451b266a9792, Stock 4c69df90ea8633547ed569cc3fdbd00758d8c186. Before publication these branches were ahead of main by 4 and 40 commits respectively, behind 0. No new native or hardware execution.

## Availability audit

Read both recursive Git trees at these pins: Bench 1871 entries, Stock 1112, both untruncated. Reviewed nominal stock ADC aggregate, ADC sequence reconciliation, MAP uncertainty, consumer catalogue, FCC V9/V10 suite sections, composition review and the Group07 reports. Exact-title search across conversation/library for four archives (FCC V9, TEMP05, TCC41, IAC07) returned no hits; no owner ZIPs mounted in the current runtime. This is bounded retrieval evidence, not a claim of global absence.

| Candidate | Result |
|---|---|
| Bench validation/nominal_2026-12-05/stock_adc_observe/results.json (40104cf90ffd652113375a6c9696dce4df0a1250) | Actual remote JSON reread and reaggregated in JS: 12 runs, 1012 Main, 1536 phase, 12608 completed sequences, 20 restarts, zero early reads/errors. Only per-run part/rpm/batteryAdcRaw, counts and outcome fields; no per-event processed sensor history, acquisition IDs, consumer loads or filter words. FCC variants 5007033 and 5269718, not selected SBEC3. |
| ADC sequence reconciliation (fbb1b1eed4546946f999730afd2900bb83956cf4) | Correct interpretation: completed four-result sequences, not individually timed acquisitions. Historical restarts are model events, not demonstrated hardware defects. |
| MAP uncertainty (4ef21cf3c3254bad884bf9ddbbad543c78d0822d) | Synthetic passive voltage/pressure reference, not physical sensor calibration or exact-image firmware lineage. |
| Sensor consumer catalogue (041be58e34ff01ca469ef76998884dab10a65be6) | Documentary table catalogue, not dynamic consumer records. |
| FCC reference suite (52c2f9cf46493bb59d4b9c8eb248e560dc42dbe3) | V9/V10 previously reviewed, original fcc_s01_native_v9_20261207_113215.zip SHA-256 85bfa9672d7435d1be1307926cf2fbe201a043d3498f5fb39704f0af14b4cedd not retrieved. Preserve 622/624 same-snapshot and two prior-reference matches. |
| TCC composition archive (5c591a41ce271a4b3fb7f9c759012061205fefdf) | Confirmed path and blob in Bench tree, review fe9a7bd68812d591dc51f294b51c0fdc2260c1ce explicitly supersedes its publication-pending paragraph. TCC46 previously checked CSV field limitations. Archive not decompressed or rehashed in this cycle. |
| Stock MAP-TPS-CROSSWALK-01 (2175082d4128a98e165cc8b2839d8c298d0970a0) | 1640 joint boundary matches and 502 paired TPS observations; primary fractional states, runtime temperature-dependent coefficient observations and conversion IDs not established. |
| Stock MAIN61 (46dd15ebb0b48889aba51994fdcbbd3f9ba79c79) | Historical isolated nominal arithmetic, not acquisition-to-consumer scheduling. |

No newly retrieved candidate closes the primary MAP/TPS observation gap. No claim that every artifact outside the reviewed paths has been inspected.

## Independent unit-reference arithmetic

Reopened CAL-UNITS-15 (856afeeef9680563e2d197b2449b15347fcc007e). JS enumerated x=0..255 comparing its documented diagnostic arithmetic floor((105*x+128)/256) against exact rational nominal rounding floor((1000*x+1214)/2428). Reproduced 204 equal and 52 unequal cases, with diagnostic one kPa lower in every unequal case; first differing code28 and last254. New descriptive breakdown: diagnostic outputs span 0..105 with 106 distinct output values; one output has one input code, 60 have two codes, 45 have three. This makes the rounded diagnostic conversion non-invertible as an exact source-code reconstruction. For the documented temperature expression max(0,x-88)-40, 88 inputs (0..87) are below the nominal -40 C clipping boundary. These are arithmetic checks of prior formulas, not fresh source, physical, or runtime qualification. Do not apply the pressure conversion to the live MAP byte without producer proof, or infer an actual thermistor curve. No new independent native coverage.

## Delta handoff (historical evidence, not recounted)

- TEMP05 (a6e762c020d1807fec0a67dcd6caab6dfa9d85a6): successful owner rising observation; two positive full-word updates complement TEMP04's two negative updates. TEMP06 (b9ce5ffe4d2465c2edf49fe0490b81bcc30383e8): conditional fixed-target mathematical result only, full native settling remains OPEN.
- TEMP-CONSUMER-02 (6aef50cc8cd1531b636c0dd6f94cf924ea84e5a7): 2042/2042 boundary snapshots and 186/186 changed-publication visibility comparisons, reused trajectories. No actual instruction read or causal response claimed.
- TCC45 (de9c104d62e6ec61e1c7049b57fcab20170e0a81): prior independent exact-image digest readback; TCC46 (ec34f8a87d6cda78e2942ec70eb6a8d4c0104b5b): rising ratio observed, decreasing remains OPEN. No new exact-image readback this cycle.
- IAC07 (8e6f7df9f51bee73c7429db7559d5073dfc9efb6): original BLOCKED_OR_FAIL, 453 completed prefix RPM comparisons, active regulation OPEN. CPU16 signed division halt attribution remains unresolved. No workaround or repeat proposed.
- VBAT02 (9697a2130dae55d9ffafc3c53160993d351e6b83): prior 75/75 neutral MAIN publications and 302/302 actual selected loads; non-neutral and downstream output remain OPEN; no acquisition identity.
- Historical exact-image SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38, source c1c27611af370f5a1e6a0342215c2caac6e066d6, fixture 095e72114092887429cb8c0abbbee068cd15514f, WSL2 Python3.14.4 as documented. No fresh ROM or fixture rehash.

## Disposition

For group01/group11: documentary delta ready, receipt not confirmed. Next inputs: original owner evidence containing missing primary sensor observation fields, ordinary lifecycle evidence for TPS learning/retention from group03, and CPU16 halt diagnosis from group05. Existing profiles should not be repeated merely to inflate counts. Physical qualification DEFERRED. No stock, firmware, calibration, XDF, CI, hardware, shared registry or other-group changes. Bench workflow at inspection pin is manual-only; Stock build declares push/pull_request triggers, so this documentary delta is placed in the group's Bench branch rather than writing Stock without confirmed CI status. No CI dispatch.
