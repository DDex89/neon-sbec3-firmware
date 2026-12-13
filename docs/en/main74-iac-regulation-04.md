# MAIN-74 / IAC-REGULATION-04 — variable MAP observation (2026-12-13)

**NATIVE_VARIABLE_INPUT_OBSERVATION_PASS; no observed active MAP-to-target response in this profile. Active RPM/MAP regulation remains OPEN.** Group07 only. Inspection HEAD and runner publication 40eb1b2108a0298e6d1e946b9e60fcd5a7b3d71a.

Owner archive 07_IAC_REGULATION04_20261213_082615_890746.zip, 106900 bytes, independently recalculated SHA-256 19381ae0dbaa7e7b0f806307b641cc34c4367c9cb1e96e1161900ba91c8dd9b2. Read-only Python review: outer CRC 11/11, manifest SHA-256 10/10 with complete member coverage, nested CRC 5/5, byte-identical inner/outer members 5/5, AST parse 2/2; summary equals launcher copy. Runner independently computed Git blob d17e8c524931780d0c2ae296989e8bff234943b3, matches live published file. Runner SHA-256 fdc96ca68a77b2f209bfd36c7a44deb61cfb5fafcbadb5b0a1ccc3da5ff025d7; original_native.zip 6fe23719f6d38f9ad6dd4f36d940db0599716cae219d5f219b8706968dbbb6d3; trace.csv 4f0ab889d0531a49ffbd96cb4095c24e4738220c8d6115eb5f9a65d49b2a1154; publications.json ed4d2108bbb4237ecc7fa54d713666345692f9cf19d4e7fbda4008799ee71010; summary.json 01197a7f5dbb06f9b914e63cfc0e80ba8d95db1573061d9e0a4646a640b5e943; full.log 902dfd91845759892b52db4c94bb569e0a3d4e426bc8fa264d6c7c18e2c7e893.

Owner WSL2 Python 3.14.4, exit 0, launcher elapsed 197 s; source c1c27611af370f5a1e6a0342215c2caac6e066d6; fixture blob 095e72114092887429cb8c0abbbee068cd15514f. All nine dependency pins and ROM 05269854 SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38 reported PASS by owner; no ROM or dependency bytes in this archive for independent rehash. No archived code executed by reviewer. Model supplied 800 rpm, TPS40, four MAP stages, 6.1 s. No reported CAM errors or division overflows.

## Independent trace verification

3803 records, 3802 distinct clocks, contiguous sequence numbers, nondecreasing clock order, event histogram matches summary. 511 ordered manager entry/return pairs, 793 ordered driver pairs, 504 each RPM/MAP routine entries, zero selected signed-adjustment routine entries. All 180 target-change records reconstructed from CSV including consumer IDs: exact equality to publications.json. Zero target continuity errors. 111 publications observed by downstream driver entries; 69 not observed (all intermediate 118). All target changes occur during initial stage. First target150 at 1.996506810 s, first sampled position150 at 2.028419375 s, final observed target change at 2.451094985 s, before first MAP variation at 2.8 s. Do not interpret initial target movement as a response to later MAP stimuli.

| Stage | Requested MAP | Settled processed MAP | Manager samples | Driver samples | Target changes | Settled target |
|---|---:|---:|---:|---:|---:|---:|
|0|77|95|235|364|180|150|
|1|55|74|92|143|0|150|
|2|95|112|92|143|0|150|
|3|77|95|92|143|0|150|

Independent last-20 manager checks reproduce all four settled MAP and target sets. First corresponding new processed MAP samples at manager entry follow the three observed input changes by 21.210551, 45.717359 and 34.311652 modeled ms respectively; these are sampling delays, not exact conversion or physical sensor latency. During stages 1–3 all 429/429 driver entry/return pairs have target and digital position both 150. All 504 sampled MAP routine entries have the same selected qualification byte value 2; prior REGULATION-03 source interpretation indicates that a necessary qualification is absent in this profile. This does not establish a unique complete admission cause. The candidate intermediate MAP-related fields vary, but full semantics and causality of their values are not established. Settled working TPS40; reported error words 57984 and 64087 recur in every stage. No observed active target correction in response to MAP variation.

## Disposition

Accept one scoped new owner observation trajectory with variable input and target/consumer visibility. Zero reviewer CPU execution and zero additive global independent coverage. Existing MAP acquisition, target producer, timing and movement evidence reused without recounting. Do not equate successful observation status with active regulator qualification or physical stability. The fixed-RPM, fixed-TPS profile has settled target150 before MAP variation; repeating it is not justified. Preserve active RPM/MAP regulation OPEN pending a naturally qualified independent observation, without altering admission logic or intermediate state. Advance another independent group07 task (sensor-path evidence review, including existing SBEC3 temperature history and FCC ADC evidence) while this gap remains. Physical DEFERRED. Documentary intake only, original ZIP remains owner-held. No other group, shared registry, firmware, calibration, emulator or CI changes.
