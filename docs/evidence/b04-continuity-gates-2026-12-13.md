# B04 — remaining same-instance composition gates, 2026-12-13

Evidence ID B04-CONTINUITY-GATES-20261213. Baseline 0117974e10f149004b47a5a0584d4456d00854d2. Group 04. Read-only reconciliation of published reports at this exact revision; no CPU execution, hardware testing, or new trajectory credit.

## Updated composition boundary

The 2026-12-11 [boundary matrix](../en/b04-four-composition-boundaries-2026-12-11.md) predates the E1/E3, E2 and late-join evidence. Its original gap classifications must not be treated as the latest status. The following table distinguishes executed slices from state continuity.

| Boundary | Current evidence | Remaining gate |
|---|---|---|
| Initial Reset to initial warm checkpoint | 32 warm and 32 cold-prefix histories, single-instance within each history | Actual shutdown-produced state not carried into this matrix; cold EEPROM transaction absent |
| E1 | 80 isolated expected outcomes | Same-instance transition from initial Reset into ADC |
| Initial ADC | 16 completions, four bounded waits | Producer provenance into E2; do not count waits as completion |
| E2 nominal prefix | 256 selected continuous trajectories | Actual upstream ADC state and post-prefix EEPROM-dependent connection |
| E3 | 4096 isolated outcomes; subsequently 512 original call/return and 512 skip cases inside the late join | No separate E3 repetition required merely for composition within the already accepted late slice |
| Temperature through CalcDeadTime and CrankFuel | 1024 continuous selected trajectories, subsequent metadata observations and arithmetic sample PASS | Upstream EEPROM-dependent state and continuation toward First Main remain unqualified |

## Specific remaining middle connection

Parsed the per-ROM tables of the published E2 prefix and late join reports independently; all four have different end/start anchors with an identical arithmetic address separation of 40 bytes. This separation is not a count of instructions, paths or executed bytes. More importantly, the late-join report explicitly states that its initial state is an independently seeded post-EEPROM-dependent state, not a snapshot from E2.

| ROM | E2 prefix cases | Late-join cases | Same-instance E2-to-late provenance established by these reports |
|---|---:|---:|---|
| AI 05269833AI | 64 | 256 | No |
| AJ 05269834AJ | 64 | 256 | No |
| F 05293190AC | 64 | 256 | No |
| G 05032017AA | 64 | 256 | No |

Acceptance requires the exact original paired EEPROM input, documented provenance of the initial RAM state, and observed uninterrupted state continuity across the intervening original operations. An unrelated EEPROM, a synthetic downstream snapshot, or summing the two case counts cannot establish this result. No claim that the 40-byte anchor interval is the only missing behavior. The present branch has no newly qualified complete Reset-to-First-Main trajectory in this review.

## Sources pinned at baseline

- [Initial composition](../en/b04-four-initial-composition-2026-12-10.md): blob 40430f3d2b12bfff6d460ee834c5767fca0ee2a4.
- [Initial ADC](../en/b04-four-startup-adc-2026-12-10.md): blob c4dd1b00600576aed7160cbf10fa7acc4058d92d.
- [E1/E3](b04-deadtime-e1-e3-native-2026-12-11/README.md): blob b45dfa3608b98d7219feba4bac5ec679e3a71c52.
- [E2 prefix](b04-e2-continuous-prefix-2026-12-12/README_E2_CONTINUOUS_PREFIX.md): blob c71097ae7ac05a07f0ce77ceb2061871c771c4f2.
- [Late join](b04-late-join-2026-12-12/README_LATE_JOIN.md): blob 4caab244d4f493e5239cc22e64cfac72706c26a6.
- [CrankFuel join](b04-crankfuel-join-native-2026-12-12/README.md): blob 6bd26152818db3d635600ceb5867264ea00f2343.

Numerical evidence archive publication CLOSED per 0117974e10f149004b47a5a0584d4456d00854d2; previous local-only status superseded. Wider native numerical qualification remains OPEN. B03/B04/S01 OPEN; physical DEFERRED. Next independent nominal continuity gate: initial Reset through the previously qualified ADC prefix with original unmodified offline execution; matched EEPROM-dependent composition remains separately blocked until input provenance is established. No firmware, core, CI, main, other group or shared registry changes.

## 2026-12-13 — Initial ADC to E2 fixture compatibility preflight

Evidence ID B04-ADC-E2-FIXTURE-COMPATIBILITY-20261213. Baseline 7462215096d024b20647736b7d6e1779a67115f3. Read the exact recovered historical initial ADC runner at [b04_four_startup_adc_initial.py](b04-historical-recovery-2026-12-13/b04_four_startup_adc_initial.py), blob c798b2b513664a7f7eb6fc1bf0ee9d857a0e677c, and [E2 prefix runner](../../tools/b04_e2_continuous_prefix.py), blob 232335afe06eaa436c21a224cb6d578ac3daf767. The ADC source is the recovered initial version, not the final G-tail execution source; compare its declared assertions and fixture values only. The historical report separately records the later successful G-tail run. The final runner was not available at the probed tools path.

An executed JavaScript enumeration checked the presence of the corresponding source expressions, then compared all four declared completed producer fixtures with all 64 consumer fixtures per variant. Bounded waits excluded. No CPU execution and no alteration of fixtures or original state.

| Variant | Cross-fixture pairs | Equal retained marker | Equal selected flag byte | Equal both | Equal G-specific battery input |
|---|---:|---:|---:|---:|---:|
| AI | 256 | 0 | 0 | 0 | N/A |
| AJ | 256 | 0 | 0 | 0 | N/A |
| F | 256 | 0 | 0 | 0 | N/A |
| G | 256 | 0 | 0 | 0 | 0 |

1024 source-derived cross-fixture comparisons, not native trajectories. Result: DISJOINT_DECLARED_FIXTURES; the old E2 fixture grid cannot be used as evidence of actual ADC-produced state continuity. For G, the declared battery input domain is also disjoint from the selected ADC output domain. This is a test-fixture compatibility finding, not a firmware defect, proof of unreachable original states or a requirement to make the old fixture sets agree. A new continuous observation must preserve the original producer output and use an appropriate independent check, rather than replace actual state with the synthetic downstream fixture. No new numerical, lifecycle or hardware qualification. B03/B04 OPEN. Group 04 evidence documentation only.

## 2026-12-13 — final ADC historical source and logs recovered

Evidence ID B04-ADC-SOURCE-RECOVERY-20261213. Owner receipt B04_ADC_SOURCE_RECOVERY_20261213_081857_584341.zip, 5642 bytes, SHA-256 5a6eb08569466acc764dd9472c1d6547039f8670b8c7433303a52f8646a28c7e, directly opened; CRC clean for all five members. Recovered from ECU_RECOVERED_3_OF_12_20261213.zip. Three payload SHA-256 hashes independently recomputed and matched the historical report. Python AST parse of final runner passed; runner not executed. All three exact payloads published directly to the group 04 branch, with Git blob identities verified before publication and after connector readback:

| Original | SHA-256 | Git blob |
|---|---|---|
| [Final ADC runner](b04-historical-recovery-2026-12-13/b04_four_startup_adc.py) | 587e6c567d0c7715faf42e9253e99b4dcec85e427fc51476898b866a02b658a5 | acdcd02278c79911a74f7285bacbbc66913f8b3a |
| [Initial execution log](b04-historical-recovery-2026-12-13/B04_FOUR_STARTUP_ADC_INITIAL_2026-12-10.log) | ecef2cbbd215bd51e9350bd936929e9bf4ce54fa9e90e186e4286d83e53855b3 | 03c826c3d63f12984fe76c31b1b8fb1a8dd7247b |
| [G-tail execution log](b04-historical-recovery-2026-12-13/B04_FOUR_STARTUP_ADC_G_TAIL_2026-12-10.log) | 6830b6f17989f8e6e0594075616537749df0ec8363267ee36c628d322438e6be | dd6cd792bae363c53f92f5c3280618d81789fca5 |

Independent local Python log parsing identified 18 distinct successful case keys in the initial process (exit 1 on the subsequent G case) and two remaining keys in the tail process (exit 0); 20 unique keys total, 16 completions and four bounded waits. Summed successful-row instruction counts 1391673, excluding the interrupted case. Per-ROM sums AI/AJ/F 338546 each, G 376035. This is recovery and reconciliation of old executions, not a new run. Missing-final-runner blocker CLOSED; same-instance ADC-to-E2 qualification OPEN. The receipt container itself is not claimed published; its three original payloads are published and byte identities verified. No ROM, EEPROM, common model, firmware, main or other group changes.

## 2026-12-13 — actual ADC checkpoint observations

Evidence ID B04-ADC-CHECKPOINT-OBSERVATION-20261213. Baseline 728fbc54215372253d3f24efbfd31446bc619eff. Actual local offline Python 3.13.5 execution of the exact recovered final ADC runner (SHA-256 587e6c567d0c7715faf42e9253e99b4dcec85e427fc51476898b866a02b658a5), with the three original pinned model files recovered from the accepted CrankFuel ZIP and all four original FLASH images checked by the runner. A passive Python return observer records RAM digests and verifies FLASH equality at the existing audit return, including bounded waits. No change to the runner, simulated machine state, original firmware or fixture inputs. The full final runner was previously split into the initial and G-tail processes; this single execution adds checkpoint observations rather than new unique trajectories.

| Result | Count |
|---|---:|
| Expected outcomes reproduced in one process | 20/20 |
| Historical PASS rows exactly matched | 20/20 |
| Completed ADC checkpoint observations | 16 |
| Bounded-wait observations (not completion) | 4 |
| Distinct RAM digest strings among completed observations | 8 |
| Unchanged FLASH checks | 20/20 |
| Replay retired instructions | 1391673 |
| New unique trajectories | 0 |

Process exit 0; four ROMs each have four completed and one bounded-wait observation. Distinct digest strings are not counts of distinct physical states or full CPU states. No E2 instructions executed in this run. These hashes establish the observed ADC endpoint only, not a transferable RAM snapshot or same-instance downstream continuity. ADC-to-E2, paired EEPROM and full lifecycle remain OPEN.

[Exact original JSON summary](b04-adc-checkpoint-observation-2026-12-13/summary.json), Git blob 2c9323eca2b9bf54b991d6632fcbc9d47717aafe. Local evidence archive B04_ADC_CHECKPOINT_OBSERVATION_20261213.zip, 3224 bytes, SHA-256 5661f98be1d82acd605dd4652cb7d077601c2e7bb549f321912e016120f732f3; CRC clean. Contains passive observer source, full execution log, per-case digest observations, summary and manifest. Full archive not claimed published here. No original ROM or raw RAM dump in the archive. Group 04 evidence only; B03/B04/S01 remain OPEN, physical DEFERRED.

## 2026-12-13 — ADC checkpoint archive publication and variant grouping

Evidence ID B04-ADC-CHECKPOINT-ARCHIVE-20261213. The actual local B04_ADC_CHECKPOINT_OBSERVATION_20261213.zip was reopened and checked: 3224 bytes, SHA-256 5661f98be1d82acd605dd4652cb7d077601c2e7bb549f321912e016120f732f3, ZIP CRC clean, exact manifest membership and all four declared SHA-256 values match. Local Python grouped the 20 observations by their five case labels. For all five groups (four completions and one bounded wait), AI/AJ/F have identical recorded RAM digest strings; G differs. No digest string is shared across distinct case labels. Ten distinct RAM digest strings overall, eight among completed observations. These are digest comparisons on the archived sample, not a claim of identical entire machine states or equivalent full firmware behavior. G differences do not establish a defect.

The complete original [ZIP](b04-adc-checkpoint-observation-2026-12-13/B04_ADC_CHECKPOINT_OBSERVATION_20261213.zip) is published directly through the GitHub connector. Locally calculated Git blob 4ec60d7b141b814b62600cc2aece60ad16bc47c8 matches the uploaded object and branch readback. Publication commit 4cb0daa844d499730683a8701c0663b2de069c2f was checked against its parent 273ea4aa1605eb9c597ca02921b28d28b6e6e55a: one added path, no other changes; non-forced expected-head ref update succeeded. Direct Git CLI in the local environment still fails DNS, but connector publication succeeded without owner intervention.

Archive publication CLOSED. No new CPU execution or additional trajectory credit. ADC-to-E2 remains OPEN: endpoint digest equality cannot demonstrate same-instance execution, register or peripheral continuity. A future acceptance needs a continuous offline observation from the existing producer state, with distinct treatment of bounded waits and independent checks at the downstream endpoint. No changes to shared core, firmware, main, CI, other groups or central registry. B03/B04/S01 OPEN, physical DEFERRED.

## 2026-12-13 — actual same-instance ADC-to-first-E2-conversion join

Evidence ID B04-ADC-E2-CONVERSION-JOIN-20261213. Baseline 98ce7ad535758e858a491d8e96c46860ffc7afb5. Actual Python 3.13.5 offline execution. Final historical ADC runner SHA-256 587e6c567d0c7715faf42e9253e99b4dcec85e427fc51476898b866a02b658a5, exact three previously pinned CPU components, four original FLASH images verified. The 20 prior ADC outcomes and all 20 recorded endpoint RAM digests reproduced; 1391673 ADC instructions are historical replay, not new independent coverage.

The same CPU instance is continued from each of the 16 completed ADC cases only through the first E2 conversion stage. No intermediate machine-state replacement, new synthetic peripheral replies, forced branch, or firmware modification. The four bounded waits are left at their original stops. The continuation admits only ROM/RAM reads and RAM writes and stops on other accesses. First-stage numerical expectations use the previously published E2 conversion reference (blob f63ceed1f9cab53398b9d7794e732e3c9871052f); not a new independently established physical calibration.

| Variant | Completed joins | Bounded waits, not continued | Additional instructions |
|---|---:|---:|---:|
| AI | 4 | 1 | 4 |
| AJ | 4 | 1 | 4 |
| F | 4 | 1 | 4 |
| G | 4 | 1 | 452 |
| Total | 16 | 4 | 464 |

16/16 reached the next selected boundary with expected non-stack RAM, restored stack, preserved D, IPL7, and unchanged FLASH; G numerical conversion 4/4 comparisons, not four distinct numerical inputs. The upper 32 stack bytes are excluded from RAM equality. No unexpected stop. This is new composition evidence for the first E2 stage on the observed ADC producer states only. It is not full E2 composition, proof of full Reset-to-First-Main, or physical measurement. No new standalone ADC-case credit. The next acquisition and later E2 stages, paired EEPROM and full lifecycle remain OPEN.

[Original archive](b04-adc-e2-conversion-join-2026-12-13/B04_ADC_E2_CONVERSION_JOIN_20261213.zip): 4720 bytes, SHA-256 647902facf771b2f67972843ccb0139928644d721feedada3a0ed1986a9cc25a, CRC clean, Git blob ea51657fa3f4dca4e8cce90caac6a42fbef6efc4. [Exact summary](b04-adc-e2-conversion-join-2026-12-13/summary.json): blob 7d0ac6210cd3e595fb6a8771cbe5f3965ec82fa6. Both originals published in beab3d30e9ef74c8ea0408c61e6eee8a4d39745a; parent diff limited to two added evidence paths and connector readback blob IDs match local hashes. No original FLASH or raw EEPROM payload published. No shared model, firmware, CI, main, other group or registry changes. B03/B04/S01 OPEN, physical DEFERRED.

## 2026-12-13 — continuous ADC-to-E2 nominal final acquisition

Evidence ID B04-ADC-E2-ACQUISITION-JOIN-20261213. Baseline 488c86bf1f3b4ab9de0b36b4886739c672cc4f2e. Actual local Python 3.13.5 offline process, exit 0. The exact historical ADC runner and original CPU model pins were reused, with exact four original FLASH hashes checked by that runner. All 20 prior conversion observation rows match the archived JSON exactly; historical ADC replay 1391673 instructions and first conversion replay 464 instructions, neither credited again. Four original bounded waits not continued. Each completed trajectory extends the same CPU instance through the next nominal acquisition, with no reset, RAM reseeding, forced branch or FLASH modification. Predeclared synthetic sensor samples and completion latency are inputs to the offline acquisition model; they are not physical measurements. Reference acquisition fixture source blob 43e50bf03f771bf32d33f89e1f7b57679ec23854, E2 prefix source blob 232335afe06eaa436c21a224cb6d578ac3daf767.

| Variant | New continuous acquisitions | Additional instructions | Modeled polls |
|---|---:|---:|---:|
| AI | 4/4 | 63 | 15 |
| AJ | 4/4 | 63 | 15 |
| F | 4/4 | 63 | 15 |
| G | 4/4 | 63 | 15 |
| Total | 16/16 | 252 | 60 |

Each of eight checks passes 16/16: non-stack RAM equality, stack restoration, Z preserved, IPL7 at endpoint, unchanged FLASH, expected completion polling, expected read order, expected write order. 128/128 check instances, not independent trajectories. Upper 32 RAM bytes excluded from equality. Four selected samples paired with four completion latencies per ROM, not a Cartesian sweep. No subsequent E2 stage exercised. Only previously completed producer states are continued, not waits. No further credit for the previously isolated acquisition matrix. Full ADC-to-E2, E2-to-temperature, paired EEPROM and Reset-to-First-Main remain OPEN.

[Exact summary](b04-adc-e2-acquisition-join-2026-12-13/summary.json), Git blob 6e783c1ea7a9000486d96ff39e8d063c9a4b5d91, published in 0508f0eb99b19dffb23a1967dfa586d23a03509d. Local full archive B04_ADC_E2_ACQUISITION_JOIN_20261213.zip, 6659 bytes, SHA-256 be14ef97f5d8e37fb52870400f27c712960045fe7051e1b8836d1e720f9cf5f9, Git blob computed locally 9ca01f20188e70fafd36674002502797bab0751d; CRC 6/6 and member SHA-256 5/5 checked. Full ZIP publication OPEN. No physical validation or changes to canonical firmware, model, CI, main, central registry or other groups. B03/B04/S01 OPEN; physical DEFERRED.

## 2026-12-13 — continuous ADC-to-E2 third-stage state observation

Evidence ID B04-ADC-E2-STATE-JOIN-20261213. Baseline f3f954b9e0aa7c744d78c8fa6960a961226bd8f9. Actual local Python 3.13.5 offline process, exit 0. Reused the accepted acquisition runner with a bounded observation of the next original stage. All 20 prior ADC/conversion rows and all 16 prior acquisition rows match the archived rows exactly. All 16 third-stage entry RAM digests match the corresponding archived acquisition endpoint digests; no intermediate replacement of the CPU or RAM, and no extra peripheral responses in the third stage. Original historical waits (four) not continued. Third-stage reads limited to ROM/RAM and writes to RAM; stop before the subsequent QSPI stage. Existing source-derived reference, blob 232335afe06eaa436c21a224cb6d578ac3daf767, evaluated on actual producer state without forcing any condition or altering firmware.

| Variant | Reached / expected | Additional instructions |
|---|---:|---:|
| AI | 4/4 | 680 |
| AJ | 4/4 | 680 |
| F | 4/4 | 680 |
| G | 4/4 | 688 |
| Total | 16/16 | 2728 |

Seven checks each pass 16/16: non-stack RAM equality, stack/Z preservation, endpoint IPL7, FLASH unchanged, reference output equality, prior port preservation, original call counts. 112/112 check instances, not additional independent trajectories. Top 32 stack bytes excluded from RAM equality. A separate local parser verifies unique keys, exact prior row equality, entry digest continuity, all check results and per-variant instruction sums. Prior replay 1392389 instructions (1391673 + 464 + 252), not new independent credit. The three incremental stages total 3444 instructions over the same 16 completed trajectories, not 48 unique trajectories. Third-stage composition PASS on the selected previous producer states. Full ADC-to-E2 remains PARTIAL (three of six previously defined stages); subsequent stages, EEPROM composition and First Main remain OPEN. No physical validation.

[Exact summary](b04-adc-e2-state-join-2026-12-13/summary.json), blob 1d0f47380edc2b0277493f91b0f6fbdac83f8b09, published at 95752ca695c71655001c22584cd64129e7634a32. Local primary archive B04_ADC_E2_STATE_JOIN_20261213.zip, 8718 bytes, SHA-256 0c6a1ea5d92b09684afd469521b83bf290b92270850b4314d9fe6f6c92489546, Git blob 4634407990941e5eec84f6665d8445d68243cbed, contains runner, log, rows and summary with manifest. ZIP CRC clean. Full archive publication OPEN. No changes to firmware, common CPU model, CI, main, shared registry or other groups. B03/B04/S01 OPEN; physical DEFERRED.

## 2026-12-13 — fourth E2 stage admission probe

Evidence ID B04-E2-STAGE4-ADMISSION-20261213. Baseline 874147c54b52bdf108aacc4a12f8719c18f3b4d3. Actual offline Python 3.13.5 process exit 0. Before execution independently verified CRC 18/18 and manifest SHA-256 15/15 across the three preceding ADC-to-E2 archives. Conversion rows equal across all three archives, acquisition rows equal across both applicable archives, 16/16 acquisition-to-third-stage RAM digest links match. Replayed the preceding accepted runner in a temporary directory solely to observe the next boundary; all 16 third-stage rows reproduced exactly, including endpoint RAM digests. Four historical bounded waits remain excluded.

At the next stage, the admission guard rejects every peripheral access before dispatch. All 16 completed preceding trajectories stopped on the first attempted peripheral read; no reply supplied, no peripheral operation dispatched. Entry digest matches 16/16, unchanged original FLASH 16/16. Model step-counter delta 16 across the 16 stops, not credited as retired instructions because an operation was interrupted. This is an expected diagnostic stop, not a QSPI test pass or evidence of a firmware defect. E2.4 completed 0/16; new qualified trajectories 0. E2.1–3 remain qualified on the previous selected sample; full ADC-to-E2 remains PARTIAL. No EEPROM, First Main, hardware, or new peripheral-model qualification.

Local primary archive B04_E2_STAGE4_ADMISSION_20261213.zip, 7055 bytes, SHA-256 c411efacb301f4f2f8267cc67769f8d34312e19dfa1042be271ee46dfc149507, contains the admission probe, log, per-case observations, summary and manifest. Full archive publication OPEN. Group 05 owns common peripheral model. Group 04 evidence only; no change to firmware, canonical model, CI, main, central registry or other groups. B03/B04/S01 OPEN; physical DEFERRED.
