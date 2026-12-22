# GROUP07 — recovered primary data follow-up, 2026-12-15

**Nine originals received and independently verified; binary remote publication PENDING.** Bench inspection b25fbb7fce846c280819644cab50819451e72f4b, Stock 4c69df90ea8633547ed569cc3fdbd00758d8c186. Exact 05269854 SBEC3 only; FCC historical evidence kept separately. Publication manifest at validation/coordination_2026-12-15/group07_primary_recovery/PUBLICATION_MANIFEST.json, commit 2befb07c573da21e1f722d167c49cc5637cfba9e. Local Python zipfile/hashlib: 9/9 archive SHA-256 against prior recorded hashes, 82/82 outer CRC, 70/70 manifest member digests (and FCC manifest sizes), 28/28 nested member identities with nested CRC PASS. Archive code not executed. Original path names in owner report omitted. No raw ROM rehash.

## TEMP05 — consumer-entry temporal consistency
Parsed 3063 rows directly from restored archive b2444ce763d5dd7484d853c51c3e9c1c0bec9c0cddccd07c088eaad7a4bdedca. Extend method of TEMP-CONSUMER-02 (6aef50cc8cd1531b636c0dd6f94cf924ea84e5a7), do not recount previous trajectories. All 720 IAC and 719 TCC entries match latest recorded BOOT or TEMP_PROCESS_OUT working ECT/IAT pair. Seven per consumer reference BOOT. All 64 changed pair publications visible at both consumer entries before next change (128/128); ECT only. Timing below is conditional model time using 16777216 Hz, not actual acquisition age or first read.

| Consumer | Changed-output first-entry delay min/median/max modeled ms | All post-process snapshot age min/median/max modeled ms |
|---|---|---|
| IAC | 8.755207 / 9.440839 / 9.971857 (64) | 8.755207 / 45.664310 / 94.118476 (713) |
| TCC | 10.881424 / 11.750698 / 12.438297 (64) | 10.881424 / 48.275173 / 96.318960 (712) |

Combined with existing TEMP02/04 documentary counts: 3481/3481 snapshot pairs, 314/314 changed-publication visibility checks across 157 changes, three historical trajectories. No additive native credit. Actual load and causal target response OPEN.

## TCC-MAIN-OBS-01 — original verdict preserved
Directly parsed restored archive 9dfb509b18dd9157aa3231b9084166e9602318c21ddfc52afedec03867bb1954, 1461 rows. 243 monitor pairs; 243/243 reference arithmetic matches per channel at previously documented coefficient25; 242/242 successive return-to-entry continuity per channel. Ratio word directions 91 increasing, 0 decreasing, 152 unchanged; all sampled ratio input codes255. TPS word directions140 increasing,68 decreasing,35 unchanged. These reproduce or refine historical observations, not new execution. Log confirms original phase-continuity assertion failure, summary BLOCKED_OR_FAIL. No revised overall PASS and no closure of downward ratio. IAC07 restored original log and summary likewise retain signed division halt and BLOCKED_OR_FAIL; no sufficient fault operand snapshot for attribution, no rerun or modification.

## FCC V9 — retrospective sequence-to-snapshot timing
Direct original 85bfa9672d7435d1be1307926cf2fbe201a043d3498f5fb39704f0af14b4cedd, results.json SHA-256 802529f2e3c368717c0e85cdf7e77ea364bcd69a55a0091d1b27fc5efa5dddc8. Source revision 677cfc6fd3cdcd6f2d5881db71835e096e718ab1 and Node v24.22.1 reported. Canonical suite README 52c2f9cf46493bb59d4b9c8eb248e560dc42dbe3 already records V5 ADC group arithmetic, abort classification and V9/V10 sensor snapshots; reuse, don't count as new. All 7758 completed sequences have duration128 model cycles, four unsigned bytes and no overlaps; all recorded observation clocks at or after completion and before/equal next start. 18 aborts as previously documented. New comparison pairs each sensor snapshot with nearest preceding recorded group observation by time only, not by channel or causal identity. All 624 have a preceding group; all 312 cross-variant ordinal sensor tuples (seven fields excluding cycle) identical.

| ROM | Group records | Group-to-observation lag range cycles | Most recent group observation to sensor snapshot min/median/max cycles |
|---|---:|---|---|
|5007033|3880|0..8|17 / 1297.5 / 3472|
|5269718|3878|0..9|48 / 1172 / 3481|

Both rows: ordinal7 raw MAP coordinate changes, ordinal8 processed MAP changes, 13 completed group observations between those snapshots; snapshot intervals22247 and22239 model cycles respectively. This confirms previously registered one-snapshot association and adds timestamp/record-count description only. No identification of the producing acquisition, no per-channel age or physical latency, no functional effect or cross-architecture equivalence inferred. S01 OPEN. FCC primary reanalysis availability blocker removed.

## Publication disposition
Exact nine binary destinations, SHA-256 and Git blobs registered in PUBLICATION_MANIFEST.json. Paths checked absent before publication. Assistant container git failed DNS; connector supports text writes but no local file reference for binary upload. Self-contained group07_publish.pyz contains originals and helper; dry-run verifies all nine archive hashes/blob IDs locally. Remote push not attempted by helper here. It uses a temporary shallow clone of the existing group07 Bench branch, stages only the nine paths, refuses different existing bytes, ordinary non-force push, fetch-back and SHA-256 verification. No main, other group, firmware, calibration, XDF, CI, hardware or emulator changes. Bench workflow manual-only at inspection; no dispatch. No new native execution; zero additive global coverage.
