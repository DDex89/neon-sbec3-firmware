# HighRpmTimer: source-level ownership and gate review (2026-12-04)

Research ID: SBEC3-stock/HIGH-RPM-TIMER-01. Pinned stock source: [8a5ad714cbfdbbc30a698b6714016178e5ba75c9](https://github.com/DDex89/neon-sbec3-firmware/tree/8a5ad714cbfdbbc30a698b6714016178e5ba75c9). Scope: 05269833AH (all four ASM banks plus equates), 04887050 (both ASM banks). Extends existing [ISR candidate inventory](isr_races.md), not a second inventory. No firmware, calibration, CI, hardware or machine replay changes.

## Direct symbolic references

| Image | CrankFlags2 | Timer 1 | Timer 2 |
| --- | --- | --- | --- |
| 05269833AH | $0ACC | $0ACE | $0AA7 |
| 04887050 | verify equate per image | $0350 | $0352 |

* [AH IC3](https://github.com/DDex89/neon-sbec3-firmware/blob/8a5ad714cbfdbbc30a698b6714016178e5ba75c9/src/05269833AH/bank0.asm#L10344-L10365): with bit 3 set, increments VssAA9 and clears bit 3 at $07D0; with bit 5 set and VehicleSpeed >= $78 clears bit 5. VssBusValue >= $7F then sets bits 5/4/3/2 ($3C), clears both timers and VssAA9. First accepted VSS pulse bypasses this section. VssBusValue comes from VssPulseIndex >> 1, not a calibrated speed limit directly. $07D0 compares an incremented counter, not the raw VSS period. Correct interpretation of existing annotation is therefore necessary.
* [AH PIT](https://github.com/DDex89/neon-sbec3-firmware/blob/8a5ad714cbfdbbc30a698b6714016178e5ba75c9/src/05269833AH/bank0.asm#L10492-L10535): HighRpmTimerPit runs on the odd PitTickCounter path, unless O2HeaterSample bypasses it. The routine [at $2D9F8](https://github.com/DDex89/neon-sbec3-firmware/blob/8a5ad714cbfdbbc30a698b6714016178e5ba75c9/src/05269833AH/bank2.asm#L15163-L15189) requires bit 7 set (IC1 reference event) and bit 6 clear. EngineRpm < $1900: INCW timer 1, set bit 1. Otherwise set bit 6, multiply timer 1 by 18 or saturate at $FFFF for input >= $0E39, clear bit 1. No PIT write to timer 2. Bit 7 is set by IC1 and not cleared by this routine.
* [AH foreground](https://github.com/DDex89/neon-sbec3-firmware/blob/8a5ad714cbfdbbc30a698b6714016178e5ba75c9/src/05269833AH/bank0.asm#L16339-L16365): both CCD/PCI paths join the MainLoop call to HighRpmTimerUpdate. The generated Called from EquipmentInit comment is less precise than the actual MainLoop label. [Update $2DA3C](https://github.com/DDex89/neon-sbec3-firmware/blob/8a5ad714cbfdbbc30a698b6714016178e5ba75c9/src/05269833AH/bank2.asm#L15192-L15220): bit 5 set -> INCW timer 1; otherwise bit 4 set -> LDD/LSRD/LSRD/ADDD/STD and clear bit 4. Timer 2 follows the same pattern with bits 3 and 2. No saturation in this foreground arithmetic. Stall path CalcEngineRpm clears timer 1 and CrankFlags2 ([lines 14925–14967](https://github.com/DDex89/neon-sbec3-firmware/blob/8a5ad714cbfdbbc30a698b6714016178e5ba75c9/src/05269833AH/bank2.asm#L14925-L14967)).
* [04887050 IC3](https://github.com/DDex89/neon-sbec3-firmware/blob/8a5ad714cbfdbbc30a698b6714016178e5ba75c9/src/04887050/bank0.asm#L7744-L7765), [PIT/update](https://github.com/DDex89/neon-sbec3-firmware/blob/8a5ad714cbfdbbc30a698b6714016178e5ba75c9/src/04887050/bank1.asm#L3252-L3304) show the same structural flag and timer accesses. Do not transfer exact ROM timing or calibration reachability.

## Separate candidate interleavings

For timer value T, ordinary foreground update is T+floor(T/4) modulo 65536. IC3 reset after first LDD and before ADDD yields floor(T/4) if ADDD reads zero; after ADDD and before STD yields stale T+floor(T/4). IC3 reset after STD but before BCLR can lose newly asserted pending bit (4 or 2) even if the numerical reset survives. In each case precondition: foreground has already passed its bit 5/3 clear and bit 4/2 set tests, then an accepted IC3 enters the $7F branch and reasserts $3C. These are instruction-order candidates, not demonstrated stock trajectories. PIT timer 1 increment between reads may enter the second operand, but after ADDD/before STD the increment is lost; PIT threshold multiply/saturate has analogous overwrite/mixed-value cases. No PIT timer 2 candidate. Actual interrupt acceptance at each boundary and whether VSS pulse timing can meet the rearm conditions remain to be verified. Do not classify all cases as equivalent or patch them together.

## Consumers and limiter distinction

AH direct symbolic scan found no other numerical timer consumers in the four banks. CrankFlags2 bit 1 is a distinct control signal: [AsdRelayCheck $21D82](https://github.com/DDex89/neon-sbec3-firmware/blob/8a5ad714cbfdbbc30a698b6714016178e5ba75c9/src/05269833AH/bank2.asm#L2314-L2348) skips the running-engine diagnostic branch; [SciPitService $33048](https://github.com/DDex89/neon-sbec3-firmware/blob/8a5ad714cbfdbbc30a698b6714016178e5ba75c9/src/05269833AH/bank3.asm#L4210-L4238) skips its normal service branch (also separately gated by diagnostic/PCI flags); [QspiOutputStatus $38068](https://github.com/DDex89/neon-sbec3-firmware/blob/8a5ad714cbfdbbc30a698b6714016178e5ba75c9/src/05269833AH/bank3.asm#L8470-L8508) skips output status comparison/reporting after updating OutputStatusWord. On 04887050 the direct bit-1 readers are QspiOutputStatus, AsdRelayCheck and ObdRequest (bank1 lines 5681, 15714, 20176), not the same SCI routine as AH. A numerical timer overwrite does not by itself overwrite bit 1. No direct numerical link to rev limiter proved. The $1900 test must not be relabeled as a hard fuel/spark cut. Indirect pointers, diagnostic memory exposure and actual limiter path remain open.

## Next work / reuse

Use existing stock CPU16 emulator / IRQ infrastructure, no new parallel simulator. Replay with interrupts at first LDD, ADDD, STD and BCLR; exercise VSS $7E/$7F, speed $77/$78, VssAA9 $07CF/$07D0, RPM $18FF/$1900, PIT phase and O2HeaterSample bypass. Separate synthetic forced-state replay from a complete legal VSS/reference trajectory, actual masks and calibrated engine configurations. Monitor timer values, flags 4/2, bit 1 consumers and limiter outputs independently. Establish per-ROM indirect accesses and RAM aliases before any modification. No fix approved.

## Follow-up: bounded VSS producer, indirect aliases and mask gates (2026-12-04)

Research ID SBEC3-stock/HIGH-RPM-TIMER-02. Pinned [AH source revision](https://github.com/DDex89/neon-sbec3-firmware/tree/3cef952f65967aa433ea2de095be1f149116e3f5) (source-only). Reuses the prior 128 KiB [RAM ownership inventory](ram-map-128k.md) and [SCI/PIT latch tests](sci-obd-128k.md); those A/B results cannot close the AH pointer inventory.

### VSS threshold feasibility (conditional bound)

The missing producer of VssPulseIndex ($F8AB2) is the indexed byte increment inside [PeriodChangeTrack](https://github.com/DDex89/neon-sbec3-firmware/blob/3cef952f65967aa433ea2de095be1f149116e3f5/src/05269833AH/bank0.asm#L13757-L13810). When X=$8AB2 (XK=F), STAA $00,X increments it by at most one per call, saturating at FF; STAA $01,X updates the adjacent VssBusValue. The two call sites using this base are IC3 (bank0 lines 10314–10326) and CalcVehicleSpeed (bank2 lines 14642–14647). IC3's first accepted pulse clears the index and bypasses timer reset; each subsequent pulse updates the index, publishes index >> 1 into VssBusValue and clears the index. The $7F timer reset therefore requires index >= $FE at that IC3 sample.

[CalcVehicleSpeed](https://github.com/DDex89/neon-sbec3-firmware/blob/3cef952f65967aa433ea2de095be1f149116e3f5/src/05269833AH/bank2.asm#L14627-L14675) tests index >> 1 against stock VssPeriodMin=$1E ([bank0 constant](https://github.com/DDex89/neon-sbec3-firmware/blob/3cef952f65967aa433ea2de095be1f149116e3f5/src/05269833AH/bank0.asm#L10023-L10032)). With either low VssFlags bit present it calls [VssStore](https://github.com/DDex89/neon-sbec3-firmware/blob/3cef952f65967aa433ea2de095be1f149116e3f5/src/05269833AH/bank2.asm#L14728-L14750), which disables IC3 during reset, clears index and first/second pulse bits; it sets VssBusValue to $7F but IC3 recomputes that byte from index before its own threshold test. Under intact pointer/flag state, after a first accepted pulse and with each foreground check completing normally, index cannot persist above 59: the next foreground increment reaches at most 60, and an accepted subsequent IC3 before the reset can add at most one more before sampling/clearing. Thus a conservative conditional bound at the IC3 sample is 61 (published value <=30), far below 127. A starved foreground does not itself supply extra increments; IC3 clears the index. Reset seeds index and bus value with FFFF, so initial/warm entry and retained flag premises need separate proof. Full indirect writers, disrupted flag state, asynchronous ISR admission, and actual initial trajectories remain open; this is a conditional source proof, not a full vehicle trace or a proof that every race is unreachable.

Consequently the IC3 rearm/reset candidates in the prior section and the foreground RMW pending bits 4/2 require special scrutiny: in a clean post-stall state with no other producer, the reviewed normal VSS path cannot set them under the above premises. The PIT-only timer 1 path remains possible independently. Do not treat forced index FE or forced pending flags as proof of stock reachability.

### Scoped indirect domain and limiter publication

All seven PeriodChangeTrack call sites were checked for fixed X/Y bases. X=$8AAC/$8AB2 (IC3 and CalcVehicleSpeed), $8866 (IC4OC5 and CamSignalCheck), $8ABC (CalcEngineRpm); normal indexed writes X+0/X+1 and Y+0, indexed read X+4..5. Y=$84F0 in the ISR paths or $80F0 in foreground. No overlap with timer words $F8AA7–AA8/$F8ACE–ACF or CrankFlags2 $F8ACC. PeriodChangeTrack2 has additional direct CrankPeriodWork and PeriodChangeAD9 updates only on its reviewed X=$8ABC branch. Nearby fixed aliases: CrankPeriodDelta X=$8AC0 accesses $F8AC0–AC1 (and Y=$8DA3); VssPulseCalc Y=$8AAD/$8AB3 reads up to Y+2; RingFindLatest X=$8AD0/B=4 reads the four-word ring under intact scratch state, not the timer words. The explicit AH DiagWriteRamByte service destination domain is $F8700–$F87FF, distinct from these timers; other diagnostic/pointer paths not closed.

[FuelCutControl](https://github.com/DDex89/neon-sbec3-firmware/blob/3cef952f65967aa433ea2de095be1f149116e3f5/src/05269833AH/bank1.asm#L60-L254) does not directly read these timers/CrankFlags2. It compares EngineRpm high byte and selected RevLimit constants, VehicleSpeedCoarse and relevant fuel-mode flags. Its final CollectBits ($0C4E8) uses fixed ROM map $7513: eight offsets $0773,$0773,$0856,$0770,$0772,$0000,$0000,$0000 (decoded from bank0 data following map 28). No timer or CrankFlags2 read through this specific E,Z path. This is a scoped direct/indirect negative result, not a full spark or cut dependency closure.

### Interrupt and diagnostic qualification

The existing [ISR inventory](isr_races.md) gives nominal GPT/PIT IPL3, foreground IPL0. In AH the HighRpmTimerPit call is on the odd PIT branch; the known ChargeControl/IacSetTarget mask-lowering call is on an even branch which skips the timer helper. Do not transfer that PIT-tail nesting mechanism into the timer helper without proving another mask-lowering predecessor (including odd-branch valve calls). PCI foreground path QspiCheck ends ANDP #$FF1F; BusEepromWrite preserves CCR around its critical section, and the following HighRpmTimerUpdate contains no mask changes. This establishes a source-level IPL0 predecessor for the PCI route, not physical IRQ arrival or a full CCD predecessor proof.

CrankFlags2.1 is a historical latch, not a live RPM predicate after bit 6 sets; existing A/B tests report 82/C0/C0 for below/at/below threshold. Bit 7 is not cleared on each PIT check. AH AsdRelayCheck tests bit 1 specifically on the engine-not-turning branch (clarifies earlier wording); SCI/PIT and QSPI gates retain their prior qualified descriptions. No new emulator/hardware/CI execution.

Next: establish initial/retained VssFlags state, other computed writes to VssPulseIndex/CrankFlags2, exact CCD predecessor and odd PIT mask chain, then use existing emulator for accepted interrupt boundary and complete VSS trajectories. Do not patch timer arithmetic merely on a forced-state counterexample.

## Follow-up: reset seed, abstract VSS invariant and stock IRQ gates (2026-12-04)

Research ID SBEC3-stock/HIGH-RPM-TIMER-03. Source revision [2c3e13d67a8b4ad9087fe00f0a57acc67f1081ea](https://github.com/DDex89/neon-sbec3-firmware/tree/2c3e13d67a8b4ad9087fe00f0a57acc67f1081ea). Extends -02 and uses existing A/B latch evidence; no duplicated machine tests.

### Reset and initial flags

[Reset](https://github.com/DDex89/neon-sbec3-firmware/blob/2c3e13d67a8b4ad9087fe00f0a57acc67f1081ea/src/05269833AH/bank0.asm#L15533-L15600) starts the warm clear at X=$82EE, cold clear at $8050 (after EEPROM/default initialization); TZX sets XK=F. Both clear words through $F8FFE/$F8FFF. Thus $F8AA7–AA8, $F8ACE–ACF, $F8ACC, $F8AB2–AB3 and $F8C32 are in volatile cleared RAM, not the retained checksum domain ([NvChecksum](https://github.com/DDex89/neon-sbec3-firmware/blob/2c3e13d67a8b4ad9087fe00f0a57acc67f1081ea/src/05269833AH/bank0.asm#L14089-L14109), bytes $F800A–F82ED). The [common seed](https://github.com/DDex89/neon-sbec3-firmware/blob/2c3e13d67a8b4ad9087fe00f0a57acc67f1081ea/src/05269833AH/bank0.asm#L15800-L15826) sets VssFlags bit 4, index/bus word FFFF. These are the values at the reviewed initialization points, not guaranteed at MainLoop entry after IRQs enabled. Reset starts IPL7 and explicitly drops the mask after clearing timer flags (bank0 around 15999–16030); no claim that peripherals cannot latch pending input during reset.

First accepted IC3 pulse with low two VssFlags bits clear sets bit 0 and clears index, bypassing its timer-reset path. The direct symbolic/word-lane scan of all four banks found no additional ordinary direct writers of VssFlags $0C32; IC3 bit/byte updates preserve low bits once established (AND #1F, AND #EF, ADD #20); foreground VssStore clears them, SriMileageStore clears bit 2 only. Reset and first-pulse seeds close the earlier retained-RAM concern for this stock clear path; other computed writers, unusual reset/trap paths and boot helper clobbers remain open.

### Abstract state reachability check

An exhaustive finite-state traversal of a deliberately over-approximated source-level model (not CPU16 execution) starts at (index=255, low VssFlags=0, phase=0). State=(n,f,p), p=0 before foreground increment, 1 before compare, 2 before low-flags check, 3 before VssStore. Each transition:
- Accepted IC3 at any phase: if f=0, next (0,1,p) without sampling; otherwise sample min(255,n+d) for d in {0,1}, then (0,3,p).
- p=0: nondeterministic zero or one saturating foreground increment, then p=1.
- p=1: if floor(n/2)>=30 then p=2 else p=0.
- p=2: if f!=0 then p=3 else p=0.
- p=3: atomically clear n and f, return p=0 (IC3 excluded during actual VssStore critical interval).

Breadth-first enumeration: **958 reachable states, 2542 enumerated transitions including repeats, maximum subsequent IC3 sample 61**; witness state (60,1,1), increment 1. No sample >=254, the required $7F after shift. Allows arbitrary accepted IC3 at every modeled foreground phase, including just before VssStore; no timing or frequency assumption, no imposed bound on starvation between steps. Initial FF is handled by the first-pulse branch. This corroborates -02 under the model premises (only reviewed writers, coherent pointers/flags, no nested same-source IC3 or reentrant foreground, atomic abstract substeps). It is not an exhaustive machine-state proof, a physical VSS trajectory or a result for any other ROM. Seeded pending flag or externally corrupted index tests remain useful negative controls, not stock evidence.

### Stock options and IRQ scope

Stock AH Options032E=$40 (CCD), Options0335=$08 (neither tuning valve bit 5 nor bit 7 enabled); see [option bytes](https://github.com/DDex89/neon-sbec3-firmware/blob/2c3e13d67a8b4ad9087fe00f0a57acc67f1081ea/src/05269833AH/bank0.asm#L306-L322). Thus the odd PIT branch has neither MtvTiming nor TuneValve2Control on this calibration. EmptyHook is RTS; SciLogReceive precedes the phase selection and has no explicit IPL instruction in its reviewed body. Isr_PIT raises IPL3; HighRpmTimerPit contains no mask changes. The known ChargeControl/IacSetTarget IPL drop is on a different even phase. Under nominal accepted PIT entry and intact context, IC3 nominal IPL3 cannot preempt the reviewed odd timer helper. This does not rule out PIT preempting foreground or other higher-priority sources. No accepted-machine IRQ replay.

CCD no-frame path [CcdReceive](https://github.com/DDex89/neon-sbec3-firmware/blob/2c3e13d67a8b4ad9087fe00f0a57acc67f1081ea/src/05269833AH/bank3.asm#L67-L80) returns directly at $3052C if both buffer flags clear; BusEepromWrite returns without changing IPL when no request is pending. SwitchBitsCollect and EepromWriteQueue save/restore CCR, QspiOutputStatus has a saved-mask early exit and EepromWriteService has no-request return. Hence quiet stock CCD predecessor preserves incoming IPL0 into HighRpmTimerUpdate; busy/frame-processing predecessors and actual acceptance remain open. Do not mistake previous PCI branch evidence for the actual stock choice.

### Cut semantics delta

AH SparkEventCalc tests FuelModeFlags2.7 at $1E370 and selects spark start-ramp behavior ([bank1 lines 15717–15755](https://github.com/DDex89/neon-sbec3-firmware/blob/2c3e13d67a8b4ad9087fe00f0a57acc67f1081ea/src/05269833AH/bank1.asm#L15717-L15755)); FinishFuelPulse tests the same flag for deceleration scaling ([2185–2225](https://github.com/DDex89/neon-sbec3-firmware/blob/2c3e13d67a8b4ad9087fe00f0a57acc67f1081ea/src/05269833AH/bank1.asm#L2185-L2225)). Neither is evidence of HighRpmTimer directly imposing a spark cut. FuelCutControl uses distinct RPM/speed flags and the already-reviewed fixed CollectBits map. Full event inhibit/physical output audit remains separate.

Next: prioritize remaining AH computed writes that could violate the VSS invariant, actual foreground/ISR mask path and full native execution with legal VSS/CKP sequence. Do not patch merely on a forced timer RMW scenario. No firmware/calibration/CI/hardware changes.

## Follow-up: AH indirect write inventory and first domain closure (2026-12-04)

Research ID SBEC3-stock/HIGH-RPM-TIMER-04. Pinned [source revision](https://github.com/DDex89/neon-sbec3-firmware/tree/c833b01b1ccbb82d3628d31e1785fae7bcfe37cf). Registry checked before work; A/B computed-store inventory remains separate, as do P05269854 GPT and ReCore Q4. No new machine execution.

### Initial source inventory

All four 05269833AH ASM banks scanned after removing semicolon comments, grouping by most recent non-local named label. Syntactic filter: instruction mnemonic ST(AA|AB|D|E|X|Y|Z|S|ED), CLR/INC/DEC/BSET/BCLR/COM/NEG (with optional W), AS/LS/RO(L|R) (optional W), MOVB/MOVW, with operand text containing X/Y indexed or E,Z. Counts: bank0 79, bank1 217, bank2 185, bank3 194; total 675 candidate source lines. Not an instruction-decoder-derived complete write inventory: MOV source/destination and widths need normalization, implicit stack writes and nonmatching addressing modes are outside this scan; labels are textual groups, not full call graphs. Existing tools/isr_races.py and A/B RAM evidence should be reused for final coverage.

### Reviewed new domains (26 source sites)

All ranges below assume coherent stock Z=$F8000 and bank registers, intact scratch/stack and reviewed predecessor; word stores include both lanes. Targets are $F8AA7–AA8, $F8ACC, $F8ACE–ACF, $F8AB2–AB3 and $F8C32.

| Source | Sites | Effective destination / gate |
| --- | ---: | --- |
| [IC1 compare stores](https://github.com/DDex89/neon-sbec3-firmware/blob/c833b01b1ccbb82d3628d31e1785fae7bcfe37cf/src/05269833AH/bank0.asm#L12076-L12518) | 10 | E from ROM Y=$A010 or $A017 plus 5, actual descriptor words $7916/$7918, Z-relative writes $FF916–917 or $FF918–919 (TOC2/3). Table bytes immediately before JumpTable_0A01E. |
| [IC1 indexed SparkOcTime update](https://github.com/DDex89/neon-sbec3-firmware/blob/c833b01b1ccbb82d3628d31e1785fae7bcfe37cf/src/05269833AH/bank0.asm#L12605-L12629) | 2 | E=0/1, XK=F, X=$8085; $F8085–8086. |
| [OC4](https://github.com/DDex89/neon-sbec3-firmware/blob/c833b01b1ccbb82d3628d31e1785fae7bcfe37cf/src/05269833AH/bank0.asm#L10960-L11038) | 1 | X=$F91A with XK=F, $FF91A–91B; subject to intact X across GetSparkAdvance. |
| [IC4OC5](https://github.com/DDex89/neon-sbec3-firmware/blob/c833b01b1ccbb82d3628d31e1785fae7bcfe37cf/src/05269833AH/bank0.asm#L11350-L11390) | 1 | Y=$886E, E=0..CylinderCount-1, stock 4 -> $F886E–8871, subject to intact Temp4FC. Options0337=$14 excludes this event path in stock. |
| [CcdTransmit](https://github.com/DDex89/neon-sbec3-firmware/blob/c833b01b1ccbb82d3628d31e1785fae7bcfe37cf/src/05269833AH/bank3.asm#L529-L548) | 3 | Y bases $8990/$8996/$899C, offsets 0..3. |
| [Irq4BusHandler](https://github.com/DDex89/neon-sbec3-firmware/blob/c833b01b1ccbb82d3628d31e1785fae7bcfe37cf/src/05269833AH/bank3.asm#L1163-L1254) | 1 | Entry index guard B<6, Y=$89A2/$89A8; $F89A2–89AD. |
| [Irq2BusHandler](https://github.com/DDex89/neon-sbec3-firmware/blob/c833b01b1ccbb82d3628d31e1785fae7bcfe37cf/src/05269833AH/bank3.asm#L1316-L1328) | 3 | Fixed Y=$89A2/$89A8, three words, $F89A2–89AD. |
| [BusTxQueue](https://github.com/DDex89/neon-sbec3-firmware/blob/c833b01b1ccbb82d3628d31e1785fae7bcfe37cf/src/05269833AH/bank3.asm#L968-L995) | 2 | B=0,6,12,18,24,30, E=$097E+B; two words at E/E+2, envelope $F897E–899F. |
| [BusTxByte](https://github.com/DDex89/neon-sbec3-firmware/blob/c833b01b1ccbb82d3628d31e1785fae7bcfe37cf/src/05269833AH/bank3.asm#L1051-L1115) | 2 | Fixed Y bases $89A2/$897E/$8984/$8990/$8996, 3 word iterations, writes offsets 0..11, envelope $F897E–89AD. |
| [SciInterrupt](https://github.com/DDex89/neon-sbec3-firmware/blob/c833b01b1ccbb82d3628d31e1785fae7bcfe37cf/src/05269833AH/bank3.asm#L4588-L4615) | 1 | E=$0A35+count for count 0..6; otherwise E=$0A3B, $F8A35–8A3B. |

No intersection with target bytes in these scoped domains. Important near-alias: an unbounded 8-bit offset from CCD base $89A8 could reach $F8AA7 exactly. The native IRQ4 CMPB #$06 / LBCC guard excludes that case even with a corrupted count byte (provided branch/register context remains intact). This is stronger than simply observing the nominal buffer size. The SCI count similarly has explicit saturation of the destination.

### Calibration exclusion and unresolved paths

The PIT call to PciPitTick is gated by Options032E.2 ([bank0](https://github.com/DDex89/neon-sbec3-firmware/blob/c833b01b1ccbb82d3628d31e1785fae7bcfe37cf/src/05269833AH/bank0.asm#L10540-L10556)); stock $40 selects CcdTransmit. The 88 syntactic PciPitTick sites therefore need not be treated as active through this PIT edge, but other callers and modified configurations need separate proof. Do not subtract these or previous audits from 675 as a definitive outstanding count before decoded-address deduplication.

Special service paths such as SciSecurityReceive and diagnostic execution are not assumed to be ordinary buffer writes. Stack-derived stores, scratch corruption, descriptor-selected monitor stores and indirect helper callees still require bounds. In particular the earlier A/B RAM proof does not establish the AH domains. The conditional VSS invariant is strengthened for the reviewed GPT/CCD/SCI domains, not universally closed. No ROM, calibration, hardware or CI changes.

## Follow-up: ISR helpers and diagnostic scratch ownership (2026-12-04)

Research ID SBEC3-stock/HIGH-RPM-TIMER-05. Source [700804fa6c727594b1ce6d10b534d0548b2185fa](https://github.com/DDex89/neon-sbec3-firmware/tree/700804fa6c727594b1ce6d10b534d0548b2185fa). Registry checked first: FCC O2 work and P05269854 Q4 are independently owned; A/B [RAM](ram-map-128k.md) and [SCI](sci-obd-128k.md) evidence reused as methodology, not transplanted addresses.

### Additional bounded source sites

All domains below use stock Z=$F8000, intact banks, registers and reviewed caller context; not machine execution. The count refers to distinct textual sites in the -04 inventory, not dynamic executions.

| Source | Sites | Domain |
| --- | ---: | --- |
| [RpmEventFilterUpdate](https://github.com/DDex89/neon-sbec3-firmware/blob/700804fa6c727594b1ce6d10b534d0548b2185fa/src/05269833AH/bank0.asm#L13026-L13061) | 2 | Y=$8D80/$8D88, words at +0/+6; $F8D80–D81,D86–D89,D8E–D8F (disjoint word pairs). |
| [FilterWord](https://github.com/DDex89/neon-sbec3-firmware/blob/700804fa6c727594b1ce6d10b534d0548b2185fa/src/05269833AH/bank0.asm#L14066-L14083) | 1 | Five [MapTpsFilters calls](https://github.com/DDex89/neon-sbec3-firmware/blob/700804fa6c727594b1ce6d10b534d0548b2185fa/src/05269833AH/bank1.asm#L2815-L2889) select X=$8A7C/$8A70/$8A68, XK forced F, writes two bytes at base. IC1 explicitly A=$55 selects nonzero branch, no IPL drop in that branch. |
| [EventCounters](https://github.com/DDex89/neon-sbec3-firmware/blob/700804fa6c727594b1ce6d10b534d0548b2185fa/src/05269833AH/bank0.asm#L14296-L14335) | 2 | 11 ROM descriptor byte destinations 07B2,07B3,0769,07EC,0C47,0777,05B2,0B2E,07A0,0D3F,0D41; final word $079E–079F. |
| [KnockSample](https://github.com/DDex89/neon-sbec3-firmware/blob/700804fa6c727594b1ce6d10b534d0548b2185fa/src/05269833AH/bank1.asm#L16775-L16821) | 2 | AH Options032A=$80 selects $1F3FA table, first four entries 01,00,02,03; CylinderIndex 0..3 -> $F8DAC–DAF; broadcast loop same four bytes (Options0339=$48 does not set bit4). Invalid cylinder index not closed. |
| [KnockCylinderRetard](https://github.com/DDex89/neon-sbec3-firmware/blob/700804fa6c727594b1ce6d10b534d0548b2185fa/src/05269833AH/bank1.asm#L16894-L16947) | 2 | 19 RPM rows $23A9–23CD, Y starts $802B and advances one per row; $F802B–803D. |
| [ReadAnalogInputs](https://github.com/DDex89/neon-sbec3-firmware/blob/700804fa6c727594b1ce6d10b534d0548b2185fa/src/05269833AH/bank2.asm#L12745-L12777) | 2 | E=Count3s word &7, ROM mux byte $2C000+E, descriptor pairs $2C008+4E; decoded nonzero destinations $F8A59,A61,A6C,A87. Zero destination skipped. |
| [ClearFaultHistoryAndCurrentState](https://github.com/DDex89/neon-sbec3-firmware/blob/700804fa6c727594b1ce6d10b534d0548b2185fa/src/05269833AH/bank2.asm#L5412-L5430) | 2 | Byte clear $F8122–814C and $F8500–8523, no target overlap. |
| [MisfireCylMarkByte/Word](https://github.com/DDex89/neon-sbec3-firmware/blob/700804fa6c727594b1ce6d10b534d0548b2185fa/src/05269833AH/bank2.asm#L11270-L11322) | 2 | All three MisfireCount callers set Y=$861E/$8638/$8612 with YK=F; writes only Y+0. |
| [UpdateDriveFlags/IncSaturate](https://github.com/DDex89/neon-sbec3-firmware/blob/700804fa6c727594b1ce6d10b534d0548b2185fa/src/05269833AH/bank0.asm#L14240-L14290) | 5 | Fixed bases $F8C49,$F8A4E,$F8543,$F86C8,$F8A4F. |
| [ObdSciRequest checksum](https://github.com/DDex89/neon-sbec3-firmware/blob/700804fa6c727594b1ce6d10b534d0548b2185fa/src/05269833AH/bank3.asm#L3139-L3181) | 1 | E=$0A24+ObdRequestIndex. Direct ObdRequestIndex producers: fixed $0A in ObdPciRequest and common L32B3E return with lengths 4,6,7,8,9,10. Under intact length publication, $F8A28/A2A–A2E. No local range check at checksum store: corrupted length would expand the mathematical domain through $F8B23 and could overlap target bytes; other computed length writers remain open. |

Total 21 additional scoped sites. None of the reviewed nominal domains overlaps the timer/VSS target bytes. The last checksum store is conditional on length integrity, not an unconditional exclusion. The table is not a global address ownership proof.

### AH diagnostic scratch conflict: distinct call chain and count

AH Scratch0/Scratch1 word is $F80F0–F80F1, not A/B $F81F0. In AH [MonitorFlagsClear](https://github.com/DDex89/neon-sbec3-firmware/blob/700804fa6c727594b1ce6d10b534d0548b2185fa/src/05269833AH/bank2.asm#L5826-L5838) does not call ObdRecordFlags. The odd PIT -> SciPitService -> ObdSciRequest -> ObdRequest clear branch at $327EA instead calls ClearFaultHistoryAndCurrentState, [ObdClearCodes](https://github.com/DDex89/neon-sbec3-firmware/blob/700804fa6c727594b1ce6d10b534d0548b2185fa/src/05269833AH/bank2.asm#L832-L899), then MonitorFlagsClear. ObdClearCodes calls [ObdRecordFlags](https://github.com/DDex89/neon-sbec3-firmware/blob/700804fa6c727594b1ce6d10b534d0548b2185fa/src/05269833AH/bank2.asm#L1275-L1314), whose 16-row loop clears Scratch0 then increments it to $10. Subsequent reviewed direct instructions in ObdClearCodes and MonitorFlagsClear do not restore Scratch0. Prior A/B evidence leaves $0D and uses a different helper edge. Do not duplicate or generalize the A/B result.

Two live-pointer candidates:
- [MaxStore](https://github.com/DDex89/neon-sbec3-firmware/blob/700804fa6c727594b1ce6d10b534d0548b2185fa/src/05269833AH/bank3.asm#L14865-L14908) saves X in Scratch0, adjusts X by cell index, conditionally writes, reloads X. Normal bases $805A/$806D; stock cells 12/3/5, loop 0..15. Synchronous domain $F805A–8069 / $F806D–807C. If the diagnostic path interrupts after save and before reload, Scratch0 high byte becomes $10, yielding restored X=$105A/$106D under unchanged XK=F. The corrupted address is outside reviewed internal RAM; no hardware behavior asserted. Subsequent MaxStore call could use the bad base. This is not a direct timer alias.
- [ObdFaultProcess](https://github.com/DDex89/neon-sbec3-firmware/blob/700804fa6c727594b1ce6d10b534d0548b2185fa/src/05269833AH/bank2.asm#L229-L259) saves Y in Scratch0 and later reloads before BCLR/BSET at Y+0; diagnostic overwrite gives high byte $10 instead of the intended RAM base. Subsequent gates, descriptor reachability and liveness still need checking.

PIT clear requires SCI admitted gates (CCD, CrankFlags2.1 clear, no diagnostic pulse/PCI exclusion, battery threshold, appropriate SCI state and received frame); ObdSciRequest checks age/count/checksum/header; clear branch checks RefPeriod high byte >$30 and count=5. The documented A/B overlap is not proof of an accepted AH IRQ at either live save. AH CalcEngineRpm lowers IPL at $2D69A before the stall/PurgeReset path, so the path merits exact-ROM replay. Do not label a confirmed field defect. Separate diagnostic ownership issue from the conditional VSS invariant. No patch, native execution, CI or hardware performed.

Next: verify AH descriptor rows and actual IRQ acceptance for Scratch0, complete stack-derived and remaining ISR helper domains, then check length/descriptor producer integrity. Reuse existing CPU16 emulator and A/B fixtures with AH-specific addresses and guards.
