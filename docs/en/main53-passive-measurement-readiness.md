# MAIN-53 — passive measurement evidence readiness review

2026-12-05. Read-only cross-repository and library evidence review. SBEC3 reference revision 84fcd2d82da534074434a017ecd61e0ae2bb8e39. ECU-Test-Bench main tree returned untruncated; reviewed studio/README.md blob 98de246f93dfa32ebe72532d8db96d97531a81ca, validation/README.md blob b5af5f404b4e605ee41566a444b92d96f4c24556, and studio/Studio/Capture.cs blob 9783f87d4a3b1407ea26afb606e34798a3248114. Targeted Library search returned project handoff documentation but no verified physical pressure capture in the reviewed results. Not an exhaustive search of all archives or files.

## Evidence separation

| Evidence | Current disposition |
|---|---|
| Nominal firmware arithmetic | Prior MAIN-46/47/49/51/52 reported regression evidence |
| Generic observation provenance | MAIN-48 synthetic reference only |
| Bench telemetry | Studio documentation specifies approximately 4 Hz snapshots and CSV of firmware-provided rows |
| Bench analog validity | Software validity handling documented; physical ADC accuracy and calibration remain pending |
| ECU internal observation identity | Not established by external bench ADC telemetry |
| Physical timing | No verified reference traces recorded in the reviewed validation index |

At approximately 4 Hz, nominal snapshot spacing is 250 ms, not a bound on acquisition age or an ECU sampling period. Equal adjacent numerical values cannot establish source observation identity. CSV reception, bench ADC observation, ECU-reported observation and actual physical reference measurement are separate evidence classes; do not relabel one as another. The bench README explicitly notes that older captures cannot retrospectively establish ADC freshness. The validation index records ADS1115 discovery/ACK, not conversion accuracy. Keep any independently available timestamps, channel identity, units, clock identity, validity, hardware revision, and calibration provenance together with unmodified raw records. Missing metadata remains unknown; no fabricated values or inferred sample generations. No requirement to modify firmware or collect internal execution traces is introduced by this review.

## Disposition

Physical qualification remains TODO. The currently available documented bench telemetry cannot alone close the MAIN measurement-age claim. No actual new bench data, ECU I/O, CPU16 execution, Git CLI/DNS diagnostic, calibration, or hardware test performed in this pass. The previously reported aggregate 1057600 replay/replacement calls is unchanged; not independently re-executed here. MAIN-53/B03/B04/S01 OPEN. No stock firmware, ASM, FLASH, XDF, calibration, emulator, CI or hardware changes. No changes to ECU-Test-Bench repository.
