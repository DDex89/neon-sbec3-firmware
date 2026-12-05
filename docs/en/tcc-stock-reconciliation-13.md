# TCC-13 — VSS/TPS nominal engineering-unit evidence

Date: 2026-12-06. Scope: documentary and mathematical unit reconciliation only; no ECU execution, physical stimulus or executable changes. Predecessor TCC-12 (776338796987929c3844120ba583fff6eb3f076b); shared JSON registry preflight blob 9e0cb6034f31767aa08a3b1ee180ffa9d6e45ffa.

## Speed evidence

FCC src/code/28_speedometer_cruise.asm blob 14731bde8bbab2411d1f191f56fd96399d04348d documents VehicleSpeedScaled as 0.5 mph per count. SBEC3 docs/en/main73-adaptation-admission-cadence.md blob 03264eb75ab37c29546219c5023cfaa8405cd7e3 documents a previously reviewed 05269854 diagnostic speed conversion, and distinguishes fine and coarse speed representations. Reuse that static evidence; no fresh dispatch or producer execution. A nominal half-mile-per-hour count converts to 0.804672 km/h; the documented diagnostic coefficient 206/256 is 0.8046875. Relative coefficient difference 0.0019262507 percent.

A new abstract arithmetic comparison in JavaScript evaluated 256 byte-domain inputs against the rounded nominal half-mph conversion. Two integer outputs differ from rounding the exact unit conversion, maximum absolute deviation from unrounded nominal physical value 0.502976 km/h. This is quantization and coefficient arithmetic only, not measured speed accuracy. Prior MAIN73 tests of the diagnostic rounding implementation are not recounted as new processor tests. FCC nominal unit documented; 05269854 nominal consistency supported, other SBEC3 variants and physical frequency-to-speed calibration remain OPEN.

## Throttle and bench evidence

Read three SBEC3 table annotation inventories: reference 179f3493bf8f072202dd643801e3a48b96e26519, C 023fe2948f896090c0321d364e2c4b8c3ceb045a, AH c3e74150917ee2ead80bad86dafac539ca3518b5. All 12 named TCC table annotations specify raw/raw axes. These are metadata observations, not independent physical calibration. Distinguish measured TPS voltage, ADC code, processed throttle relative to learned closed position, and mechanical angle or percentage. No percent or angle mapping assigned.

ECU-Test-Bench hardware/REFERENCE_CIRCUITS.md blob 5ddd7c1e471b99c83d04fea12a7f96caa95393fa documents a 5-kohm manual potentiometer and two 560-ohm end-stop resistors. Ideal unloaded divider at 5 V reference: endpoints 0.4575163399 and 4.5424836601 V. Hardware/README.md blob 7f85a1163decc08589f77deab5c26b70d73342e3 agrees to rounded precision. No measurement of actual hardware, loading, reference or component tolerances. Do not reinterpret internal TPS counts as mechanical angle. Bench architecture distinguishes generated VSS Hz from physical speed; no profile changes.

## Disposition

CLOSED for documented nominal FCC scale, arithmetic consistency comparison and raw-unit annotation inventory. Overall TCC-13 PARTIAL: physical VSS calibration, other SBEC3 variant unit confirmation, TPS physical mapping and original 05269854 direct verification remain OPEN. Earlier table and runtime totals unchanged. No firmware, calibration, XDF, CI, hardware, profile or emulator changes.
