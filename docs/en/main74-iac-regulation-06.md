# MAIN-74 / IAC-REGULATION-06 — RPM error and target visibility
2026-12-15. **RETROSPECTIVE RPM ERROR ARITHMETIC PASS; active closed-loop regulation OPEN.** Group07 only. Inspection base 6a9127dcb9429febe80ce83c97e319ee7465a588. Reopened REGULATION03/05 reports. No new emulator execution.

## Primary archive identity
Local Python zipfile/csv/hashlib analysis of owner REGULATION04 (07_IAC_REGULATION04_20261213_082615_890746.zip), independently recomputed archive SHA-256 19381ae0dbaa7e7b0f806307b641cc34c4367c9cb1e96e1161900ba91c8dd9b2 and trace.csv SHA-256 4f0ab889d0531a49ffbd96cb4095c24e4738220c8d6115eb5f9a65d49b2a1154; 3803 records. Reopened REGULATION02 07_IAC_REGULATION02_20261213_081016_194025.zip (846 records, previously registered SHA-256 b3afc3799df24216f28d5a70437b2890ca358a6f59720b2e8e3aa06cdde94214). Both ZIP CRC checks and all 20/20 manifest SHA-256 comparisons pass; complete manifest member coverage and nondecreasing clocks verified. No archived executable run. Owner source c1c27611af370f5a1e6a0342215c2caac6e066d6, fixture 095e72114092887429cb8c0abbbee068cd15514f, WSL2 Python3.14.4, exact ROM 05269854 SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38 per prior intake. ROM identity independently verified in TCC45, not rehashed this cycle. Source arithmetic interpretation reused from REGULATION03, not a fresh instruction-level proof.

## Ordered observations
511 complete manager intervals: 504 contain one RPM routine entry followed by one MAP routine entry, seven contain neither. No selected adjustment entries. All 504 pairs agree with the existing selected arithmetic reference (segment code minus ordinary reference) modulo 65536. Only two distinct operand combinations are observed, both already present in REGULATION02.

| Segment code | Reference code | Observed error word | Signed code difference | Count |
|---:|---:|---:|---:|---:|
|0|7552|57984|-7552|255|
|6103|7552|64087|-1449|249|

The sampled error differs between RPM and MAP entry in 161/504 intervals, and stays unchanged in 343. All 504 error words at MAP entry equal the corresponding manager return. Target is unchanged between RPM entry, MAP entry and manager return in all 504 intervals. These are boundary comparisons, not proof of every intermediate write or physical RPM conversion.

| Requested MAP | Paired intervals | Arithmetic matches | Error changed | Sampled MAP candidate range | Sampled IAC target range |
|---:|---:|---:|---:|---:|---:|
|77 initial|228|228|73|60–85|131–150|
|55|92|92|29|79–88|150|
|95|92|92|30|83–90|150|
|77 return|92|92|29|84–90|150|

The MAP candidate changes across 170 of 503 consecutive MAP-entry intervals, including 91 within the three later stages (32+30+29). Its adjusted candidate is 50 in every later-stage MAP entry. These labels remain candidate representations, not qualified physical quantities. Fixed supplied RPM and TPS profile, not an engine plant model. In all 276 later-stage paired intervals the sampled IAC target remains150, despite observed changes in error and MAP candidate. This establishes an observation boundary and does not establish the regulator's full admission conditions, causality or a defect.

## Overlap and disposition
All 188 RPM/MAP entry rows of REGULATION02 match the corresponding REGULATION04 prefix across 37 common fields excluding sequence ID. Thus 94 pairs repeat REGULATION03 observations. The other 410 pairs are new retrospective checks of the existing REGULATION04 trace, not independent native cases or distinct new operand combinations. Reuse prior 793 digital driver pairs without recounting. Zero new CPU execution and zero additive global coverage.

Missing evidence: an independent naturally occurring ordinary episode in which a change in the RPM error is followed by a regulator-generated target change and observed downstream digital response, with documented model input, timing and provenance. Separate any supplied-RPM response from physical closed-loop stability. Do not repeat the same fixed-RPM/MAP profile or alter admission logic, intermediate state, or firmware. Physical qualification deferred. TPS lifecycle and FCC V9 original archive dependencies retained. Handoff for group01: this report, exact primary archive and source identities above; receipt not confirmed. No firmware, calibration, XDF, common emulator, CI, hardware, shared register or other-group changes.
