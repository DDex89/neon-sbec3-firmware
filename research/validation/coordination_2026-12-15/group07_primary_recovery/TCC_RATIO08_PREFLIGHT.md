# TCC RATIO08 — selected blend/store observation preflight

2026-12-16. **STATIC SOURCE + HOST_OBSERVER_SELF_TEST_PASS (10/10); native downward ratio observation OPEN.** Exact 05269854 only, offline model. Bench base 77b5acaff3f618497fe1a4c0da5f2eb89e0560d8; Stock runner commit fd1ee655d84f85c14bc67a310a34e16837efede5, tools/qualification/run_07_tcc_ratio08.py, blob 5d62916e497d039b68a9cef733faa318e6c80293, SHA-256 9fc537e075d38ceb117e938ca86f724741d0144a3958ac7b1d3b9277f6227b16.

## Existing evidence and distinct new observation
Reopened GROUP07_TCC_COMPOSITION_SENSOR_AUDIT_2026-12-15.md blob 03749e275b18e73cc45fc70bb263a803590aec48, TCC45 blob de9c104d62e6ec61e1c7049b57fcab20170e0a81 and original composition runner 28eb80d7b71f852d3c296a94da3d60040d764e38. Existing integrated original has decreasing sampled ratio input (15 distinct monitor input codes, 255 to 13) but omits filtered words. These historical results are cited rather than newly extracted in this cycle.

Actual local Python reanalysis of the three mounted historical stationary TCC archives: read ZIPs, CRC PASS; paired monitor boundary rows and recalculated both outputs using old + sign(target-old)*ceil(abs(target-old)*k/256), k=25, target=256*input. 
| Profile | Selected output comparisons | Ratio rising / falling / hold |
|---|---:|---|
| OBS01 |486/486|91/0/152|
| TCC38 |628/628|91/0/223|
| TCC41 |504/504|91/0/161|
| Total |1618/1618|273/0/536|

These are reused historical comparisons, not new test cases. OBS01 original failed verdict retained. No archived program executed.

## Source distinction
Exact historical bank1 d52ae25c07425b84b3b70d4dba4e6aa60cfc4d26 lines 9620–9760. Fetched 131072-byte original ROM via recore-sbec3 pinned revision 93e9658ba48077c5a859d703110e9eca15de09ad, blob e61e8c99813e95d2cfb4c8327c58bb2922fd01d0 and decoder table 7cc7427ae08bd042e4ec007aab8f3458257d5742. Independently decoded selected instructions from 0x168A8 through 0x168F2; both coefficient bytes 25 verified. No fresh full-image SHA-256 computation in connector; runner checks exact digest and nine dependency pins before execution.

| Channel | Actual selected Blend16 call | Immediate store | Word offset |
|---|---|---|---|
|Relative TPS|168C0|168C6|0294|
|Ratio|168DC|168E2|0290|

Source also contains a subsequent conditional ratio-word store at 16956. Thus comparing only monitor entry/exit against the blend recurrence can falsely attribute a later write to the blend. Runner separately captures actual call operands, pre-store result, immediate memory result, later selected ratio-word store, and monitor return state. No inference of full writer census. The observer preserves incomplete captures and separates incomparable operands from matching arithmetic. A full run without actual downward ratio stores is NATIVE_OBSERVATION_NO_DOWNWARD_COVERAGE, not downward PASS. Strict halt retained.

## Execution plan and validation
Reuse the historical combined offline profile, including its existing test-only VSS and P/N input overlays, hot thermistor profile, 800 RPM and 9 modeled seconds. Reimplement the historical profile input delivery with the same schedule; not a claim of byte-identical trajectory until a new archive is compared. No new physical stimuli, no diagnostic suppression, no internal state seed, no stock firmware or core change. Check all 780 historical planned capture events, interrupt entries and returns, no overrun, unchanged original image and fixture error counters. New qualification gate concerns blend/store observations only, not the earlier full logical-control oracle. No road or transmission qualification.

Actual local Python syntax compilation PASS; --self-test 10/10 PASS including arithmetic, downward store, later overwrite separation, deliberate mismatch and incomplete capture. Test JSON blob e25d2c7ab374c61ddc4155c2fce111cfc0152413, SHA-256 22812b29ab83ac19f6dc4444e99bb522eb677d84e1956ff66eac2db6a735c8f2. No CPU steps. DNS lookup github.com returned no address; local full pinned model checkout not available in this execution. No new native execution or model-hook verification claimed. Standalone launcher reused from successful MAPTPS07 and VBAT06, with automatic original-ROM and pinned-source resolution, temporary workspace and output ZIP on Desktop. This new runner has not been executed on the owner host. Result archive 07_TCC_RATIO08_*.zip contains trace, actual operands/store records, summary, log, runner, and manifest.

Group05 HEAD ad7a310def5a13c21ea71eee2012b7a4af1c1e49; issue #14 open with zero comments at inspection; no incident resolution inferred. Group02 HEAD 7814127d1dbffc6063c9f8e132f9a1f0ec908b45 observed; no functional status transferred. Prior MAPTPS07 and VBAT06 results preserved. Fixed historical audit scope retained. Zero new native executions, zero additive global coverage, no firmware, calibration, emulator core, hardware, CI, XDF, other branches or registry changes.
