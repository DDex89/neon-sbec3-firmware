# TCC-41 / MAIN-74 — hot stationary TPS routine observation (2026-12-13)

**NATIVE_OBSERVATION_PASS, baseline HOLD_ONLY.** One new owner model trajectory. Active learning, retention and causal effect of changed learned baseline on TCC remain OPEN. Group07 only.

Inspection HEAD and runner publication 16af2c55cf52b62123df822a0c63241cc561776a. Original owner ZIP 07_TCC41_20261213_035033_334092.zip, 98562 bytes, SHA-256 81f758b5e3991466a17913118be0dcff7a2b3c069027b8e61fa26d9ee6bd495c. Direct local read-only verification: outer CRC 10/10; declared SHA-256 9/9; nested native CRC 4/4; inner/outer members identical 4/4; AST parse 2/2; summary equals launcher native_summary. No archived code executed. Runner independently computed Git blob 2a57f0886b90226d803502680e280a85f372add7, matches published runner. Runner SHA-256 33e8187eb08f26c5ed79a93ff62ba4bbc91ff621adf2a1cf44ab40552bc749ac; original_native.zip 20f47498a4465bb91a1de115aa428244d08a130519f5378568bd57bde810271d; trace.csv fdb6432941d9694864d4735991c6b4e0052aed7d56e08b095eac84c916073c4a; summary.json c0051751656022869fc4fa03ef2dd54f4e3e0558252861f42cdee340d548425d; full.log b08d9dc557fe346c17aa49ad683845e9015da8ba1e5ebe337f258c171b7a94e3.

Owner WSL2 Python 3.14.4, exit 0, 213 s wall time. Source c1c27611af370f5a1e6a0342215c2caac6e066d6; all nine pinned source files reported PASS. Fixture blob 095e72114092887429cb8c0abbbee068cd15514f. ROM 05269854 owner SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38. No raw ROM or dependency bytes in archive, no independent reviewer rehash. Model input 90 C coolant, 25 C air, 800 rpm, MAP77. Approximate modeled duration 6 seconds. No reported CAM errors or division overflow.

## Independent CSV analysis

4528 records, 4527 distinct clocks, nondecreasing order. Event histogram matches summary. Exactly 502 complete six-event TPS sequences (TPS_IN, GATE_A, GATE_B, GATE_C, RELATIVE_IN, TPS_OUT), no incomplete calls. 502 CONTROL_IN/OUT and 252 MONITOR_IN/OUT each. All 4526 rows starting at BOOT have baseline 3. One preboot change 0->3 at modeled clock 171850, reported instruction PC 53022 (0xCF1E), consistent with previously reviewed bank0 startup store. No postboot changes. At 502/502 TPS_OUT and 502/502 CONTROL_OUT the relative arithmetic agrees with max(0,working-baseline). Three intermediate observations at each sampled gate precede updated relative publication; they must not be treated as final output failures.

| Stage | Requested TPS | Control returns | Raw=working=request | Relative arithmetic | Final baseline |
|---|---:|---:|---:|---:|---:|
|0|40|126|126|126|3|
|1|45|125|125|125|3|
|2|35|126|126|126|3|
|3|40|125|125|125|3|

All four final stage records equal the summary; 40/40 designated settled control samples agree. All control returns show speed 0, coolant219, MAP95, logical Release. Entry-to-return span 642..10008 modeled clocks, inclusive of intervening execution; no physical latency claim.

## Learning boundary

At all 502 GATE_A observations the throttle flag byte is 0x90 and working TPS is above baseline. At GATE_C all 502 observations have the separate switch-state byte zero. These observations directly support non-admission in the sampled profile for the reviewed respective branches. GATE_B is a common-path observation, not proof of reaching an actual baseline writer. No complete branch-by-branch admission or physical flag semantics established. Countdown at GATE_A is 3 once and 8 in the remaining 501; GATE_C is 8 throughout. No new active learning result. Do not count gate observations as independently executed cases.

## Disposition

Accept one new scoped owner observation trajectory; zero reviewer native runs and zero additive global independent credit. No repeat of the holding profiles. Keep the active learning and retention tasks open pending a distinct justified fixture; meanwhile progress independently on IAC cadence using existing owner trace data. No firmware, calibration, diagnostic, common emulator, CI, other group or central registry modifications. Group01 owns central integration. Original archive remains with owner; this publication is the documentary intake, not binary archive publication.
