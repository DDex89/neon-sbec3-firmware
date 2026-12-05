# Stock 256 KiB shutdown source comparison

Research ID SBEC3-stock/S01-SHUTDOWN-256K-01 — 2026-12-04. Source revision 972ac881c226d5677683b6084078b873e3afa0ff. Independent S01 slice, complementary to Common/S01-STOCK-RECONCILIATION-01..03; family C remains separate. This is source comparison only, not native execution or physical qualification.

## Scope and normalized comparison

Complete CheckPowerDown span up to HardwareCheck, strip comments, blank lines, normalize whitespace and replace defined local labels with ordinal identifiers (retaining branch topology). Counts include labels and any data lines; instruction count excludes them.

| ROM | Source | Normalized nonempty lines | Instructions |
|---|---|---:|---:|
| 05269833AH | [bank0](https://github.com/DDex89/neon-sbec3-firmware/blob/972ac881c226d5677683b6084078b873e3afa0ff/src/05269833AH/bank0.asm#L16375-L16524) | 150 | 129 |
| 05269833AI | [bank0](https://github.com/DDex89/neon-sbec3-firmware/blob/972ac881c226d5677683b6084078b873e3afa0ff/src/05269833AI/bank0.asm#L16562-L16720) | 159 | 137 |
| 05293190AC | [bank0](https://github.com/DDex89/neon-sbec3-firmware/blob/972ac881c226d5677683b6084078b873e3afa0ff/src/05293190AC/bank0.asm#L17619-L17777) | 159 | 137 |
| 05032017AA | [bank0](https://github.com/DDex89/neon-sbec3-firmware/blob/972ac881c226d5677683b6084078b873e3afa0ff/src/05032017AA/bank0.asm#L17078-L17247) | 170 | 147 |

AI/F normalized arrays equal at all 159 positions. AJ has no standalone ASM directory in this revision; [existing sibling diff](https://github.com/DDex89/neon-sbec3-firmware/blob/972ac881c226d5677683b6084078b873e3afa0ff/docs/diffs/05269833AI_05269834AJ.md) reports zero changed code bytes and 1021 changed total bytes. Treat AJ as related but retain independent calibration and runtime checks, especially transmission configuration. Not an independently verified AJ binary comparison.

## Common and different shutdown paths

All four source bodies select initial debounce count 20 when RefPeriod high byte is below 4, otherwise 8; the counter decrements on each call while key-off sampled. All contain 32 subsequent key-off polls, six injector word clears, FFFF TR0 and control flags, QspiWaitIdle, two PowerInputHold calls with BF40 and up to 25 with 0510. Each hold helper body is textually identical (including labels) across the four source files. Full no-rekey/no-flag wait is 130320 nominal helper iterations, not measured cycles or elapsed time. Early exits on key-on or TFLG1 mask05 bypass the explicit SystemFlags00A.5 clear at the end of that loop. All have conditional EquipmentProbe/O2HeaterMonitor/IacResetLoop, NvChecksum publication, PORTC.4 set, watchdog key-off wait and 64 rekey polls before checksum republish and software JMP Reset.

AH performs ChecksumCheck before the 32 key-off polls; AI/F/G perform it after. AI/F/G also test SPCR2 sign and SystemFlags945.7 before entering the qualified path, a gate absent in AH. AH sets TCTL1/CFORC with byte stores (stock Options032B.5 clear -> 2A/70), conditionally configures IoDriver68, clears IoDriver6E bit 13 and purge duty bytes and calls PurgePwmOutput. AI/F/G use a word store to CFORC (stock Options0335.2 clear -> 7200) and clear all seven IoDriver62..6E words; explicit IPL7 raise precedes the final checksum, unlike AH at that site. These are source differences, not proof of electrical equivalence or that every predecessor arrives with the same IPL. All four Options032C=00, so the conditional flex ethanol EEPROM write at 000C is bypassed in the reviewed stock configuration.

G adds a separate, non-flex EEPROM write path (bank0 17198–17207): compares a RAM byte against its saved mirror; conditionally calls the power-down writer and updates the mirror only on the carry-clear return. Exact data semantics, corresponding restore producer, writer failure and persistence remain open. No such extra block in AH/AI/F. Do not treat G as a calibration-only variant.

## Next evidence required

1. Full qualified and rejected key-off/rekey trajectories in native CPU16 simulator for AH and AI/F source groups, with separate G persistence cases; AJ exact ROM and configuration separately. Reuse existing shutdown-tail/OBD retention evidence without duplicating it.
2. Check QSPI wait admission, nested helper mask changes and reset cause/retained checksum across entry to main. Test actual stock peripheral states, distinguish supplied ready flags and hardware timing.
3. Map G additional EEPROM field's readers/writers, restore and failure lifecycle; then remaining non-shadow EEPROM ownership and ordinary relay sequencing. Do not count existing Enhanced/ReCore tests as stock execution.

No firmware, calibration, CI or hardware changes; S01 stays open.

## Normal shutdown call inventory — S01-RING-MAIN-25 (2026-12-05)

Source snapshot a99d13f323529825019ce13aef7832cd12cb990f. All four 256 KiB bank0 blobs match baseline 972ac881c226d5677683b6084078b873e3afa0ff; normalized CheckPowerDown spans remain 150/159/159/170 nonempty lines. Family C bank0 blobs also match previously qualified source.

Independent inventory of direct named JSR/JMP sites in CheckPowerDown up to HardwareCheck (local labels excluded; lexical sites, not runtime call counts):

| ROM | Bank0 blob | Named sites |
|---|---|---:|
| 05007038 | d169b26557a54632d84a84f7689c40bef04fb5d3 | 16 |
| 05293148AA | 1551f43f9ed45fc4fb17e5424f746ef68197d409 | 16 |
| 05269833AH | 4031921cdcec924f60e045067461212e9f9df655 | 19 |
| 05269833AI | 85bb3a253216885ffd155f27aa9e3fe2019848bc | 18 |
| 05293190AC | 2941e3ebd1d6932193a3fd69939a849823594850 | 18 |
| 05032017AA | 9004837bfeb924ea18b3042e4f505138477bd6ff | 19 |

106 lexical sites; C pair matches, E/F pair matches. Common lifecycle includes QSPI completion, power hold, equipment/heater handling, retained-state checksum, watchdog service and software reset. D has an additional named purge-output helper; D-G include idle actuator reset and conditional persistence helpers. G has one further persistence call site. Conditional calls are not asserted to execute on every shutdown.

Normal acceptance: orderly shutdown output commands, peripheral completion, watchdog servicing, retention across ordinary rekey and return to first MainLoop. Physical power hold and EEPROM durability separately qualified. Static inventory only; no new ROM rebuild, native execution, timing or full transitive proof. Do not add static site counts to executed test totals. B03/B04 and S01 remain OPEN; AJ not independently qualified. No ASM/FLASH/calibration/XDF/CI/hardware changes.

## Normal key-off/rekey sampling contract — S01-RING-MAIN-26 (2026-12-05)

Scope: authorized automotive ECU functional reverse engineering and isolated emulator/bench verification. Pinned source dda3865dfb7531c10386135971be57854f10ba5c; six bank0 blobs unchanged from MAIN-25. Direct source reread of CheckPowerDown and PowerInputHold, no binary rebuild.

All six variants have 8/20 foreground admission counts, 32 consecutive key-off confirmations, three lexical PowerInputHold calls, two ResetCheckWord publications and 64 consecutive rekey confirmations. PowerInputHold has the same normalized instruction sequence in all six after local-label normalization (11 nonempty lines including labels); services watchdogs, returns early on key-on, otherwise counts down. Existing uninterrupted 130320 nominal iterations reused, not a new runtime measurement. C/D and E/F/G differ in QSPI admission and checksum ordering as previously recorded; do not infer electrical equivalence.

New independent sample-level contract checks in connector JS: 33 key-off traces (0..31 successful polls followed by key-on, plus 32 stable key-off polls); each interrupted trace exits the selected confirmation phase, stable trace admits. 65 rekey traces (0..63 successful polls followed by key-off and 64 stable key-on polls, plus uninterrupted 64 polls); countdown model compared against independent consecutive-run oracle. 98 abstract cases, zero mismatches. Key-off interruption aborts this attempt, whereas rekey interruption restarts the confirmation wait. These are sample-only cases, not native CPU16 tests, physical contact-bounce timing or full lifecycle execution. 12 lexical checksum stores across six ROMs; no assertion that both are reached on every invocation.

Next acceptance gates: ordinary peripheral completion, retained-state consistency and first MainLoop on native runtime; separate AJ configuration and physical durability. B03/B04/S01 remain OPEN. No ASM/FLASH/calibration/XDF/CI/hardware changes.

## Normal peripheral completion and retained-state helper comparison — S01-RING-MAIN-27 (2026-12-05)

Scope: authorized automotive ECU functional research for isolated emulator/bench verification. Pinned source a16a338e35f4adfd47f6a17c2326d5631ffff574. Six stock C-G images, 18 lexical helper slices from named entry through first RTS, 362 nonempty lines including labels. Strip comments and whitespace differences; normalize defined local labels by ordinal, preserve operands and numeric literals. This is a bounded source comparison, not a complete CFG or runtime trace.

| Helper | C pair (lines per ROM) | D-G (lines per ROM) | Exact normalized groups |
|---|---:|---:|---|
| NvChecksum | 21 | 21 | C pair; D-G quartet |
| QspiWaitIdle | 15 | 15 | C pair; D-G quartet |
| ChecksumCheck | 25 | 24 | C pair; D, E, F, G separately |

NvChecksum has the same instruction shape across all six under a weaker normalization of numeric literals, but not identical operands across the two architecture groups. Keep retained-state domains separate. QspiWaitIdle and ChecksumCheck also have distinct architecture-level shapes. Do not equate retained-RAM consistency with EEPROM durability or program checksum verification. Reuse earlier normal shutdown and reset tests; no new native scenarios counted. The standalone MainLoop label was not resolved in the G bank0 lexical scan; do not interpret that as missing firmware functionality. Full ordinary rekey-to-main execution remains pending. Next: stock AJ configuration reconciliation and native normal lifecycle acceptance when runtime available. B03/B04/S01 remain OPEN. No ASM/FLASH/calibration/XDF/CI/hardware changes.

## AI/AJ calibration reconciliation — S01-RING-MAIN-28 (2026-12-05)

Scope: automotive ECU functional research and isolated bench qualification. Pinned documentation snapshot 6a128c3eb135f90bfbaf6e77cb61612e8c0db0f5. Independently parsed existing [AI/AJ caldiff](https://github.com/DDex89/neon-sbec3-firmware/blob/6a128c3eb135f90bfbaf6e77cb61612e8c0db0f5/docs/diffs/05269833AI_05269834AJ.md) and joined table addresses against the [AI catalogue](https://github.com/DDex89/neon-sbec3-firmware/blob/6a128c3eb135f90bfbaf6e77cb61612e8c0db0f5/docs/catalogue/05269833AI.md). All 70 changed table addresses matched catalogue entries; one matched entry has no category. Recount: 687 changed table bytes, 122 constant rows. Existing report states 1021 changed bytes total, 212 other bytes and zero changed code bytes; those latter claims are reused, not independently verified from binaries.

| AI catalogue category | Changed tables | Changed bytes |
|---|---:|---:|
| Spark | 17 | 293 |
| Idle | 24 | 246 |
| Fuel | 16 | 92 |
| Speed control | 4 | 16 |
| Diagnostics | 2 | 11 |
| EVAP purge | 2 | 9 |
| Sensors | 1 | 7 |
| Startup | 1 | 5 |
| Closed loop | 2 | 4 |
| Unclassified | 1 | 4 |
| Total | 70 | 687 |

Spark and Idle account for 539/687 changed table bytes (78.46%). Direct catalogue/diff reader labels identify ResetCoolantFuelInit (5 changed bytes) and CalTypeCode (one changed byte) at Reset. Four changed Options bytes listed; AI catalogue identifies the manual-transmission option, which differs in AJ. No changed constant row explicitly names CheckPowerDown, PowerInputHold, NvChecksum or QspiWaitIdle in the displayed reader column. Reader lists may be abbreviated, and indirect calibration dependencies and the other-byte category remain unqualified; no inference of identical shutdown behavior. Separate AJ catalogue path returned 404. Reuse AI evidence only with explicit scope; independent AJ image/geometry and ordinary startup/shutdown native acceptance remain open. No ROM rebuild, native runtime, firmware, calibration, XDF, CI or hardware changes. B03/B04/S01 OPEN.

## AI/AJ provenance and annotation parity — S01-RING-MAIN-29 (2026-12-05)

Scope: stock automotive ECU functional research for isolated emulator/bench verification. Pinned snapshot 9088eb5a0563b421a765a1408255b4f6f227e2f3. Compared ROM manifest, image survey, port stats and port annotations. Manifest SHA-256 matches the respective port stats for both 256 KiB images: AI 37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd; AJ 936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3. Survey identifies both as family E, 1998 FJ 2.0, AI manual and AJ automatic; the two input filenames 05269834AI and 05269834aj are documented aliases of AJ. The recursive tree is complete at this snapshot and contains no original ROM binaries in roms/, no AJ source directory or standalone AJ catalogue, but does contain AJ port metadata and XDF. Hash agreement is documentary provenance only, not a fresh hash of ROM bytes.

Port metadata comparison: labels.json, ram.json, bits.json and analysis.json have identical Git blob hashes for AI/AJ. Both stats records report 654/657 routines matched, 42460/43370 mapped instructions, 402/410 tables and 1404/1451 scalars. The tables.json objects have identical address-key sets: 402 tables, 1404 scalars, 10 special definitions. All scalar and special definitions match; 400/402 table definitions match, with only description and x-axis unit fields differing for AfterStartSparkCoolantWeight and SpeedCtlEngageBaro. This is annotation parity, not actual calibration data or complete code equivalence; the common reference/port process is not independent binary evidence.

The existing AI/AJ caldiff Other bytes section gives 80 explicit unique offsets and says 132 more, agreeing with its 212 total. Six of the visible offsets lie in the documented header-to-CalTypeCode interval, 74 later in the image. This is a coarse positional inventory only; neither the 74 visible later bytes nor the 132 omitted bytes are semantically classified here. No attempt to infer missing offsets. Full residual classification requires the exact original images or complete diff export. No native CPU16 execution or original image hash calculation in this pass. AJ startup/shutdown acceptance, B03/B04 and S01 remain OPEN. No ASM/FLASH/calibration/XDF/CI/hardware changes.

## Family G normal main-loop entry reconciliation — S01-RING-MAIN-30 (2026-12-05)

Scope: stock automotive ECU functional research for isolated emulator/bench verification. Pinned source 53d526f8f67e79b23e2b11097e78528314a1260d. The earlier unresolved standalone MainLoop label in G is resolved as the local label L0DC50: ordinary startup branch and loop back edge both reference it. E and F use MainLoop. Source entry and lexical sequence evidence only, not executed startup or complete control-flow proof.

Initial uninterrupted named JSR block: E and F each contain 33 sites with identical ordered names; G has 35, with 32 matching the corresponding first 33 positions, one different named call, and two appended calls. Counts are lexical, not dynamic tests. E/F seventh call is BaroUpdate; G uses Sub_2CBA6. Separate bank2 source slices through first RTS give 34 nonempty lines for E/F and 41 for G. E/F match in mnemonic sequence and named BARO/MAP inputs; G differs in both. Do not rename G helper as BaroUpdate or infer equivalent barometric behavior solely from its call position. No named BaroUpdate entry in the reviewed G bank2 source; indirect BARO ownership and full functional qualification remain open.

Normal startup references and loop entry now identified in E/F/G. Native Rekey/Reset/first MainLoop, retained-state consistency, physical persistence, AJ original image and remaining B03/B04 gates are not closed. No new runtime scenarios; no ASM/FLASH/calibration/XDF/CI/hardware changes. S01 OPEN.

## Family G BARO acquisition and additional main-loop helpers — S01-RING-MAIN-31 (2026-12-05)

Scope: stock functional characterization, isolated emulator/bench only. Source pin 117be5e8a13390d9d81d27c7325ef84521e6db4f; Family G 05032017AA, four banks inspected. Reuses MAIN-30 and the central B04 worklist. Static evidence only; no new native tests.

- G bank0 lines 16879–16914 establish the ordinary call order: ReadAnalogInputs precedes Sub_2CBA6 (seventh call), and Sub_162C0 and Sub_168F2 follow TempInputs before phase dispatch. ReadAnalogInputs (bank2 lines 12832–12870) owns the direct runtime BARO sample publication: conditional ADC-channel sample via RawScaleF4; ordinary alternate path publishes MapRaw. Sub_2CBA6 (bank2 lines 13886–13927) has no direct BARO write or callee; it manages acquisition-related countdowns and state transitions based on throttle, running state, MAP diagnostic flags and rpm. This is a split acquisition/scheduling design rather than the D/E/F BaroUpdate arithmetic routine. Physical switch routing and exact timing remain unverified.
- Four explicit symbolic BARO stores in G: bank0 lines 16248 (initial calibration), 16371 (startup scaled MAP), bank2 lines 2432 (MapKeyOnCheck diagnostic fallback), 12852 (ReadAnalogInputs runtime acquisition). Counts are direct symbolic stores only, not exhaustive indirect RAM ownership. D AH, E AI, F 190AC all have the named BaroUpdate routine in bank2, matching after local-label relocation by manual inspection, using MAP, engine speed and throttle; no direct equivalence to G. Four banks for each D/E/F representative were screened for the named additional routines and P0234/P0243/P1243 annotated instruction references; none matched the selected search. This is not proof of absence of analogous unlabeled functionality.
- Sub_162C0 (G bank1 lines 7997–8012): engine-running gated supervisor with seven lexical helper call sites (six on the complete enabled path, one of the two branch alternatives executes). Its helpers use MAP/BARO, RPM, throttle, air temperature, lookup tables, P0243 and P0234 fault state; Sub_1667A publishes an output command and derived words. Strong static evidence of pressure/boost-control-related supervision, not a verified physical actuator contract. Exact scaling, polarity and timer ownership are unresolved. Preserve neutral original symbol names.
- Sub_168F2 (G bank1 lines 8684–8750): pressure/throttle history and plausibility state with P1243 gating, two helper peak/decay histories and a latched control state. Related to pressure-control supervision; physical sensor/actuator meaning and all consumers not established. Do not claim equivalence to a generic MAP or BARO updater.
- Emulator architecture: keep G acquisition before the scheduler and preserve loop-to-loop acquisition state; keep the two late helpers before phase dispatch. Treat G as a distinct peripheral/acquisition model, not a direct transplant of D/E/F. Native full lifecycle, ADC channel/physical routing, exact timing, indirect owners, remaining family A/B/C analogues, AJ original image and B03/B04 remain open.

No ASM, FLASH, calibration, XDF, CI or hardware changes; no fresh ROM hash or execution claim. S01 OPEN.

## BARO ownership and acquisition consumers across stock families — S01-RING-MAIN-32 (2026-12-05)

Source pin 173c586e5dddab9f835d69d232914b84a271fd3d. G bank0–3 blob identities unchanged from MAIN-31. Central register and B04 worklist reconciled before review. Static source review, no native execution.

- Additional five 128 KiB representatives (ten banks): 04887050 A, 05293013AC B, 05269854 SOHC reference, 05007038 and 05293148AA C. All have named BaroUpdate in bank1. A/B/854 share the same visible increment/decrement and counter pattern, with variant-specific addresses and a trailing fuel-level flag update; C pair share the visible later counter pattern used by D/E/F. The A/B/854 pattern is not identical to C–F. G remains a separate ADC acquisition/scheduler design. Selected G helper-name and P0234/P0243/P1243 annotated instruction searches found no matches in these ten additional banks; this is not exhaustive analog detection. Reuse previous 854 native BARO evidence, do not count it as a new test.
- G acquisition arbitration: four additional reader contexts require the normal MAP acquisition state and expired acquisition countdown: Isr_GPT_IC1 (bank0:13014), CamSensorMonitor (bank2:4942), ReadMap (bank2:15470), BusDataRequest (bank3:6521). Thus the distinction affects reference-event acquisition, diagnostic sampling and foreground work; an emulator that updates BARO without modeling the shared ADC state is incomplete. Selected output-map descriptors in bank0 also route the corresponding control bit to a driver output; bank3 has explicit actuator-test writers. Prior annotation 'not read' is contradicted by the four readers. No connector pin, pneumatic routing or physical settling time inferred.
- BARO equate is Z-relative 000C (F800C). A bounded scan of selected store/RMW mnemonics and literal neighboring offsets 000B/000C/000D and full addresses in all four banks gives the same four direct symbolic stores and two X/Y-relative word-clear candidates in ClosedLoopManager (bank1:5890/5929). The latter use O2 structure bases initialized to F8700/F8728; visible temporary pointer modifications are bracketed by saved/restored registers. They are not direct BARO stores; complete interprocedural pointer provenance, other mnemonics, bulk copies and all indirect writes remain open.
- G Sub_1667A publishes a command byte plus two words at otherwise unnamed peripheral-region offsets adjacent to named PWM registers (bank1:8410–8423, equates). Sub_168F2's control state also has an explicit output-map descriptor and OutputTestOc writer (bank3:7658/7661). This strengthens output-driver association but does not resolve the actual actuator identity, electrical polarity at the connector or units. Keep neutral labels and separate emulator output observation from physical validation.
- Emulator contract refinement: preserve ADC conversion readiness, shared MAP/BARO acquisition state, countdown progression by foreground calls (not assumed milliseconds), and the distinction between foreground and IC1/diagnostic sample consumers. No cycle-accurate timing or interrupt arbitration proof; do not infer full native lifecycle.

All nine available source variants now screened for the selected BARO/helper scope over MAIN-31/32. Remaining: full indirect ownership, native G state transitions and interrupt/ADC timing, physical pin/actuator mapping, AJ original ROM and B03/B04. No ASM/FLASH/calibration/XDF/CI/hardware changes. S01 OPEN.

## Family G shared ADC ownership and multiplexed destinations — S01-RING-MAIN-33 (2026-12-05)

Source pin b37f43f5a0fc81d0ce01a4e7db9a726fe200515d; G four bank blobs unchanged from MAIN-31/32. Static source/data review; no native CPU16 replay. Central register and B04 worklist reconciled first.

- Four-bank lexical scan of selected write/RMW instructions targeting named ADCTL1/ADCSTAT/PORTF0 registers gives 40 sites (18/0/21/1 by bank), of which 21 are ADC control writes and 19 PORTF0 writes. Nine named contexts: Reset, Isr_PIT, Isr_GPT_IC1, CamSensorMonitor, O2HeaterAdcSample, ReadAnalogInputs, Sub_2DB96, AdcStartF0, BusDataRequest. Counts are static sites, not runtime conversion counts or exhaustive indirect peripheral ownership.
- ReadAnalogInputs bank2:12835–12986 has separate masked acquisition regions and sequence-complete polling. Its first acquisition has three distinct publication outcomes: ordinary MAP raw, BARO sample, and no fresh pressure publication while the acquisition countdown remains pending. Do not equate countdown ticks to wall-clock milliseconds. ReadMap requires normal pressure acquisition state and a clear countdown, waits for conversion-zero completion, then publishes processed MAP and manifold vacuum; no new MAP publication on the gated return. IC1 also directly calls AdcStartF0, Sub_2DB96 and ReadMap (bank0:12952/13495/13606). PIT has a separate ADC start on a selected phase, subject to the heater-sampling gate. CamSensorMonitor and BusDataRequest have their own readiness loops; O2HeaterAdcSample performs two complete sequence acquisitions. A shared ADC model must distinguish sequence completion from first-conversion completion and record producer/consumer ownership; no proven missed conversion, interrupt timing, or physical settling claim.
- G multiplexed descriptor extraction: bank2 lines 12828–12830, final 40 bytes before 2C028; eight selector bytes and eight two-word destination pairs. Selector 0 resolves to BatteryTempRaw/AirTempRaw, selector 1 to CoolantRaw/AcSensorRaw, selectors 2–7 have zero selector and destination descriptors and bypass this extra acquisition. All four nonzero destinations match 00_equates.asm; none is BARO. Computed extraction covered all eight rows, not native execution. This excludes the specific ReadAnalogInputs descriptor-driven E,Z writer as a BARO producer, not all indirect writers. Reuse the method from 05269854 ADC-CCD-06, not its selector table or RAM addresses.
- Existing tools/cpu16sim.py explicitly documents its single-routine instruction-level scope without peripherals, interrupts or timing; tools/simtest.py does not by itself qualify shared ADC behavior. Existing HC11 ADC evidence is architecture-specific, reusable as methodology only. Native qualification should first isolate normal, pending and completed pressure acquisition outcomes; then exercise conversion-ready/stalled boundaries, IC1 sampling and gated return, the eight descriptor selectors, PIT/heater coexistence and cold/warm startup. Record actual accepted interrupts and conversion provenance separately from synthetic input schedules. Do not duplicate completed 854 tests. Physical pressure switching and actuator mapping remain unverified.

No ASM, FLASH, calibration, XDF, CI, emulator implementation or hardware changes. Remaining indirect RAM/peripheral owners, actual native timing, physical mapping, AJ original image and B03/B04 gates remain open. S01 OPEN.

## Family G ADC readiness and scheduler timebase — S01-RING-MAIN-34 (2026-12-05)

Source pin 10db59d7e9aff851b01b262c2f94bfc0a8b204e7. Reconciled six project histories, central register and B04 worklist; G bank blobs unchanged from MAIN-33. Static review plus abstract finite-domain enumeration, not CPU16 execution.

- G Reset programs PITR=7/PICR=0338 and GPT ICR=B340 (bank0:15966–15970,16056–16058), matching the nominal level-3 PIT/GPT configuration in the reference architecture document. IC1 and PIT entry both raise IPL bits with ORP 0060; selected foreground ADC regions use ORP 00E0 and release the mask after sampling. This supports nominal exclusion of same-level interrupts under ordinary mask semantics, not a proof of every nested path or actual acceptance order.
- G ordinary main-loop tail (bank0:17065–17072) waits for LoopTickCounter >=14, calls MeasureLoopTime and clears the counter before returning to L0DC50. PIT increments LoopTickCounter and PitTickCounter only after its O2HeaterSample gate. Nonzero heater-sampling state reaches the direct RTI tail before either increment or the ordinary ADC start. The ADC phase is post-increment low two bits 2 (bank0:11291–11306,11370–11372). With the reference 32768 Hz timebase the nominal PIT interval is 0.854492 ms, selected ADC phase spacing 3.417969 ms, and fourteen counted ticks 11.962891 ms; these are arithmetic reference values, not measured G durations. Pending IRQ service, execution overrun, heater gate and timer phase affect elapsed time. BARO acquisition countdown advances per foreground call; no fixed physical settling time established.
- IC1 early raw pressure path (bank0:13013–13018) waits for CCF0 before its pressure gate, whereas ReadMap (bank2:15470 onward) tests acquisition state before entering its CCF0 poll. A blocked ReadMap does not publish fresh MAP, but its caller subsequently invokes MapTpsFilters (bank0:13606–13608). Thus downstream computations may still run on retained values. Selected foreground acquisition waits for SCF; PIT and IC1 also initiate conversions. No proven conversion loss, interrupt deadlock, or physical failure.
- Abstract source-derived classification, 512 combinations of two acquisition flag values and 256 countdown values: foreground first pressure publication MAP 3/BARO 1/hold 508; gated event MAP admission 1/hold 511, conditional on conversion readiness and call reachability. A separate 512 combinations of PIT counter byte and heater zero/nonzero class: 256 normal counter advances, of which 64 select ordinary ADC start; 256 heater-gated skips. These are enumerated input classes of a simplified branch model, not native tests, independent oracle checks, reachable-state frequencies or complete scheduler trajectories. Preserve order of gating versus polling in future native fixtures and distinguish no-new-publication from stalled conversion.
- Existing architecture-specific CPU16 IRQ/peripheral evidence in the central register remains the preferred integration basis; the stock instruction-only cpu16sim.py alone is insufficient. No duplicate run counts. Full indirect BARO ownership, physical pressure switching/output mapping, native interrupt/ADC timing and continuous shutdown/rekey remain open.

No ASM, FLASH, calibration, XDF, CI, hardware or emulator implementation changes. S01/B04 OPEN.

## Cross-family MAP/TPS filtering and pressure sample coherence — S01-RING-MAIN-35 (2026-12-05)

Source pin 771bf7e57d5b1180e54e6daf5bbcbd06999b2ba4. Reconciled six project histories, central register and B04 worklist. G four bank blobs unchanged from MAIN-34. Static instruction/operand comparison only. The concurrently documented selected dynamic baseline reproduction is separate prior evidence; its 4340 fixture executions and 84/168 nominal RING inputs/executions are not new counts here. See s01-family-c-reset-shutdown.md for its exact scope and limitations.

- Nine MapTpsFilters bodies extracted from named entry through first RTS; 6 x 66 instructions (A 04887050, B 05293013AC, 854 05269854, C 05007038/05293148AA, D 05269833AH), 3 x 75 instructions (E 05269833AI, F 05293190AC, G 05032017AA). All nine have five lexical FilterWord calls. Normalize whitespace/comments and defined local labels by ordinal only. C pair match with operands retained, as do E/F. A/B/854/D share mnemonic order but not all operands. G shares E/F mnemonic order, not exact operands. E/F/G include an additional PurgeLoad-dependent rise coefficient path; no assumption of identical lookup contents/units or native behavior.
- Nine ReadMap bodies independently reviewed. Instruction counts in the above variant order: 37/38/37/35/35/37/37/37/43. All eight non-G entries immediately poll CCF0; G has two acquisition-state gates before polling and may return without a fresh pressure publication. D/E/F/G additionally publish the second scaled MAP result; G has an extra pressure-related admission input. All nine IC1 call sites have the same local ReadMap -> load nonzero mode -> MapTpsFilters -> MisfireMonitorEvent order, with no immediate freshness test between ReadMap and filter call. This establishes a G-specific conditional retained-sample path, not a demonstrated defect or a claim that all IC1 phases visit it.
- In G, foreground ReadAnalogInputs can update raw pressure/derived raw field while IC1 ReadMap separately publishes scaled MAP, optional history, alternate scale and manifold vacuum. BARO publication does not itself recompute manifold vacuum in the reviewed foreground pressure branch. Therefore distinguish raw sample provenance, scaled MAP age, BARO age, derived vacuum age and filter-history updates rather than assigning one timestamp to the whole group. A retained MAP may legitimately feed downstream processing; a stale-derived-value hazard is conditional, not independently demonstrated. No wall-clock age bound asserted.
- G MapTpsFilters (bank1:2941–3026) has separate zero/nonzero call modes: the foreground path (InputFilters) selects rise/fall coefficients and processes the slow coolant history gate; the event mode advances rise histories conditionally. G InputFilters has two lexical filter calls, one selected per invocation, with DecelLeanControl ordered differently by its mode. G FilterWord (bank0:14773 onward) performs an indexed word update; the three reviewed destinations resolve via 00_equates.asm to MAP, TPS and coolant history structures, not BARO. Direct history initialization/update sites also occur in Reset, selected IC1 startup branch and ThrottleClosedLearn. No claim that all indirect destinations globally have been resolved.
- Native validation should track distinct raw/processed/derived sample generations, filter-state updates, gated return versus actual conversion stall, normal versus pending pressure acquisition and repeated foreground/event calls on unchanged input. Use existing exact-ROM CPU16 evidence and frame/peripheral fixtures where applicable; no automatic claim of interrupt recognition or physical timing from the single-routine interpreter. No native CPU16 execution performed in this pass.

No ASM, FLASH, calibration, XDF, CI, emulator implementation or hardware changes. Full indirect RAM ownership, physical pressure/actuator mapping, native timing and B03/B04/S01 remain OPEN.
