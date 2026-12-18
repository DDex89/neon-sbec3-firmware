# Group 03 — ROM-PROFILE-10 natural ADC cadence and producer lifetime

2026-12-18. Prior group HEAD `2a91347d531844c73ca6e797edc025ae0565b01b`.
Prerequisite: ROM-PROFILE-09 first natural MainLoop and separate controlled selector matrix.

16 consecutive first-after-reset MainLoop passes per fresh exact-ROM session under unchanged fixture sensor defaults, no crank/cam edges, no host RAM counter edits or marker input overrides. Observe each entry-to-entry boundary in the CPU16 model. Each exact ROM naturally traverses index 0–7 twice: selectors 4, 6, 3, 5, 7, skip, skip, skip. Two repeated full sweeps cover every own mux (channel, selector, RAM destination) combination. Traced vs untraced state hashes agree at EVERY boundary; the three supported legacy paths also agree in architecture, raw ADC stores, complete instruction/bus trace digests, and ReportFault call offsets.

| ROM | Candidate steps / 16 passes | Model clocks | Checks |
|---|---:|---:|---:|
| 04887050 | 401,764 | 3,172,092 | 237/237 |
| 04887051 | 402,038 | 3,172,076 | 234/234 |
| 05293013AC | 400,753 | 3,164,158 | 237/237 |
| 05293014AC | 400,479 | 3,164,150 | 234/234 |
| 05269854 | 402,237 | 3,171,514 | 237/237 |

**1179/1179 PASS**, 5 distinct cases, 13 fresh sessions, 208 completed MainLoop passes (80 candidate traced, 80 candidate untraced, 48 legacy traced). One exploratory 16-pass run excluded. No double count of case/loop/repeated-run checks as historical native coverage.

## Observed producer/read lifetime

Track each byte by last actual observed ADC store; any observed later RAM write invalidates it, even if value is unchanged. Record address-level reads during and across passes, ignoring the ADC scan itself. No taint analysis or guarantee about uninstrumented direct access. Per ROM: 180 ADC producer stores, 82 reads attributable to live ADC stores, 8 from previous pass, 52 reads at watched offsets without currently observed live producer, no read value mismatches. Only 3 of 10 mux pairs show a live-producer read in this limited path, not evidence that the other seven have no consumers.

| Mux channel / selector | Family A offsets / read instruction PCs | Family B offsets / read instruction PCs | Reads per ROM |
|---|---|---|---:|
| 1 / 4 | $0316: $11FDE, $1201C | $032D: $11EFC, $11F3A | 4 |
| 2 / 4 | $0312: $11166 | $0329: $11066 | 2 |
| 1 / 6 | $0314: $110B6 | $032B: $10FB6 | 2 |

Family A here denotes 04887050, 04887051, 05269854; family B 05293013AC, 05293014AC. These 8 mux reads per ROM are cross-pass.

Raw channel 1/selector 4 candidate: own exact instructions read the unresolved raw byte, invoke the Lookup2D path ($0E400 or $0E500), subtract and conditionally store the adjacent processed RAM byte ($0315/$032C). The A source names BatteryTempInputs / BatteryTemp; B source labels the routine Sub_11EFC but names BatteryTemp as its processed RAM variable. 854 retains the raw processed offset. Both siblings have exact same decoded instruction witnesses for their family. This supports a **battery-temperature processing path candidate**, not a verified sensor/pin or calibration. Keep raw loader mapping unchanged. Pass this evidence to Group 07 for semantic review; seven mux pairs remain unobserved in this bounded path.

- [GROUP03_PROFILE_ADC_CADENCE_20261218_112546_057743Z.zip](originals/GROUP03_PROFILE_ADC_CADENCE_20261218_112546_057743Z.zip)
- [ROM-PROFILE-10-natural-adc-cadence-2026-12-18.json](ROM-PROFILE-10-natural-adc-cadence-2026-12-18.json)
- Replay: `python tools/qualification/run_group03_profile_adc_cadence.py --rom-dir PATH --out PATH` or `--owner-search`.

No full runtime, independent hardware timing, actuator, sensor semantic or DTC latching qualification. Historical reconciled 417 unchanged. Next: bounded changed-condition exact-stock paths to reach the seven unobserved mux consumers, distinguish model input semantics from physical sensor behavior, and separately qualify own FaultTable consumer behavior.
