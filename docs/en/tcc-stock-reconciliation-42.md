# TCC-42 / MAIN-74 — TPS publication to consumer temporal crosswalk
2026-12-14. **EXISTING TRACE REANALYSIS PASS for selected TPS return-to-TCC snapshot consistency and monitor-state response.** Baseline HOLD_ONLY. Actual learning, retention, instruction-level consumer attribution and causal effect of learned baseline on TCC remain OPEN.

Group07 only. Inspection HEAD 18b4090ce0f54fe8268aff08aa78a1a59d0bf8d8; Bench group07 HEAD 00807cf914f52578f475a28146ef451b266a9792. Reopened TCC36/37/39/40/41 reports; prior startup, hold and logical composition evidence retained without recount. No new execution.

## Primary evidence
Direct local inert Python zipfile/csv review of 07_TCC41_20261213_035033_334092.zip. Independently recomputed archive SHA-256 81f758b5e3991466a17913118be0dcff7a2b3c069027b8e61fa26d9ee6bd495c; CRC PASS, 9/9 declared member SHA-256 matches. 4528 CSV rows. Exact original report docs/en/tcc-stock-reconciliation-41.md blob f7c244b8161b1cf1432f62292b5bc5f21e427c34. Owner-reported ROM 05269854 SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38; source c1c27611af370f5a1e6a0342215c2caac6e066d6, fixture 095e72114092887429cb8c0abbbee068cd15514f, WSL2 Python 3.14.4, exit0. Underlying ROM and dependency bytes absent, not independently rehashed. No archived code executed. Existing hot stationary profile: 800 rpm, MAP77, ECT90 C/IAT25 C, 6 modeled seconds, TPS40/45/35/40.

## Newly derived time-aligned comparisons
For each TCC control or monitor entry/return, select the latest preceding TPS_OUT in CSV order. Compare raw TPS, working TPS, baseline and relative TPS as a four-field tuple. All 1508 snapshots have a preceding TPS_OUT; no tuple mismatch. Report age from sampled TPS_OUT, not raw acquisition time or first actual read.

| Snapshot event | Compared | Age min/median/max modeled ms |
|---|---:|---|
|CONTROL_IN|502/502|1.212478 / 2.777874 / 3.687739|
|CONTROL_OUT|502/502|1.221657 / 2.787530 / 3.696918|
|MONITOR_IN|252/252|1.359224 / 2.968013 / 3.775358|
|MONITOR_OUT|252/252|1.421213 / 3.034234 / 3.838539|

For each of three postinitial INPUT events, locate the first TPS_OUT with the new relative code and the first respective new-code TCC entry. Model clock 16777216 Hz.

| Requested TPS transition | Relative transition | INPUT to TPS_OUT ms | TPS_OUT to CONTROL_IN ms | TPS_OUT to MONITOR_IN ms |
|---|---|---:|---:|---:|
|40 to45|37 to42|5.166531|3.621578|14.824629|
|45 to35|42 to32|0.540018|2.893806|3.044963|
|35 to40|32 to37|7.865191|2.792597|2.951622|

These are observed sampled handoff delays only. Neither query age nor first instruction reading a field is established. A monitor event can occur after additional same-code TPS returns; the transition delay above uses the first new-code TPS_OUT, not necessarily the immediately preceding return. No exact scheduling bound implied.

## Monitor field response
Pair 502 CONTROL_IN/OUT and 252 MONITOR_IN/OUT by ordinal. All pairs have nonnegative duration. The sampled filtered_tps word changes across 0/502 control pairs and 229/252 monitor pairs. Last monitor return of each stage:

| Relative code | Last observed filtered_tps word | Relative times256 (comparison only) | Monitor pairs with word change / total |
|---:|---:|---:|---:|
|37|9464|9472|64/64|
|42|10752|10752|53/62|
|32|8192|8192|59/63|
|37|9472|9472|53/63|

Final three stage endpoints agree with the arithmetic comparison; the initial stage endpoint differs by eight word units. This is an empirical association, not a confirmed fixed-point encoding, actual filter recurrence, exact writer attribution or proof of every intermediate change. Across all 1508 control/monitor boundary snapshots command_on=0, command=231 and delay=0. No command changes across any paired boundaries. The stationary holding profile supports a changing digital monitor field without an observed change of logical TCC command; it does not prove a changed learned baseline or physical actuator behavior.

## Disposition and owner handoff
TCC-42 result ID: existing trace temporal association only; reuse one owner trajectory, 1508 tuple comparisons and 754 paired observations, not unique scenarios. Zero new native trajectories, zero additive global coverage. Prior TCC40 logical composition includes baseline3 throughout; do not join separate trajectories into an invented changed-baseline episode. Continue only with an independently justified ordinary offline observation; do not repeat this stationary holding profile. For retention, the required group03 dependency is a shared ordinary restart lifecycle fixture with documented state provenance and an observed learned value; no modification to group03 work here. Active learning and causal TCC integration OPEN, physical DEFERRED, FCC V9 original archive still missing per sensor handoff. No firmware, calibration, XDF, emulator, CI, hardware or shared registry changes. Group01 can integrate this report; no confirmation of receipt claimed.
