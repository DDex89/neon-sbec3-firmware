# ADC09 — native command/read provenance intake

2026-12-17. **NATIVE_ADC_COMMAND_READ_OBSERVATION_PASS; INDEPENDENT_COMMAND_READ_PASS.** Exact historical SBEC3 05269854 offline model only. Conversion-completion lifecycle remains UNMODELED. Bench inspection bee5f77e0c9a9cd733113dc6a42d3fc7304ee874, Stock 94942f57e72fcac64f76f0207784da8e4a8bea3b.

## Original
07_ADC09_20261217_083119_278314.zip, 463489 bytes, SHA-256 869eda4a4100865a8284e10d7c42fac61f02c9285e58753e424649b69d846731, Git blob 182277962f9ffdcb9da7727a4c691fbbe3bc0915. Actual mounted archive opened with Python. CRC 7/7, SHA256SUMS 6/6, complete manifest, runner AST PASS, runner SHA-256 0989202cd5ee452be2736f11251cbdb18cdc84a2a3898c4676468dcf61294eff matches preflight and published runner blob 85bf13e75663162cc899052eddec54aa9dcbf5b5. Owner summary reports historical source c1c27611af370f5a1e6a0342215c2caac6e066d6, nine dependency pins, ROM SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38. Underlying ROM/dependency bytes not included; not independently rehashed in this intake. No archived executable run.

## Independent observation audit
Executed audit_adc09.py locally against original and prior VBAT06 archive. Reconstructed latest-command and selected-mux state from chronological event rows, verified command IDs and clocks, status constants and latest same-command ready-read association. Recomputed byte-address/channel/byte-layout mapping and nested query association. Compared channel-3 query sequence against legacy trace by clock, PC and value. All acquisition IDs, acquisition clocks and completion clocks remain null in all rows.

| Event | Before BOOT | Active | Total |
|---|---:|---:|---:|
| MUX_PORT_WRITE |18|5493|5511|
| ADC_COMMAND_WRITE |9|9404|9413|
| ADC_STATUS_READ |3|1934|1937|
| ADC_RESULT_READ |13|4526|4539|
| Total |43|21357|21400|

All 4539 result reads were meaningful right-justified low bytes; no other layouts observed in this native scenario. Channel-3 crosswalk 1357/1357. All 1937 status reads match pinned constant-return model (1646 high-byte 0x80, 291 low-byte 0xFF). No pre-command result reads. Of 9413 observed command writes (4806 value 0x30, 4607 value 0x20), 1843 have at least one associated observed result read; 7570 have none. Distribution among the 1843: 1155 with one read, 194 with two, 191 with three, one with seven and 302 with eight. These are latest-command associations, NOT conversion counts, lost samples or aborted sequences. No within-command/channel/mux variation observed in this profile; this does not establish a latched conversion model.

| Channel | With prior same-command ready read | Without | Total |
|---|---:|---:|---:|
|0|303|191|494|
|1|592|96|688|
|2|497|101|598|
|3|1356|1|1357|
|4|397|1|398|
|5|397|1|398|
|6|302|1|303|
|7|302|1|303|
|Total|4146|393|4539|

393 reads lack an observed prior high-byte ready status in the same command group, including seven preboot and 386 active. This is NOT evidence of an early result read: the model returns constant status and evaluates values at read time, with no independent completion event. Command-write to result-read difference min/median/max 24/164/24572 model clocks; no conversion latency or physical timing inferred.

## Reproducibility and scope
Both trace.csv and vbat06_observations.json are byte-identical to prior VBAT06 archive. Owner summary run_ok=true, one completed native observation, zero CAM errors/division overflows; old 1053 PIT and 302 deadtime observations not counted again. One repeated scenario with additional observability, zero new unique scenario definitions, zero reviewer native runs, zero additive global coverage. Original ADC09 observer host preflight is unchanged.
Reproduce:
python audit_adc09.py originals/07_ADC09_20261217_083119_278314.zip --prior originals/07_VBAT06_20261216_085052_929619.zip
Independent output: ADC09_AUDIT_RESULT.json.

Close selected historical command/status/result-read observation. True conversion identity, independent completion clock, latched result and physical timing stay open under issue #16. No inference that constant-status fixture qualifies actual ADC peripheral. No firmware, calibration, core, CI, hardware, other branches or registry modifications. Preserve fixed historical audit scope.
