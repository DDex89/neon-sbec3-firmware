# TCC-38 / MAIN-74 — ordinary stationary TPS observation (2026-12-13)

**Scoped NATIVE_OBSERVATION_PASS; baseline HOLD_ONLY. Active learning, retention and moving TCC causality remain OPEN.** Group 07 only. Inspection HEAD and runner publication 8ec1b5370b1538a5137cbf4d098c9c664af773b1. Fixture source c1c27611af370f5a1e6a0342215c2caac6e066d6; fixture blob 095e72114092887429cb8c0abbbee068cd15514f. Owner WSL2 Python 3.14.4. ROM 05269854, 131072 bytes, owner-rehashed SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38. Nine dependency pins verified in owner log. ROM and dependency bytes not in submitted archive, no independent reviewer rehash.

Original owner ZIP 07_TCC38_20261213_031706_295192.zip, 58448 bytes, SHA-256 d419e1e8af996c68dcbc1f374b61cfb7ce583c887a1433f844137544ea223a36. Direct read-only archive review: outer CRC 10/10, declared SHA-256 9/9, nested original native ZIP CRC 4/4, inner/outer copies equal 4/4. Python AST parse 2/2, no archived code executed. Runner Git blob independently recomputed as 170304eb6d644a343ce273279075a010b915efe2, matching publication. Runner SHA-256 ad4f383b667cff645914a58d99d8c260dff4574f35671e34a3d7d09a125efefd. Native ZIP fe7032463383dfc0182635fded45c05b6575ec6d8703e282c953e56ab7a14445; trace.csv d617a7ceb997d805ae1a11fc8ec0d69e3fdc2d9893cc9d16cf6600099286e670; summary.json 00df33a60fd220da9de5915bb816bf02c35cbafb0de1a085cc6ceaa2ff1372c9; full.log d27eb636a32684ffc005bed7ed602ac679648dd8cd7a6cc72ed8ff25b5b17863. Launcher exit 0, elapsed 267 s wall time; model duration 7.5 s after boot, supplied 800 RPM. No reported CAM errors or division overflows.

## Independent CSV reconciliation

1909 rows, 1907 distinct clocks, nondecreasing timestamps, event histogram exactly matches summary. 627 CONTROL_IN/OUT each, 314 MONITOR_IN/OUT each, 19 TPS_STATE_CHANGE, five INPUT, one each PREBOOT/BOOT/END. All five last control records exactly match summary. Initial sampled baseline 0 -> 3 at clock 91474, before BOOT at clock 271032. All 1901 records from BOOT onward show baseline 3. Zero postboot changes observed.

|Stage|Requested TPS|Control returns|Raw=working=request|Relative arithmetic matches|Settled raw/working/baseline/relative|
|---|---:|---:|---:|---:|---|
|0|40|126|126|126|40/40/3/37|
|1|55|125|125|125|55/55/3/52|
|2|30|126|125|126|30/30/3/27|
|3|20|125|125|125|20/20/3/17|
|4|40|125|125|125|40/40/3/37|

Total raw/working/request match 626/627; single transient stage 2 at clock 50650732 has previous raw and working 55, relative 52, newly requested input 30. It precedes observed raw transition, not a steady failure. Relative=max(0,working-baseline) matches 627/627 CONTROL_OUT; all 50 designated settled control samples satisfy both tests. All 627 control returns: processed MAP 95, speed zero, coolant 154, drive flags 0, throttle flags 144, command_on 0, delay zero. All 314 monitor returns: timer/failure/stability counters zero. Filtered TPS changes across input stages, but this stationary result establishes observation not causal moving TCC activation.

Four postboot raw->working observed intervals 191.689,199.080,197.649,197.411 modeled us; corresponding working->relative 18.001,17.405,17.405,17.405 modeled us. Not physical ADC or actuator latency. Instruction-boundary samples may include intermediate states; control return arithmetic must not be imposed on every intermediate sample. This expands stationary evidence to two lower supplied codes 30 and 20, with no active learning observed. Existing TCC-36/37 baseline observations reused without recount. No proof of full zero-floor behavior, learning admission or retained learned value. No direct calls, RAM seeds, VSS stimulus or hardware output.

One new owner observation trajectory; zero reviewer native execution and zero additive global independent credit. Next group07 gate: determine ordinary learning-admission observability from existing source/fixture before another run; do not repeat the stationary hold trajectory. Request lifecycle fixture from group03 only when a learned state is actually observed. Group01 owns shared register. No other group files, firmware, calibration, emulator, CI or shared registry edits.
