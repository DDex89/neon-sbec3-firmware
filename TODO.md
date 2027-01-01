# Backlog — original SBEC3 firmware

Open tasks on the analysis of the stock firmware: names, bits, tables, routines and documentation.
Improvements (Spark V2, DinoFuel, OBD backports, a newer firmware as a base) stay in the ReCore TODO.
Tasks of the Codex groups are kept in ECU-Test-Bench `TODO.md`.

Moved from the ReCore TODO on 2026-12-21 (owner decision). The "Documentation audit checklist
(TODO 118–120)" sections in the subsystem documents refer to ReCore TODO lines 118–120, the
cross-project documentation audit that stays there.

## Names and bits

- [x] Names left disputed by the aligned-code probe, resolved from each image's code (2026-12-22): C $05AC
  KnockSensorSignalMin with the A/B knock lookup names on C; C $00BA/$00BB MonStatusO2Resp1/2 (corrected from the monitor table; first kept as Sensor1/2 by mistake); IoDriver6E /
  IoOcChan0 / IoDriver6C / IoPurgePwmA-B placed on A/B/C/05269854; C IdleMonTimer ($02D1); C
  ObdPriorFailSwitch/O2 ($00B5/$00B6), SwitchMonFlags kept. Details:
  [stock-128k-symbol-review.md](docs/en/stock-128k-symbol-review.md), "Names carried by aligned code".
- [x] Meaning of O2TestFlags bit 2 (warm O2 no-activity test, confirmation phase) and EgrMonFlags bit 1 (failed
  EGR monitor result latched for the drive cycle) on families A/B; O2ResetFlags bits 7-0 as well (2026-12-22).
- [x] ControlFlags943 bit 5 on family B: the TCC lock-up bit, as on A (same code) (2026-12-22).
- [x] 05269833AH: $065B/$065C are ObdRec65B/Tcc65C; LdpFlags3 stays (the reference's extra
  LdpPurgeTestFlags test is absent here); the shifted-layout and unused bits reported by
  `tools/flag_xref.py --all` have hand texts in annotations/hand/05269833AH/bits.json (2026-12-22).
- [x] The three unnamed family B routines: GptRegisterCheck3 ($0DCB0), MilLampRefresh ($1E638; also A
  $1BCFA, formerly EmptyHook1BCFA, and C $19E9A) and ObdMonitorAllEntry ($1F6A6) (2026-12-22).
- [x] O2SparkTrimCalc on A/B: the raw address is O2SparkTrimTablePtrs, a pointer table to the four
  O2 spark trim tables; named, and caltables.py follows such pointer tables (2026-12-22). This also
  covers four of the 28 manifest tables of the 05269854 XDF candidate ($1A50-$1A7A).

## Audits

- [x] Pre-bench model work for the ReCore gates a-e (2026-12-23, owner request "everything up to the bench
  test"). `tools/cpu16_cycles.json` (CPU16RM Table 6-36, 842 opcodes) and `tools/cpu16_timing.py` (cycles,
  program accesses of change-of-flow instructions, operand word accesses, one wait state on the flash and
  CS2, interrupt entry 22 clocks; self-test in CI); `crank_cam_fixture.py --timing rm` (the default rough
  model is unchanged: `--check` 0 of 120 runs differ) with interrupt recognition after the first handler
  instruction, IC1 delay and overruns, masked windows per context, nesting and the lowest SP. Results:
  [irq-timing.md](docs/en/irq-timing.md) (no IC1 overrun after sync, IC1 service chain margin at least 276 us at
  7200 rpm, lowest SP $F87AC, no nesting), [pit-tail.md](docs/en/pit-tail.md) (stock IacChargeStep y = 0: no
  tail; with y = 8 forced the PIT ran up to 893/899 us with IC1 nested and a second PIT nested on both ROMs;
  at 16.000 MHz, 2026-12-24: up to 885 us against a 896 us period, no second PIT),
  [spark-events.md](docs/en/spark-events.md) (edges follow SparkAdvanceD11 + the 60-count lead within
  -0.13..+0.07 degrees, dwell $109A counts; edge cases below). Bench scenarios B1-B7 in
  [sbec3-bench-validation.md](docs/en/sbec3-bench-validation.md#pre-bench-model-expectations-2026-12-23).
- [x] Traced to the instruction (2026-12-23, owner request): the dwell cut at 800 rpm, the second coil pulse
  at 6000 rpm and the late spark at 7200 rpm with maps at $7F all come from Isr_GPT_IC1 $049E8-$04A5C on
  04887050 (same code on 05293013AC): dwell start into TOC3/TOC4 at $04A06, forced on by CFORC at $04A34 when
  it is past, spark forced by CFORC at $04A5C when its time is past, with no check whether the event has
  already fired; a dwell forced at $04AFC arms no spark because a forced compare sets no flag. Stock limit
  about 65.9/62.7/61.5 degrees at 3000/6000/7200 rpm, full dwell at 800 rpm up to about 48 degrees.
  [spark-events.md](docs/en/spark-events.md#reading). Spark V2 replaces this scheduling (ReCore TODO).
- [x] IacChargeStep locked to 0 in every XDF that has it (2026-12-23, owner decision "option A"): stock 0 on
  all 11 images; a non-zero step drops the PIT mask through IacSetTarget's ANDP #$FF1F
  ([pit-tail.md](docs/en/pit-tail.md)). Mechanism: `annotations/xdf_limits.json` (hand and per-image auto
  limits) applied by `tools/xdf.py` (constants rangelow/rangehigh, flags 0xC; tables z min/max, flags 0x30);
  [tunerpro.md](docs/en/tunerpro.md#entry-limits). Option B (fix IacSetTarget so the item can be unlocked)
  is in the ReCore TODO.
- [ ] Owner checks in TunerPro (low priority; owner, 2026-12-23: not now). One item since 2026-12-27
  (owner approval), it collects the TunerPro checks of the items around it:
  1. open a regenerated XDF and try to change IacChargeStep: the value must stay 0. If TunerPro lets
     it change, the range encoding (flags 0x30 with z min/max) needs another variant;
  2. open the generated 05269854 XDF candidate ([05269854-generated-xdf-candidate.md](docs/en/05269854-generated-xdf-candidate.md)):
     geometry, units, limits and signed display; after this check it replaces the published XDF (item
     "The published XDF has 37 entries" in the 05269854 section).
- [x] XDF units and limits that match the firmware (owner request 2026-12-23, plan approved; closed
  2026-12-27, owner approval: only the owner's TunerPro check was left, now in "Owner checks in
  TunerPro" above). Done for the
  A/B images 04887050, 04887051, 05293013AC, 05293014AC: `tools/xdf_limits.py` follows the readers of every
  table and byte constant (sign extension, signed/unsigned compares and overflow tests, cuts after the read,
  divisors; a RAM step only through bytes nothing else writes) and wrote 50/49 limits per image into
  `annotations/xdf_limits.json` ([xdf-limits.md](docs/en/xdf-limits.md)): 30 constants now shown signed (e.g.
  IacCoastOffsetDown -16, shown as 240 before), 13 tables and 1 constant limited to $00-$7F (PartThrottleSpark, EgrSpark,
  SurgeJerkRetardOpen ...), IacGearStepCoolantPNAtx signed -128..-1, cuts (TipInRateIndex 0-9,
  ThrottleSubstituteVacuum 0-144, ChargeVoltsBattTemp 216-255 on A), PurgeFuelBase >= 1. Pre-flash checker
  `tools/calcheck.py`: checksum, these limits on changed values, locked items, changed axes against the stock
  direction, bytes outside the known items, spark map cells above the stock scheduler limits
  (`annotations/spark_scheduler_limits.json` from `tools/spark_event_check.py --sweep`: on time up to 59/57.5/
  60/63/60 degrees at 800/1200/2000/3000-4500/6000-7200 rpm as tested, full dwell up to 48 degrees at 800 rpm).
  Extended the same day to all 11 generated XDFs (C 50, 05293190AC 70, 256 KiB 66-73 limits; PurgeFuelBase
  dropped: its reader skips the division for 0; all-zero stock tables read signed are free in sign with a
  one-sign check in calcheck). Units against readers done the same day (`tools/xdf_limits.py --units`; 17 units
  added by hand on A/B/C, VssCheckVacuumRpm and IacStartBaro fixed in the reference, 05269833AH $1B61 renamed
  AfterStartSparkCoolantMin; no finding left on any image; [calibration.md](docs/en/calibration.md)). The
  "derived" findings were read by hand the same day: hand limits for RevLimit/RevLimitAlt (EDIV divisor),
  SpeedCtlCancelStep, SpeedCtlTapUpPulse, ChargeVoltsBattTemp on B and signed CoolantSlowOffset; six items
  need none ([tunerpro.md](docs/en/tunerpro.md#entry-limits)). 05269854 (2026-12-24): 33 automatic limits
  computed (annotations/xdf_limits.json "auto"; same code as A for every hand-reviewed item) and used by
  calcheck. Owner decision 2026-12-24: items read signed are shown signed only when their range
  includes negative values (11 XDFs regenerated; [tunerpro.md](docs/en/tunerpro.md#display-of-items-read-signed-2026-12-24)).
  Done the same day (owner approval): manifest corrections for the 3 tables whose range needs a sign
  (HighSpeedSparkRpm, SurgeJerkRetardOpen, IacGearStepCoolantPNAtx) next to the unchanged discovery-24
  manifest; the generated candidate carries the limits and passes geometry, envelope and xdfcheck; new
  `tools/test_research_xdf_current_05269854.py` in CI; the identity test is the historical record of
  2026-12-12 ([05269854-generated-xdf-candidate.md](docs/en/05269854-generated-xdf-candidate.md)).
  The 8 unit suggestions were applied the same day ([calibration.md](docs/en/calibration.md)). The
  TunerPro check of the candidate is in "Owner checks in TunerPro".
- [x] System clock 16.000 MHz instead of 16.777 MHz (found 2026-12-24, [fcc-crosscheck.md](docs/en/fcc-crosscheck.md)):
  the model tools use 16.000 MHz (PIT period from the reference, system clock / 512); timing pages, stock scheduler
  limits for calcheck, recorded relay timelines, pre-bench expectations, `annotations/routines.md` and
  `annotations/tables.json` corrected the same day; a second pass corrected the times quoted in the other
  annotations, bench and SCI pages, the relay profile and the edited 05007037 simulation, and regenerated sources,
  XDFs and catalogues (`CamFaultClearSwitch` described "every 0.19 s"; it is every 256 passes, about 3.2 s). Still open: one frequency measurement on a board. The first bench run
  with a stock 128 KiB ECU settles it: coil dwell at constant speed 4.250 ms means 16.000 MHz, 4.053 ms means
  16.777 MHz (ASD prime 0.74 s against 0.70 s; an SCI bit time, 128 against 122 us, works too); item
  SBEC3-CLOCK-16MHZ-20261224 in the [ECU-Test-Bench TODO](https://github.com/DDex89/ECU-Test-Bench/blob/main/TODO.md#sbec3-system-clock-check--sbec3-clock-16mhz-20261224-owner-decision-2026-12-24) (private bench repository). The bench
  firmware and Studio do not depend on the ECU clock (they generate and measure on the ESP32's timer); only dated
  copies of stock research in ECU-Test-Bench carry 16.777 MHz, and its copy of the relay profile is marked so.
- [ ] Validate the timing model on the bench (scenario B1): wait states, interrupt entry clocks and the GPT
  clock are assumptions until coil edges confirm them.
- [x] Errors of the FCC OEM Bugfix checked in the SBEC3 (2026-12-24, item "For the SBEC3 project" of the
  neon-fcc-firmware TODO; [fcc-bugfix-crosscheck.md](docs/en/fcc-bugfix-crosscheck.md), `tools/fcc_bugfix_crosscheck.py`):
  the knock retard race is there in all families (KnockLearn steps the slots down with LDAA/STAA E,X while KnockSample
  in IC1 adds a step; 12 of 30 boundaries lose it in the model); the pending freeze frame of the leak detection record
  stays on family A (the FCC error; off on 05269854); family B erases the frame of any fault (no compare for nine
  records); 05269833AH erases at random (BEQ instead of BNE, repaired in AI). Scan tool `$14`, CCD `$A4` bit 7, the
  idle start delay and the base register after service `$03` have no such error. Repairs go to the ReCore TODO.

- [x] OBD names checked against what the code does (2026-12-23, owner request "find the meaning"): the
  mode 6 records are named by test in every image with mode 6 (ObdTidNNStatus/ObdTidNNResult, from the
  TID record table of 05293190AC at $328A0 and the B/C handlers; was ObdRec14E-ObdRec165, Obd168,
  EgrFlow16E/Obd16F; the purge flow and leak detection records ObdTid51-53/ObdTid61Status/Result, was
  PurgeFlow172-177, PurgeResultFlags, LdpResultFlags/LdpStrokeResult, which B had carried one record
  off); the monitor dispatcher entries are named by what they select: CatMonitorBank1/2
  (was CatMonitorSetup/CatMonSwitchRatio on C and the 256 KiB images) and O2ResponseMonitorBank1/2 (was
  O2MonitorB/O2IdleMonitor, which pick the bank 1 and bank 2 O2 response records; the code after the
  second entry is shared by both). ObdPidSupport5-8 are the mode $02 (freeze frame) support bytes, not
  PIDs $21-$40. Findings in [docs/en/obd-services-by-family.md](docs/en/obd-services-by-family.md).
- [x] docs/en|ru/isr_races.md regenerated (2026-12-23). The review notes were re-keyed by the stable
  example location of each row (image and instruction addresses), so no note was lost: rows whose
  variables got names since the last run (FieldRampPasses, TransMilState, the ObdTid5x/61 records) keep
  their notes, B and C rows that now share a name with A merged into A's row, the merged MainLoop and
  MilLampUpdate counters carry the full text, and two rows that had no note before
  (MonStatusO2Heaters@O2HeaterMonitor, IoIrqEnable@Sub_0ADCA) got the note of their family's review.
  Twelve keys that no row uses any more were removed; 287 candidate groups, none without a note.

- [x] Ported names checked against the reference (2026-12-23, `tools/port_audit.py`): the use of every
  name port.py carried into A, B, C and the 256 KiB images was compared with 05293190AC (operands
  next to it, table input and result). Three mis-pairings on the 128 KiB images were renamed:
  BattTempHeatFactor ($0EE2 A/05269854, $0EF5 B) is ResetCoolantFuelInit (feeds ResetCoolantFuel for
  FinishFuelPulse); FlexEthanolScale ($0F9F, $0FB2) is StartCoolantUnusedTable (start coolant in, result
  StartCoolantUnused never read); MisfireLoadScaleDrive ($26DA, $26FA, C $2950) is MisfireThreshRpm (a
  threshold by rpm column while MisfireFlags bit 5 is set). On C the fan idle constants were shifted
  by one: $04B0 FanIdleThrottleMax (was FanIdleRpmMax), $04B1 IacHotCoolantMin (also read by
  IdleTargetControl), $04B3 FanIdleThrottleHyst, $04B4 FanIdleRpmMax (was IacHotCoolantMin), $04B5
  FanIdleTimeMax with RAM $04C2 FanIdleTimer, $04B7 FanIdleSpeedMaxSet; and $0751 is
  HotRestartCoolantMin (was FlexColdStartEthanolMin). Earlier finds of the same kind:
  O2HeaterRunTimeMin on the voltage constant (A/B), ResetCoolantFuelInit on the EGR start delay table.
  The other flags (A 30, B 41, C 30, 05269833AH 9, AI 2, 05032017AA 5) were reviewed as structural
  differences: option bytes named by address, a different store target, an option-selected input or a
  snapshot of the same value under another name.

- [x] `research/audits/stock/stock_knock_foreground_audit.py` failed in `check_learning_case` on both ROMs
  after the CLR/CLRW core correction of 2026-12-19: only the two fault cases (FaultSet06, FaultSet0B)
  expected reads of all ten learned cells, which the fallback path clears with `CLR 0,X` ($1D134 /
  $15296) and never reads. Fixed 2026-12-22: the fault path expects no cell read, and the audit now
  checks that the clearing instruction is that indexed CLR. Both ROMs pass (646 learning cases each).

## OBD

- [x] OBD condition tables (2026-12-22): monitor and option-bit tables declared in every image, all
  condition lists decoded with the monitor row that uses them, counts and list roles in
  docs/en/obd-monitors-by-family.md.
- [x] Table of which P-code blocks which monitor in each family (owner 2026-12-22; done 2026-12-23):
  [docs/en/obd-pcode-blocking.md](docs/en/obd-pcode-blocking.md), RU alongside, generated by
  `tools/obd_pcode_blocking.py` (`--check` reports a stale copy). For it the fault bytes were named in
  every image (FaultMem/FaultSet carried from A to 05269854 and from the reference to 05269833AH/AI and
  05032017AA), so every list entry decodes to its codes. 05269833AH and AI block the same codes; A/B
  differ only by P1899; A and 05269854 differ widely (calibration).
- [x] Review the remaining indirect paths and writers. Done 2026-12-28 for the condition lists:
  `tools/obd_condition_writers.py` resolves every ConditionTable call (7 or 13 per image, 3 from the
  monitor table, the rest immediate) and finds a writer of every tested byte, direct or the known
  indexed fault/status writers. Two kinds of entry always hold: DriveFlags bit 4 in list 2 of the O2
  response row (A, B; nothing writes the bit) and the mask-$00 entries of the purge/EGR list 3
  (05293190AC, AH, AI). Bit text and source comments say so; all sources regenerated byte-identical
  ([obd-monitors-by-family.md](docs/en/obd-monitors-by-family.md)). Not covered: a computed store
  reaching a tested byte (the indexed store sites are not traced one by one).

## Documentation revision

- [ ] Perform a full independent stock SBEC3 documentation revision, not merely a copy of ReCore
  findings. Recheck every documented subsystem, variable, dependency, address, alias, access width,
  signedness, scaling, condition and cross-reference against its own exact stock ROM. Transfer only
  findings applicable to stock behavior; distinguish ReCore-specific changes from stock semantics.
  Correct inaccurate or incomplete descriptions and metadata only.
  - 2026-12-28, bit texts, family A and 05269854: `tools/bit_text_routines.py` checks every routine a
    bit text cites against the code of each image (the bit or byte touched by it or its callees,
    two levels). 72 bytes revised once for family A (annotations/hand/04887050, ports 04887050/51) and
    carried to 05269854, whose accesses to them are identical: routines cited that do not exist here
    (SciDiagCommand, DetectWot, FieldRampControl, SpeedDampControl, MapKeyOnCheck and others), 90
    bits no instruction names, and output bits whose meaning differs from 05293190AC
    (ControlFlags944 bit 0 is the MIL lamp driver, bit 1 the charge lamp, bit 7 the speed control
    lamp, not the starter relay and diagnostic bits; ControlFlagsC39 bits 4 and 3 are the MIL request
    and lamp state). Both images: 0 citations reported, 0 wrong-text findings of flag_xref; sources
    regenerated byte-identical. Family B the same day: 31 bytes with accesses identical to family A
    take its texts, 16 more bits where the bit's users match, 11 bits written for B; 0 reported.
    On B the label SciSendByte ($1610A) ran on for 529 lines into the diagnostic command handlers;
    done 2026-12-29 on A, B and C (04887050/51, 05269854, 05293013AC/14AC, 05007038, 05293148AA): the
    targets of the BusDataRequest jump table (command - $10) x 4, commands $10-$2D, are named DiagCmdXX
    by command (DiagCmdNone for the shared RTS of the unused ones; DiagWriteRamByte $1F and DiagRunRamCode
    $20 keep their names), with routine headers, so SciSendByte ends at its RTS (the command $2A address
    table follows it). The texts that cited SciSendByte, BusDataRequest or, on A and 05269854,
    DiagOptionCode (a three-way option code helper of command $2A) for work done in a handler now name
    the handler (DiagCmd14/1A/1B/23/25/29); two C texts dropped a citation no handler matches
    (Options0326 bit 4 now names O2ActivityWarm, which reads it; FanBusFlags bit 7). Sources byte-identical,
    0 reported on all nine images, XDF option descriptions of 05007038/05293148AA updated. The handlers'
    functions are not named yet. Family C (37 bytes: A/B
    texts where the users match, the rest written for C), the reference texts DiagRamFlags bit 6 and
    SkimFlags bit 5, and AH/AI/AJ/AA (DiagRamFlags, SkimFlags, BusMsgFlags, PciFlags3, IoIrqEnable,
    the MonStatus fault bits of AA) followed: all nine images 0 reported and 0 wrong-text findings of
    flag_xref; the check runs in CI. Still open: bits used without a text (about 345 on A and
    05269854, more elsewhere; 2026-12-29 the after-start spark phase bits AfterStartSparkFlags 1-5
    and MisfireFlags4 bits 0-4 written for A and 05269854 from AfterStartSpark, EventCounters,
    MisfireDeviation, MisfireDevCalc and EventCorrections: 335 left on 05269854; 2026-12-31 the OBD monitor status
    and catalyst bytes, MonStatusBits1-3, MonStatusCatBank1/2, the fuel system, LDP, misfire and O2 heater
    status bits, CatMonState1/2 and CatMonResult1/2, written for A and 05269854: 280 left on 05269854, 277 on
    04887050; then the diagnostic, SCI, readiness, fuel system status, misfire record, transmission MIL and
    security bytes: 162 left on 05269854, 159 on 04887050; flag_xref --all no longer counts a bit instruction
    with the mask #$FF, a whole-byte test, as a bit use. Corrected on the way: the OBD row numbers in the fuel
    system monitor texts (rows 8-11 on A and 05269854, not 11-14) and the misfire row (12); bit 2 of
    MonStatusO2Resp1/2 is written by O2ResponseMonitorBank1/2 through their parameter blocks; bit 5 of the
    monitor status bytes is set by ObdFaultProcess (fault confirmed). FaultClearStep is the MIL flash code
    step, not a fault clear; the name is kept for now; then O2HeaterFlags, O2HeaterWork and O2CrossFlags:
    142 left on 05269854, 139 on 04887050. Next: O2Bank2Flags bits 3-0, O2Post71E/O2Post746 and
    O2NoActivityFlags2 are written through the per-bank O2 blocks ($F8500/$F8521, offsets $1D/$1E) and
    need those routines traced; the O2Bank1Flags texts (bit 6 'read by O2DownEnable', bit 5 'flex
    learning') do not match the readers on A and 05269854 and need the same work; then FanAfterRunFlags (the fan
    after-run code is off by Options0321 bit 7 on A and 05269854), RevLimitFlags (rpm and vehicle speed fuel
    cut) and ThrottleFilterState: 130 left on 05269854, 127 on 04887050; then MainLoopCounter, PitTickCounter,
    CylinderIndex and InjectorIndex, and flag_xref --all no longer checks the shared work bytes ScratchN and
    TempNNN, whose bits mean something only inside each routine: 82 left on 05269854, 79 on 04887050;
    2026-12-31 later: the per-bank O2 blocks (O2Bank1Flags/O2Bank2Flags at offset $1D, O2Post71E/O2Post746 at
    $1E of $F8500/$F8521, written by O2SwitchState, O2UpTrim, O2DownTrim and ClosedLoopManager through X/Y;
    the old O2Bank1Flags texts replaced), flag_xref accepts "through the block pointer" for such bits: 74 left
    on 05269854, 71 on 04887050. Left,
    by group: idle and A/C (IdleAcFlags 5-4, IdleFlags 3-2, IdleFlags3 1, AcClutchCycleWork 2-0, ThrottleState
    5 and 2, EngineStateFlags 5), speed control and transmission (SpeedCtlNibble, SpeedCtlState, SpeedCtlTimer2,
    TccMapDropFlags, VssEdgeState), fuel events (FuelEventFlags 6-4, FuelPulseOptFlags 3-1, DecelFlags 5),
    purge and leak (PurgeCellFlags, PurgeFlags2, VacLeakFlags), O2 per-bank blocks (O2Bank2Flags, O2Post71E/746,
    O2NoActivityFlags2), bus/SCI/IO (BusFlags9CE, BusIdleByte, BusMsg91Byte1, EepromAddrLow, Ic4Flags, IoCfg18,
    IoCtl12, IoCtl13, IoDriver6E, IoIrqStatus, IoStatus2, SwitchPolarity, SystemFlags00A, ControlFlagsC33));
    after the fuel event batch 66 left on 05269854, 63 on 04887050; then the IO and purge-check bits, the bus
    and EEPROM bytes, the MAP supply check at power-down and restart (SystemFlags00A bit 2, ControlFlagsC33
    bit 1), speed control (SpeedCtlNibble, SpeedCtlState 3-1, SpeedCtlTimer2 7), VssEdgeState (low-speed mode,
    mileage step), idle and A/C, TccMapDropFlags, PurgeCellFlags, VacLeakFlags 7-5 (bits 4, 1, 0 had been
    hidden on 05269854 by a port entry without the reference texts) and O2NoActivityFlags2 (warm test bits
    3-0, cold check bits 7-4): 0 bits used without a text on 05269854 and 04887050, sources byte-identical,
    0 reported. Families B and C (2026-12-31): the A/854
    texts carried where the bit is used by the same routines with the same instructions in every image of the
    family, the cited routines exist, every other byte/bit a text names is used the same way in those
    routines, its hex operands occur in the code, it names no image, fault code or table row, and the whole
    byte goes over (with "see bit N" targets); reference texts of the same bytes replaced the same way: B 61
    texts (298 -> 242 untexted), C 37 (332 -> 300); rerun after the last A batches: B 21 more (221 left),
    C 7 more (293 left). 2026-12-31/2027-01-01, written per family from the code: `bit_text_carry.py`
    translates hex operands between lined-up routines (difflib on the mnemonics, only when every image of the
    family agrees) and takes B texts as the source with `--from-B` (B to C); the rest read routine by routine
    (B: TID status, IO, MAP supply, O2 cross-check, heater and no-activity bytes, monitor status, the plant
    test of new vehicles MonData644-64F/MonTaskB-E, catalyst and LDP; C: the same groups plus DevPort*,
    security, NvFlags18A, the CCD $BE/$DC bytes, starter cut, the bank 2 O2 block, purge cells, purge flow
    test results and the readiness table at $1FC1E). Result: 0 bits used without a text on 04887050, 05269854,
    05293013AC, 05007038 and 05293148AA (flag_xref --all), bit_text_routines 0 reported, 9 images
    byte-identical. Still open in this item: the 256 KiB images (05293190AC 455 bits used without a text,
    05269833AH 433, 05269833AI 434, 05032017AA 444; most of them are the same bytes the 128 KiB texts now
    cover), RAM descriptions, table texts and the catalogue pages.
- [ ] Keep 1996/1997 and other ROM families separate by exact part number; verify both actual XDF
  addresses and addresses embedded in prose, table axes, data widths and scaling. Do not copy
  reference-ROM addresses into another variant or expose runtime RAM as editable ROM calibration.
  Preserve dormant 4/6-cylinder support and record variant-specific differences.
- [x] Routines that exist in one family only (closed 2026-12-27, owner approval: no unnamed RAM
  variable is left, see the end of this item): tables are checked in the 25/24/22 structurally
  different routines of A/B/C, their bits and RAM not yet. Done 2026-12-22: the 128 KiB EGR monitor
  test (EgrMonTest, EgrMonCalc, EgrFlowReport) on A, B and 05269854, 19 RAM bytes and 29 constants;
  the switch-ratio catalyst monitor (CatMonitorBank1/2), 22 RAM bytes and 7 constants (B: 8).
  Also the downstream O2 response monitor (rich and lean tests) and the catalyst activity counters,
  8 RAM bytes and 14 constants. Also the SCI OBD (ISO 9141, SAE J1979) request and response buffers, the
  mode 5 O2 test results of A/05269854, and the transmission bus fault code and MIL request state.
  Also the VSS input-capture state (Isr_GPT_IC3). In routines shared with 05293190AC, reference RAM
  names were carried where the aligned code agrees at least twice with one name (A 35, 05269854 39,
  B 38, C 18; I/O registers excluded). Also the purge flow test of A/B/05269854 (PurgeFlowTest,
  PurgeTestRampUp/Down, PurgeCellTrimFilter, PurgeRampControl): test state and fail count, start
  values, filtered trims, test ramp, 16 RAM bytes and 25 constants. Also the key-off O2 heater test
  in every image from its per-sensor descriptors (readings, delta, fall count, stage, result flags,
  20 thresholds per image; A/B/05269854 start counters); O2HeaterRunTimeMin moved off the voltage
  constant on A/B ([OBD doc](docs/en/obd-monitors-by-family.md)). Also the four 128 KiB fuel system
  monitors (fail, pass, adaptive-at-limit and delay counters, combined trim, limit flags, option
  byte $0328/$032A, 8 constants) and WarmupFactor; 159 constants and 103 RAM names of A carried to
  05269854 at identical addresses. Also reference RAM names carried through short-form operands
  (fault list FaultList0-6/Last/Info1-3 in all 128 KiB images, fuel sender, EngineOffTime and others),
  the A/C cut-outs (AcCutLogic: timers, AcClutchStableTime, 8 constants), the warm O2 no-activity test
  (O2NoActTimer, O2NoActivityDescriptors, 2 constants), idle air and idle MAP learning (IacLearnDrive/
  Neutral, IdleMapLearned, Options0327, 5 constants), the PIT dividers and speed control bytes, and
  the EGR control (EgrCtlFlags, EgrStartDelay, EgrOn/OffEvents, 8 constants; the table ported as
  ResetCoolantFuelInit is EgrStartDelayCoolant on A/B/05269854), the learned knock noise per rpm
  step (KnockLearnedNoise1-4, KnockNoiseInit1-4), the idle rpm monitor counters and constants
  (Options032C/032E), the thermostat warm-up fail count and the A/C clutch cycle byte; on C the
  three fan PWM channels (coolant, A/C pressure, bus temperature: timer, previous value, steps,
  slope, rate term, demand) and the duty/off-delay bytes. C $009D-$00A8 (cleared by ObdClearCodes,
  read for PIDs $B8/$B9) are left for the OBD protocol survey.
  Then (2026-12-23) the bus message bytes (BusEngineOffTime, BusMsgSilentCount, CcdTx54Index), the
  battery temperature model input, the fuel factor chain (FuelFactorBase/PurgeCell/PurgeVapor), event
  spark hold, field duty ramp (4 times, rpm limit), LDP run state and circuit counter, speed control
  switch bytes, TCC hold and MAP sample, fan after-run timer, surge spark hold, SparkOcTime4 and the
  checked spark trim pair; the flex sensor average and raw input, the fuel sender raw input, the
  ISO 9141 init counters, SparkAdvanceD11Prev and the system test words. Bytes only written and never
  read are named Unread<address>. VacLeakFlags bit 3 on A/B/05269854 is the fuel-level-low flag of
  FuelLevelProcess (FuelLowSenderMin/Clear, FuelLowMileCount), not the reference's VSS bit. Then the
  last A/05269854 bytes (counters of the switch, brake, catalyst-enable, knock-learn and baro steps,
  EEPROM byte $0D copy, freeze-frame vacuum, misfire record hold) and on B the EEPROM-held voltage
  window of MonTaskD, ThrottleOpenDelay, IdleStableCount and ObdPendingScanIndex (mode 7 scan); 30 RAM names and 5
  constants of A carried to C through aligned routines (IAC and idle MAP learning, A/C cut-outs, PIT
  dividers, bus bytes, ISO 9141 init, purge start ramp, O2HeaterFlags at C $00AE).
  Left: A and 05269854 1 each (a $00,Z operand after XGDZ, not RAM); B: the Mode 6 responder
  (JumpTable_18086, TIDs $00/$11/$13/$15/$19-$1C/$20-$22/$31/$33/$35/$39-$3C/$40/$41/$51-$53/$60/$61
  from the TID/offset list before it) was decoded and its records named ObdTidNNStatus/Result with
  the word limits ObdTid11/13/31/33Limit; what each test measures is decoded (2026-12-23, table in
  docs/en/obd-services-by-family.md: value, limit, CID per TID; the B/A constant at $2481/$2468 that was named
  PurgeFlowTrimDrop is the IAC drop limit, now PurgeFlowIacDrop/Alt);
  then (2026-12-23) C's 78 and B's 8: $009D-$00A8 and $0284/$0285 are the fields of C's two catalyst
  monitor records ($170DE, $17128; shared body after CatMonitorBank2): CatMonRatioTest1/2 (this test's
  down/up switch ratio), CatMonRatio1/2 (slow-filtered ratio, the TID $21/$22 result), CatMonRatioFast1/2,
  CatMonRatioJumps1/2, CatMonFailCount1/2 and CatMonFailLookup1/2 (also read by O2SwitchState),
  CatMonUpSwitchesLast1/2; the reference's CalcEngine570-577 and ObdRec114/11A are the same fields
  (CatMonTime1/2, CatMonUp/DownSwitches1/2, CatMonUpSwitchesLast1/2) in every 256 KiB image and C.
  Also on C: SparkOcTime4 (dwell, as A), TransBusFaultCode, ObdTxItemsLeft, ObdRxHeader/Source/Pid,
  ObdStoredScanIndex (mode 3 scan), MonTaskDVoltsLow/High and Eeprom0DCopy (EEPROM-restored, as B),
  ClosedLoopMonDelay (EEPROM $08C; was ClosedLoop641 everywhere), the O2 voltage monitor state bytes
  (O2HighVoltState, O2LowVoltState, O2LowVoltDoneFlags, O2VoltPassFlags), IdleStableCount,
  ThrottleOpenDelay, ThrottleAboveClosedPrev, MapInRangeCount, O2MonSampleDivider, TransMilState (as A/B;
  bit 7 also marks bus messages seen), BusMsg29Value, SecurityTimeoutFlags, ResetCheckSeed, the development port bytes (low bytes of
  DevPortWriteMask/ReadMask/Flags, DevPortWord1-7, only cleared by the ECU) and Unread<address> for
  the write-only bytes. On B: CatMonUpSwitches1Low/2Low (the TID $15/$35 result source), ObdRxPid,
  LdpCycleFlags, PurgeLimitSelect (bit 1 picks the alternate purge limits; never written),
  MisfireTransientRpmEeprom (EEPROM $083, used once ClosedLoopMonDelay has passed) and Unread0012. The OBD-II survey itself is done (2026-12-23): [docs/en/obd-services-by-family.md](docs/en/obd-services-by-family.md),
  generated by `tools/obd_services.py` (modes, PIDs, TIDs per image; mode 7 pending lists declared as
  ObdPendingList on B $184BC and C $1CBE4). Owner 2026-12-23: find the meaning of the unadvertised
  PIDs/TIDs and advertise them; the check shows only PID $1C has a meaning on these single-bank engines
  (the TIDs and PIDs $08/$09/$18/$19 are bank 2 tests and data), so PID $1C is prepared in ReCore and the
  rest waits for the owner; modes 7/6 for A and 05269854, mode 9 and readiness are in the ReCore TODO.
  Unnamed RAM left (below $0800; distinct addresses the code reaches as $xx,Z or $xxxx,Z with no
  name, counted by the same script throughout): 1 on A, 1 on B, 2 on C, 1 on 05269854 (2026-12-23).
  None is a variable: the $00,Z operand after XGDZ/TBZK on all four, and on C $04E1, the high byte of
  a word load of DiagCommand ($04E2) that is masked off. The earlier figures in this item used a
  different count and are not comparable.

## 05269854 (1996 PL SOHC ATX)

- [x] R10 delta — [SYNC-MONITOR-01](docs/catalogue/05269854.md#camcrank-monitor-counter-publication-2026-12-04):
  the source/conditional model confirms stale diagnostic counter/bit publication under IC1; separate
  $0167 sampling coalesces events, no demonstrated loss of an additional diagnostic bucket.
  Done 2026-12-28: exact-ROM accepted-IRQ regression in tools/stock_05269854_irq_audit.py (304
  publication cases; stale count at five boundaries $1B78C–$1B796, stale flag at three; 28 bucket
  cases; guard-off and IPL controls); ordinary predecessor shown by tools/sync_monitor_predecessor.py
  in the full firmware (one publication pass per reset: Reset clears $017B, the count at $0010 is kept
  across warm resets, so it counts resets without a mismatch; no IC1 inside the window in 2 × 16 s);
  word aliases checked: none by name, and the $0010 in O2NoActivityDescriptors is an Options031E mask
  (the table annotation now has per-word roles; three sources regenerated, byte-identical).
  Closed 2026-12-28: CrankSyncFlags2 is read through the SCI data tables ($14 12, F4 41, F5 A6),
  so a stale bit 0 shows only in a scan tool; the count is in no SCI table or OBD condition list;
  no fault, lamp or output reads either (catalogue). As for every RAM byte, the indexed stores are
  not traced one by one.
- [x] SciLogFlags bit notes are wrong in annotations/bits.json and the ports (2026-12-25): SciLogReceive
  sets bit 0 on `$F4` (table F4 selected, not "$F6"), bit 3 on `$F5` (table F5) and bit 2 on `$F6` (next
  byte is a raw index into SciRxIndex); bit 1 is not touched there. Verified on 04887050, 05293013AC
  and 05269854 by tools/sci_tables.py --check; correct the notes and regenerate the sources. Done
  2026-12-27: family C reads the same way; the 256 KiB images use bit 0 for `$F6`, 1 for `$F4`, 2 for
  `$F5`, 3 for `$F3`; texts, the family C SciLogReceive note and all sources corrected
  ([sci-obd-128k.md](docs/en/sci-obd-128k.md), audit row of 2026-12-27).
- [x] SCI data tables (2026-12-25): tools/sci_tables.py maps `$14` and the high-speed RAM tables F4/F5
  of family A/B 128 KiB images from the code and checks all requests in the CPU16 model (557 on
  05269854, 557 on 04887050, 558 on 05293013AC, no mismatch);
  [sci-data-tables-05269854.md](docs/en/sci-data-tables-05269854.md); what the ChryslerScanner GUI
  items mean on 05269854 is in [fuel-logging.md](docs/en/fuel-logging.md).
- [ ] Fuel logging on the owner's car (2026-12-25): `tools/sci_peek.py log` (named RAM parameters from
  the image labels, one CSV row per sweep, words read high-low-high, default set `fuel,ignition` with
  the spark, knock and EGR columns; self-test on 04887050, 05293013AC and 05269854 in the CPU16
  model). Done: automatic port search, port opened with DTR and RTS off, wait for the V2 start-up
  before the handshake, CSV path printed, clean stop on Ctrl+C (the V2 fixes after the first tries on
  the owner's PC, 2026-12-26; details in [fuel-logging.md](docs/en/fuel-logging.md)); first logs on
  the owner's 05269854 with a V2 scanner, about 2.5 s per row (2026-12-26); Map kPa = raw / 2.428 and
  CoolantTemp/AirTemp °C = raw − 128 match the ChryslerScanner GUI conversions (2026-12-27,
  calibration.md "Live scales against ChryslerScanner"); FuelPulse units from the code (2026-12-27):
  half counts of the injector timer, FuelPulseBank1 = (FuelPulse x factor + accel fuel) / 2, the timer
  count taken as 4 us from the FCC (same dead time counts as FCC 5007033); the log writes
  `fuel_pulse_ms` and `bank1_pulse_ms` (fuel-logging.md, Scales). Still open: the us per timer count,
  by a scope on an injector output with a known count (bench). The stock against stage 1 comparison
  lives in ReCore (branch port/05269854, patches/dinofuel/v2/compare_logs.py).
- [ ] Validate the remaining calibration and options, selector wiring and wider combined cut
  behavior. EEPROM restore and write-back mapping: done 2026-12-22, identical to 04887050 (51 entries
  at $13F84/$13FEA, same RAM names; docs/en/eeprom-128k-audit.md).
- [ ] The published XDF has 37 entries. A candidate generated entirely by tools/xdf.py (428 elements)
  matches all 347 manifest tables with no raw entries ([05269854-generated-xdf-candidate.md](docs/en/05269854-generated-xdf-candidate.md));
  it replaces the published XDF after the owner's TunerPro check ("Owner checks in TunerPro" in
  Audits). KnockRpmSteps and FaultTable outside
  the manifest are now declared in the full-geometry check (with CondList2FF1), 2026-12-22. The tables with generic names (all 40 on 05269854, 04887050 and
  05293013AC, the 19 indirect ones included) were named on 2026-12-22.
- [x] Generic table names in the other images (2026-12-22): family C (27), 05293190AC (20, carried
  to 05269833AH/AI/34AJ), and the 05269833-only tables (hand files, new annotations/hand/05269833AI
  for AI/AJ). tools/port.py now places, in the 256 KiB images, tables found only by the deep walk:
  by the paired immediate operand or by the paired descriptor base plus the same offset.
- [x] 05032017AA (2.4 turbo), 2026-12-22: all generic tables named. These are the vacuum and boost
  pairs split at MapBoostSplit, boost target, allowance and wastegate duty, overboost cut, A/C clutch
  spark, extra knock retard and battery temperature curves. The four base spark maps passed in Y are
  now found (tools/caltables.py, TYX).
- [x] caltables.py: word-step lists (LookupWordStep, 128 KiB) and tables reached indirectly
  (descriptors, callers, calls that keep X); $119A resolved; every image gains 18-20 tables, none lost (2026-12-22).

## CPU16 emulator

- [x] Shared on-chip module models (SIM, GPT, QSM, ADC): `emulator/peripherals.py` (2026-12-28, owner
  yes). The fixture's models moved unchanged into mixins; Bench and the tools built on it use them;
  identical outputs before and after; self-test `emulator/tools/test_peripherals.py` in CI. Small
  register stubs in dated or ReCore-pinned audits stay as they are
  (see [emulator/MODULES.md](emulator/MODULES.md)).
- [x] `tools/bench_io_report.py` regenerated docs/en|ru/bench-io-128k.md without the paragraphs added
  to the pages by hand (stopped-engine TFLG clearing, the 05269854 ASD link, the ADC/CCD section).
  Done 2026-12-28: the generator carries them (RU now has the ASD link too); regenerating also updates
  the fault-table routine names (Sub_1D41A and others are named now).

## Coverage gaps

- [x] 05269834AJ has no source by design: it is the second image of family E, its code is identical
  to 05269833AI (one source per family, docs/en/porting.md) and its calibration differences are in
  docs/diffs. Closed 2026-12-22.

## CalcEngineRpm IRQ mask leak (2026-12-27)

- [ ] Review the common join on exact 04887050 / 05269854 / 05293013AC (128 KiB CPU16). Source/opcode
  check: ORP #$00E0 at $11D60 / $11C7E; high RefPeriod >= $7F00 and low/invalid-period paths bypass
  ANDP #$FF1F at $11D9C / $11CBA before joining $11DB0 / $11CCE. In the 05269854 acquisition native
  model, the original scheduler on a composed fuel/knock image (not a pure stock-image runtime) keeps
  IPL7 for about 0.738 ms; an experimental scheduler shifts this window by 107 clocks and adds an
  actual modeled IC1 capture overwrite at 511 degrees. The independent research-only join detour
  releases IPL and executes the displaced TDE/ADDD; repeat shows 207 clocks (12.94 us), zero overruns.
  Independent original-scheduler controls on all three composed PN also have zero overruns at phase
  95, 6000 rpm. No stock bytes changed. Confirm pure-stock runtime, other ROM families, invalid-period
  and ISR interleaving, stop/rekey and hardware before any OEM bugfix. 2026-12-31: pure-stock 05269854
  runtime against a model-only fix (tools/stock_rpm_mask_keyoff_audit.py, docs/en/calcengine-rpm-mask.md,
  evidence CALCENGINE_RPM_MASK_KEYOFF_2026-12-31.json): stall, key-off to Reset and rekey, cancelled
  power-down unchanged except the start windows; 8000 rpm: stock 17 IC1 overruns, fix 0. 2027-01-01: every
  128 KiB family (tools/rpm_mask_family_audit.py, evidence CALCENGINE_RPM_MASK_FAMILIES_2027-01-01.json):
  05293013AC and 05007038 stall, key-off/rekey, cancelled key-off and 8000 rpm, 04887050 cancel and 8000 rpm:
  the same, stock 11-17 IC1 overruns at 8000 rpm, fix 0. Open: bench check, owner decision.
  [Pinned ReCore evidence](https://github.com/DDex89/recore-sbec3/blob/d1de4d375aa6c83480d8272078069e24c798ffed/patches/spark/v2/SCHEDULER_REWRITE.md#combined-road-fixes--2026-12-27)
  (private ReCore repository); [matrix](https://github.com/DDex89/recore-sbec3/blob/d1de4d375aa6c83480d8272078069e24c798ffed/patches/spark/v2/SCHEDULER_ROAD_FIX_MATRIX.json)
  (private ReCore repository).
  Source check (2026-12-27): the bypass paths are as written on all three images (BCC on RefPeriod
  >= $7F00, BLS on a period at or below the calibrated minimum at $51D4 on 05269854); the normal
  running period takes the ANDP. Correction (2026-12-27, full check): the ORP/ANDP pair before the
  final RTS is only on the ASD-off (stall) path; with the ASD relay on the routine returns at IPL 7
  and the main loop stays masked until a later ANDP.
  Full check (2026-12-27, [calcengine-rpm-mask.md](docs/en/calcengine-rpm-mask.md)): the leak is in
  all 128 KiB families (A, B, 05269854, C); the 256 KiB code (D, E, F, G) is fixed (the stopped
  branch lands on the ANDP, no low-period branch). The low-period path starts at 7812 rpm on all
  five 128 KiB images (minimum word $000E). Pure stock in the full-firmware model: 0.66-0.86 ms
  masked window at every start (no overrun); 8000 rpm steady 1.19/1.27 ms and 3 IC1 overruns on
  04887050/05269854, missed downshift to 8300 rpm 8 overruns; none at 7000 rpm. Remaining: key-off
  and rekey through this path, bench, and the owner's decision on an OEM bugfix.
