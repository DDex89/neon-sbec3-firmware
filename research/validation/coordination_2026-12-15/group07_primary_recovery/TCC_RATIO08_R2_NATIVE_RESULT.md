# TCC RATIO08 R2 — direct operand/store observation accepted

2026-12-17. **NATIVE_TCC_RATIO_DOWNWARD_OBSERVATION_PASS; INDEPENDENT_R2_OPERAND_STORE_PASS.** Group07, exact historical 05269854 offline model. Bench base bb5da37e10b487c9e05d1e1a70334be34ea20712; Stock runner at 1052c248f42202096e8395594b33ba6a264615ae. Supersedes the pending R2 gate, not the original R1 verdict.

## Primary evidence
Original 07_TCC_RATIO08_R2_20261217_080859_305139.zip, 70520 bytes, SHA-256 87829338fbfb564d04f7b11acc2eda795b75d63aa05ab82f59d9222b1a0680fd, Git blob c667cf7c425a95d8ba1646472fcc97a091496a83. Actual uploaded archive opened locally with Python: CRC 6/6, complete manifest SHA-256 5/5, runner AST parse PASS. Runner blob 12dbca4818ba523846b9988b8502de180411b3c5 matches published Stock runner; runner SHA-256 27c1ae73371a28cc7a9965bd3bc45188130e2defb66332f35d547495d5e0ed86. Observation JSON SHA-256 34d7567e189782d6572eaf40f8b83e92c6b3603455280ef4deb43003e0701b07, trace SHA-256 44a8c8d8d4e0735dc9d249e323df800eefb625772a25daf08078b7ea9aadbfb8. Owner Windows 10 Python 3.14.3; log reports all nine source pins and original ROM SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38 PASS. ROM/source payloads not included in archive, no fresh independent hash of those payloads. Private original log retains temporary local path. No archived code executed by reviewer.

## Independent result
Executed audit_ratio08_r2.py locally against both original archives. 2266 trace rows, chronological clocks, exact event histogram; BOOT/END, 753 control entry/exit counts, 377 complete monitor pairs. Owner run_ok=true, 780/780 captures, IC3 entries and vector returns, no reported overruns, zero CAM errors or division overflows.

All 754 records: pre-push D equals old memory and old-at-store; pre-push E equals target (256*input); actual call D follows A/D alias pattern after coefficient load (25); selected push identity and order verified; pre-store D, stored word and monitor return agree with independently recomputed recurrence W+sign(T-W)*ceil(abs(T-W)*25/256). Original comparable and match flags also agree. No incomplete capture or later ratio store observed.
| Channel | Up | Down | Hold | Total | Consecutive word continuity |
|---|---:|---:|---:|---:|---:|
| Ratio |85|98|194|377|376/376|
| Relative TPS |146|42|189|377|376/376|
First downward ratio store: clock34283438, stage1, old65274, target53248, coefficient25, stored64099. All 98 downward ratio stores stage1. Fifteen distinct ratio input bytes (13..255, not exhaustive); TPS inputs 37 and82.

## Observer noninterference and accounting
R2 trace.csv is byte-identical to R1. All 377 monitor-pair objects equal; all 754 common blend records equal across 15 selected fields (11310 scalar comparisons). This confirms reproducibility of recorded trajectory and store observations, not all hidden machine state. R2 records actual pre-push D/E, not direct reads of stack memory. R1 BLOCKED_OR_FAIL preserved, its retrospective store PASS remains valid. One new completed owner native execution, zero new scenario definitions, zero reviewer native executions, no additive global coverage. Do not add repeated 754 observations as independent coverage.

Reproduce from this directory:
python audit_ratio08_r2.py originals/07_TCC_RATIO08_R2_20261217_080859_305139.zip --prior originals/07_TCC_RATIO08_20261217_075151_799730.zip

Close selected downward ratio direct operand/store observation. No claim of physical transmission operation, full-domain Blend16, later conditional store coverage, true acquisition identity, TPS learning/retention or IAC fault closure. Physical DEFERRED. No firmware, calibration, common emulator, CI, hardware, XDF, other-group branch or registry edits.
