# Stock A/B engineering symbol and dependency review (2026-11-26)

Russian version: [../ru/stock-128k-symbol-review.md](../ru/stock-128k-symbol-review.md).

Scope: 04887050 and 05293013AC only. Stock SBEC3 and ReCore had identical bank0, bank1 and equates blobs at stock 144e67b3f76e6778c25573dfe24e663c129fc501 and ReCore 221e73e1fc4c627cca8dbc5c80eba22840d83419. All eleven stock XDF blobs matched. ReCore-specific XDFs are separate. Preserve calibration, RAM addresses and executable instructions. Confirmed EEPROM, retained ethanol and VSS names are canonical in A/B after the migrations below; other descriptive candidates remain aliases.

| Historical or existing symbol | Canonical name or interpretation | A address | B address | Dependency |
|---|---|---|---|---|
| EepromAddr | EEPROM byte address word | F8486 | F84A2 | Valid below 0200 |
| EepromWrite947 | EepromAddrLow | F8487 | F84A3 | Alignment mask 03 |
| EepromData | Payload word | F8488 | F84A4 | High byte used for byte write |
| EepromWrite949 | EepromDataLow | F8489 | F84A5 | Second payload byte |
| EepromFlags | Service flags | F848A | F84A6 | 7 request, 6 word, 5 in progress, 4 split continuation; 1 readback-table work, not retry count |
| EepromWrite94B | EepromReadbackTableOffset | F848B | F84A7 | FE initial, 66/A0 terminal |
| PowerDownCount | StoredFlexEthanol | F8344 | F835E | EEPROM 00C; compared to FlexEthanol at shutdown; zero tests queue clearing |
| Unnamed VSS event word | VssQualifiedEventCounter | F8032 | F8034 | IC3; low byte feeds ResetCheckWord |
| VSS event low byte | VssQualifiedEventCounterLow | F8033 | F8035 | Alias of word, read by MainLoop |
| DistancePulses | CCD distance delta | F8466 | F8480 | Byte modulo 256, cleared before queue admission |
| SriMileage | Service-mileage ring request | F801E | F8020 | Updated before durable commit, not absolute odometer |
| RpmForBus / QSPI RX | RRC (QSPI receive RAM word 12), context-dependent | FFD18 | FFD18 | MMIO, also used for SRI at reset; ported name removed 2026-12-02 |
| CrankPeriodSum | TIC1 (GPT input capture 1) | FF90E | FF90E | MMIO; ported name removed 2026-12-02 |
| Scratch0/1 | Shared temporary / SRI slot indices | F81F0/F81F1 | F81F0/F81F1 | PIT overlap under review |
| UnexpectedIrqStack4 | Path-dependent record | F8002 | F8002 | Original D in IRQ, CCR/PK in exception |
| UnexpectedIrqStack6 | Path-dependent record | F8004 | F8004 | CCR/PK in IRQ, raw low PC in exception |
| ResetCheckWord | Running byte/complement or reset-mode marker | F8006 | F8006 | Not live checksum |
| LookupResult (NvChecksum) | Shared additive 16-bit sum | F83B0 | F82FE | Not CRC |

NvChecksum $0E6BC/$0E7BC sums F8008..F8109/F8139 inclusive (258/306 bytes). Warm clear F810A..F86FF/F813A..F8725; cold clear F8032..F86FF/F8034..F8725. Candidate F85F2..F85FF is cleared on both paths; ownership unproved. Reset 4AB5 selects warm path, mismatch yields 4AB6; exception bypasses checksum, uses 4AB5 or 4AB4 based on complement. Ordinary IRQ returns via RTI; exception resets stack and branches to reset continuation. Raw PC is not necessarily faulting instruction or bus address. OBD/PIT conditional pointer escape envelopes F0DAB..F0DB7 / F0DB3..F0DBF, no demonstrated physical fault. SIM decoding differs from flat simulator.

See [EEPROM](eeprom-128k-audit.md), [architecture](architecture.md), [SCI/PIT](sci-obd-128k.md), [fuel/CCD](fuel-pulse.md), [knock](knock-128k-audit.md) and [pinned audit](https://github.com/DDex89/recore-sbec3/blob/9487c2b6824d02828ec1d43fd88ece8300a50ef1/patches/spark/v2/INTEGRATION_GATE.md) (private ReCore repository). Split-word invalidation and readback carry cases remain hypotheses; later exact-ROM fixtures pending, no new CI. Bit 0 of EepromFlags not established by reviewed A/B write service. Do not propagate names to unreviewed ROMs or convert RAM/MMIO to editable XDF addresses. Generated comments/catalogues and canonical renames require regeneration and ROM reproducibility verification. Turbonator Wiki source synchronization started; static export pending.

## Canonical A/B symbol migration

Stock [4e9cfff](https://github.com/DDex89/neon-sbec3-firmware/commit/4e9cfff96a3018d99b125c0ed9bff58f129408b8) and ReCore [9359bc6](https://github.com/DDex89/recore-sbec3/commit/9359bc64a21efbc3de45fe4bc227277b33c38f82) (private ReCore repository) migrate EepromWrite947 -> EepromAddrLow, EepromWrite949 -> EepromDataLow, EepromWrite94B -> EepromReadbackTableOffset in the A/B hand overlays, four port RAM/bit maps, and both checked-in bank1/equates sources. Addresses remain fixed; all 16 changed file blobs match between repositories. Nine instruction references and three stale inline bit comments per ROM updated. Inverse-name normalized source comparison and JSON parsing passed; no ROM/XDF changes. Full generator/build and exact-ROM regression remain pending. Other families retain legacy identifiers until independently audited.

PowerDownCount follow-up: all direct named zero-test consumers reviewed. AsdRelayControl (then named RunModeSwitch) $15200/$124E0 and B-only MonTaskB $1894E test nonzero RAM, defer while EepromFlags.7 is set, otherwise queue zero to EEPROM $00C. Together with EepromReadInit mapping $00C -> $F8344/$F835E and CheckPowerDown storing FlexEthanol there, this supports StoredFlexEthanol as the descriptive name. Indirect accesses and actual value scaling not exhaustively verified; identifier is now canonical in A/B.

## Retained ethanol and VSS canonical names

Stock [2d52496](https://github.com/DDex89/neon-sbec3-firmware/commit/2d5249633efdaaa3e843d75ab7d9ae53595d49a6), ReCore [ae9007d](https://github.com/DDex89/recore-sbec3/commit/ae9007d377e5468faa0415a003d5d7e8b92f3078) (private ReCore repository). A/B hand and four port RAM maps now name StoredFlexEthanol at F8344/F835E (one byte), VssQualifiedEventCounter at F8032/F8034 (big-endian word), and VssQualifiedEventCounterLow at F8033/F8035 (alias used by MainLoop). Direct Z-relative scan included adjacent offsets; no other named or numeric direct overlapping word access identified in the reviewed banks. EEPROM readback table maps 00C to the retained ethanol byte. CheckPowerDown compares the live ethanol byte against this copy, writes at difference >=18 hex, and stores successful returned readback; AsdRelayControl (then RunModeSwitch) and B MonTaskB request zeroing. VSS four direct word operations and one byte load per ROM retain original operand widths. Seven ethanol operands and ten VSS operands changed in total; exact inverse substitution recovered original bank text, equates validated with unchanged offsets. ReCore source fixture updated for symbolic operands; execution and full regeneration pending. Indirect aliases not exhaustively excluded; physical VSS and ethanol scaling unresolved. No global rename outside A/B.

Canonical context word names and Reset phase semantics: [reset/exception context](reset-128k-context.md).

## KnockNoiseCalc: A/B lookup semantics (2026-11-26)

Exact source: [A bank1](https://github.com/DDex89/neon-sbec3-firmware/blob/d5bb4eb74e91c56257d3bd33578cd8dd3ba91a4d/src/04887050/bank1.asm#L19738), [B bank1](https://github.com/DDex89/neon-sbec3-firmware/blob/d5bb4eb74e91c56257d3bd33578cd8dd3ba91a4d/src/05293013AC/bank1.asm#L8017). Entry 1D42A/1558C. All five Lookup2D calls use EngineRpm; instruction sequence identical.

| Legacy table | Proposed alias | A ROM / RAM | B ROM / RAM |
|---|---|---|---|
| KnockNoiseMax | KnockNoiseMax | 1C97 / F8370 | 1CAF / F838A |
| KnockNoiseLearnWeight | KnockNoiseMin | 1C8B / F8371 | 1CA3 / F838B |
| KnockSensorCheckRpm | KnockMapThresholdRpm | 1C63 / F836E | 1C7B / F8388 |
| KnockWindowRpm | KnockNoiseFilterWeightRpm | 1C7F / F836F | 1C97 / F8389 |
| KnockRetardMaxRpm | KnockSensorSignalMinRpm | 3DAD / F837D | 3DD8 / F8397 |

RAM names in table order: KnockNoiseDA6, KnockNoiseDA7, KnockMapThreshold, KnockWindowFactor, KnockSensorCheck. Identical stock raw decimal (x,y) pairs: max (48,58),(80,58),(112,68),(144,76),(176,76); min (48,22),(80,22),(112,22),(144,27),(176,27); MAP (255,146); weight (83,224),(94,245); diagnostic min (255,0).

KnockCylinderRetard L1D70E/L15872 multiplies old learned noise by the weight and KnockSignal by complementary weight (256-weight, saturated to 255 if overflow); adds high product bytes with carry handling and saturates overflow to 255. The result is bounded to min/max (upper check first); exact CPU16 rounding pending fixtures. KnockWindowRpm is an old-sample retention coefficient, not a direct timer window length. KnockSample L1D4D2/L15634 filters channel 1 by ADD/ROR; filtered signal >= KnockSignalMax OR below KnockSensorCheck qualifies HwErrorFlags.6 unless FaultSet06.3 already set. Channel 2 is analogous (HwErrorFlags.5, FaultSet0B.3), gated by ROM 031F.6. Stock lower threshold zero makes the unsigned lower failure branch impossible. This is not a final DTC lifecycle proof.

MAP equality differs by consumer: KnockLearn/KnockLearnUpdate reject below threshold; KnockSample reloads countdown at MAP >= threshold and rejects retard below threshold; KnockCylinderRetard background-noise learning rejects MAP >= threshold (L1D68E/L157F2).

Existing table descriptions and y units mult256 (lower noise bound) and spark (diagnostic minimum) are misleading. Correct A/B hand overlays, port copies, then generated catalogues and XDF as a coordinated migration; independently audit sibling images before claiming equivalent use. No changes to symbols, units, binary or source instructions in this documentation-only pass. Z-relative contextual address review, remaining monitor conditions, regeneration, exact-ROM fixtures and CI pending.

## Canonical knock lookup and RAM names (2026-11-26)

The preceding proposed aliases are now canonical for families A/B only. The four table migrations are KnockNoiseLearnWeight -> KnockNoiseMin, KnockSensorCheckRpm -> KnockMapThresholdRpm, KnockRetardMaxRpm -> KnockSensorSignalMinRpm, and KnockWindowRpm -> KnockNoiseFilterWeightRpm. Four RAM migrations are KnockNoiseDA6 -> KnockNoiseUpperBound, KnockNoiseDA7 -> KnockNoiseLowerBound, KnockWindowFactor -> KnockNoiseFilterWeight, and KnockSensorCheck -> KnockSensorSignalMin. All addresses are those listed above; KnockNoiseMax and KnockMapThreshold retain their names.

Both hand overlays and four port table/RAM maps, two families' equates/bank0/bank1, four stock XDFs and two family catalogues are synchronized. The A/B sibling images inherit the family overlay; separate catalogue files for the siblings are not present. Historical names above are preserved for provenance, and other families are not renamed. Exact inverse substitution of the eight identifiers restores the six original ASM texts; the XDF embedded-data declarations and equations are unchanged by the name migration. JSON parse, address and duplicate-name checks passed. This is source-level validation, not a completed ROM rebuild, generator rerun or CI result.

## Register names and GPT bit notes (2026-12-02)

The port had matched two reference RAM names to module registers: `CrankPeriodSum` ($0AFC in the
reference) to TIC1 at $FF90E and `RpmForBus` ($0AD0) to the QSPI receive word RRC at $FFD18, in all
six 128 KiB ports. Both now carry their register names; `tools/port.py` no longer carries a RAM name
onto offsets $7000-$7FFF. `annotations/bits.json` had TFLG2/TMSK2 bits 4 and 5 swapped; per the GPT
Reference Manual bit 5 is PAOVF/PAOVI and bit 4 PAIF/PAII (consistent with ICR $B340 putting PAIF on
vector $40 and with `Isr_GPT_PAOverflow` clearing bit 5). The `CrankSyncFlags` notes now describe
bit 5 as the expected cam level and bits 2-0 as the reference counter. All seven tracked sources
regenerated; every image rebuilds byte for byte. Comments and operand names only.

## Names carried by aligned code (2026-12-21)

A probe aligned code-identical routines between images and compared their operands. Changes from
it (neon 3d8d8c2, 66102e9 and the family C commit after them):
- 05293013AC: 24 unnamed routines named after their identical 04887050 routines.
- 04887050: the SCI byte sender $12F36 is SciSendByte again (it was hand-named SciPutByte while the
  carried SciSendByte sat on $12FA2, now DiagOptionCode).
- 04887050 / 05293013AC: misfire counters named from the code (MisfireCylA0-A5 and B0-B5 per
  cylinder, MisfireTotalA-D, MisfireRecentA-D, MisfireCylFailA/B, MisfireWindowsB/D,
  MisfireRpmDropCount); $00A4 / $00AC are O2HeaterFlags, not MonStatusO2Sensor4.
- 05007038 / 05293148AA: the knock and EEPROM names of this review now also apply to family C
  (KnockChannel1/2Filtered, KnockSensorCheckCounter, KnockChannel1/2Raw, KnockNoiseLevel,
  EepromDataLow, EepromReadbackTableOffset); MisfireRecordD9 moves to $0111 (the misfire record,
  as in the race review) and $00DB is MonRecordC7; FreezeFrame00/01/0A/0C, IdleDeadband and
  FuelCorrections7E0 named.
- Reference 05293190AC and the 256 KiB images: KnockSample6CE/6CF/6D0 and KnockSampleA89/A8A
  are KnockChannel1/2Filtered, KnockSensorCheckCounter and KnockChannel1/2Raw, as on A/B/C.
- 05269854: src regenerated from its current annotations (byte-identical); knock $0163/$0320/$0321
  and the misfire counter region $0222-$023D take the 04887050 names (same layout, identical code).
- Open, to be looked at later: family C $05AC (KnockCylRetardMax) against reference
  KnockSensorCheck / 04887050 KnockSensorSignalMin; reference against family C names
  MonStatusO2Resp1/2 / MonStatusO2Sensor1/2, IoDriver6E / IoOcChan0, IdleMonTimer / PspSwitch667,
  SwitchMonFlags / MonFlags09D (few or mixed code matches); 04887050 against 05269854: applied on 2026-12-21, 564 RAM
  names carried from A to the same addresses on 05269854 (identical code, at least two agreeing
  instructions each, no conflicts); the probe now finds 738 same-named bytes and none left unnamed. The same day 50 routine names
  (EgrOutputControl and SciSendByte/DiagOptionCode as on 04887050) and 236 table and scalar entries
  were copied the same way (same addresses, identical readers); the limited 05269854 XDF is unchanged.
  Open: 05269854 names eight tables that 04887050 leaves generic (for example
  SparkLowSpeedCoolantDefault, IdleRateStepPositiveDrive) and reads 04887050 ResetCoolantInit2 as
  BatteryTempAlternateCurve; carried back the same day: 04887050/04887051 take the nine 05269854
  names, 05293013AC/05293014AC take them at their own addresses (same readers), with EgrSpark
  ($1823) and four routine names (PurgeCellCheck, DiagStatusBits, FuelSysTooLean1/2Monitor).
  $4054 on A/B is BatteryTempAlternateCurve (was ResetCoolantInit2).
- Family C (05007038/05293148AA), same day: the misfire counters named from its own code
  (MisfireCylA0-A5 $02AA-$02AF, MisfireTotalA $02B1, MisfireTotalC $02B3, MisfireCylFailA $02B4,
  MisfireCylB0-B5 $02B5-$02BA, MisfireTotalB/WindowsB/WindowsD/TotalD $02BB-$02BE, MisfireCylFailB
  $02BF, C-only MisfireCylFailAlt $0309 for the ClosedLoopMonFlags bit 6 path; C has no recent
  counts); six tables named as on 04887050 (SparkLowSpeedCoolantDefault/Drive $203A/$2044,
  IdleRateStep* $2090-$20B4). Not applied: C keeps EmptyHook08872 and EmptyHook0AE60 (they are empty
  stubs where 04887050 calls FlexFactorApply and MtvTiming); the generic CalcSparkD* names differed
  between B and C; fixed in the spark pass below.
- 256 KiB images (owner decision 2026-12-21, new hand files `annotations/hand/05269833AH/` and
  `annotations/hand/05032017AA/`, listed in `HAND` of `tools/port.py`): 05269833AH RAM $0A1B
  BusTempRaw3, $0A22 PciRxFlags, $0DA0 IdleSparkSteps, $100C IoIrqEnable and table $21FE
  AcEngageSparkHoldSensor; 05032017AA RAM $0A8F KnockSignal, $0D03 (now SparkTermBase, see below), routines
  $0C4A4 DelayLoop and $12AE6 StartPulseCurrent, table $09E2 ColdSoakMapScale. Not applied: names
  the reference gives one table but these images read from several (PartThrottleMapScale), a
  constant that equals a table address in ObdRequestIdSet, and pairs where both sides already have
  names (05269833AH $065C EgrMonFlags2 vs reference Tcc65C, LdpFlags3 vs LdpPurgeTestFlags).
- Spark terms (owner decision 2026-12-21): every byte that CalcSpark adds into the spark advance is
  named after the routine that writes it, the same on every image: SparkTermBase (CalcBaseSpark;
  was FlexSparkValue), SparkTermFlex, SparkTermBaro, SparkTermEgr, SparkTermCoolant
  (CoolantSparkCalc), SparkTermCoolantCorr (SparkCoolantCorr), SparkTermAfterStart, SparkTermHook,
  SparkTermSurge, SparkTermDecel, SparkTermTipIn, SparkTermHighSpeed, on A also SparkTermTrim and on
  A/B/C SparkTermSpeed; the clamped sum is SparkAdvanceSum (was CalcSpark6D3). The old address names
  (CalcSparkD05-D10) were shuffled on A/B/C/05269854: there CalcSparkD0E held the decel term and
  CalcSparkD0B the tip-in term (on C CalcSparkD05 was the base and CalcSparkD0E the tip-in term).
  Reference, ports, family hand files, 05032017AA and 05269854 were changed and checked against the
  STAA after each producer call in CalcSpark; ReCore Spark V2 checks use the new names.
- Decel fuel cut-off and charging tables (2026-12-21): the six FuelCutControl tables of A/B/C (and
  05269854) were generic; named by their role in the code (DecelCutMapThreshold, DecelCutDelay,
  DecelCutMinRpmCoolant/FieldDuty for ControlFlags943 bit 0 clear, ...Coolant2/FieldDuty2 for bit 0
  set) with DecelTimer and DecelResumeTimer (A $05B2/$05CE, B $05C2/$05DE, C $044E/$044F); the
  reference descriptions had the bit 0 condition inverted and are corrected. A/B $4064 is
  ChargeVoltsBattTemp (charging voltage target against battery temperature, held at $D8 or above;
  was ResetCoolantInit).
- Structurally different routines (2026-12-21): tables still generic in routines whose table reads
  differ from the reference were named by their role in the code. A/B (and 05269854):
  FlexEthanolCurve, FuelSenderCurve/FuelSenderCurve2, MisfireDevCurve, MisfireEnableTime/Rpm,
  SpeedCtlSpeedMin, TccHold/ApplyThrottleMax/Min (the apply set is selected by ControlFlags943 bit 5,
  the lock-up bit that the reference keeps in bit 7), and two tables with no reference counterpart:
  IdleTargetRunTimeAdder and IacDriveBaroFactor. Family C: IdleTargetRunTimeAdder,
  MisfireEnableTime/Rpm, SpeedCtlSpeedMin2, ResetCoolantFuelInit, ResetCoolantInit2 (RAM $000D
  ResetCoolant2) and FuelSysLimitPurge. Purge duty: the reference had PurgeDutyPart and
  PurgeDutyClosed swapped (PurgeDutySelect reads the "closed" table while ThrottleState bit 7,
  throttle open, is set); swapped back on the reference and named on A/B/C/05269854 the same way.
  O2SparkTrimCalc on families A/B (2026-12-22): $1C16C (A, 05269854) / $142CE (B) is
  O2SparkTrimTablePtrs, four words pointing to the bank-0 tables O2SparkTrimPos, Neg, PosPN and
  NegPN ($1A50/$1A5E/$1A6C/$1A7A on A, $1A68-$1A92 on B; +2 for a negative trim, +4 with DriveFlags
  bit 5). The lookup runs only while the trim lies strictly between O2SparkTrimWindowLow/High
  ($1A4F/$1A4E on A, $1A67/$1A66 on B), once per bank, into O2SparkTrim1/2 ($06B8/$06B9 on A,
  $06C6/$06C7 on B). `tools/caltables.py` now follows such pointer tables, so the four tables
  appear in the A/B XDFs and catalogues (other families unchanged).
  The last three unnamed family B routines (2026-12-22): $0DCB0 is GptRegisterCheck3 (HardwareCheck,
  HwCheckCode $28-$2C, the same check as A's GptRegisterCheck3 except that PACTL is tested with
  LDAA/ANDA instead of BRSET); $1E638 is MilLampRefresh (LDAB ControlFlagsC39, then falls into
  MilLampOutput; called from Reset and ObdMonitorRecords); $1F6A6 is ObdMonitorAllEntry (Scratch2 = $FF,
  then the ObdReadiness body, as on A $1F63E). MilLampRefresh replaces the misleading EmptyHook1BCFA
  on A ($1BCFA, also 05269854) and names L19E9A on family C.
  Open bit meanings on families A/B (2026-12-22): O2TestFlags bit 2 is the confirmation phase of the warm O2
  no-activity test (P0134/P0154/P0140/P0160): O2ActivityWarm sets it once a sensor has sat in the mid band
  for $15 counts, drives IoCtl12 bit 14 and reports the sensor if it then stays at or above a calibrated
  voltage for $2A counts; O2HighVoltMonitor only skips while it is set (the earlier text had it clearing
  the bit), and on B MonTaskC leaves IoCtl12 bit 14 on while it is set. EgrMonFlags bit 1 latches a failed
  EGR monitor result for the drive cycle (no instruction clears it) and keeps $0270 bit 7 set after the
  monitor has finished. ControlFlags943 bit 5 on B is the same torque converter lock-up bit as on A (same
  TccLockupControl, FanOutputControl and AcClutchSpark code). O2ResetFlags bits 7/6 are the trim resets
  that O2ResponseMonitorBank1 and O2ResponseMonitorBank2 request through their descriptor masks; bits 3-0 are not used on A/B.
  A duplicated "QSPI driver bit" phrase was removed from the ControlFlags943 bit 2 / ControlFlags944 bit 5
  texts.
  05269833AH (2026-12-22): $065B/$065C are ObdRec65B/Tcc65C as in the reference (TccMonitor tests and
  sets $065C bit 7 and MonitorFlagsClear clears both bytes with the same code; the carried names
  EgrPosMonFlags2/EgrMonFlags2 were wrong). LdpFlags3 stays: the reference LDP routine has an extra test of
  LdpPurgeTestFlags bit 4 that 05269833AH lacks, which the aligned-code probe had paired with the
  neighbouring LdpFlags3 test. The bits that `tools/flag_xref.py --all` reported for this image now have
  their own texts in annotations/hand/05269833AH/bits.json: EventSparkFlags bits 3/2 hold the per-event spark
  states A/B (bits 7/6 in the reference); EgrFlags2 bits 6/5 are the step-once flags of the simpler P0404
  EgrPositionMonitor; SystemFlags945 bit 0 is a PCI poll pending at the end of the QSPI transfer; O2CheckEnable
  tests ObdPriorFailO2 bits 4/5 instead of O2MonFlags bits 4/5; the bits no instruction touches here
  (BusMsgFlags 1/2, EgrFlags2 2/4/7, EgrZeroFlags 2, EventSparkFlags 0/6/7, IoDriver6E 7, PciRxFlags 1-4,
  PurgeFlags2 5, PurgeFlowTestFlags2 6, SystemFlags945 2) are marked as not used. The cross-check reports
  none of these items any more.
  Disputed names resolved (2026-12-22, from each image's own code):
  - Family C $05AC is KnockSensorSignalMin, as on A/B: KnockSample compares the filtered knock signal of
    each channel with it (below it, or at/above KnockSignalMax, raises the sensor error in HwErrorFlags);
    nothing else reads it (the earlier note that KnockCylinderRetard reads it does not hold). C's knock
    lookup block (KnockNoiseCalc) now carries the A/B names of 2026-11-26: tables $1F6B
    KnockMapThresholdRpm, $1F79 KnockNoiseFilterWeightRpm, $417E KnockSensorSignalMinRpm (they were one
    table off: KnockNoiseLearnWeight, KnockSensorCheckRpm, KnockRetardMaxRpm) and RAM $059E
    KnockNoiseFilterWeight (was KnockNoiseLevel), $059F/$05A0 KnockNoiseUpperBound/LowerBound.
  - MonStatusO2Resp1/2 on C ($00BA/$00BB), corrected the same day: C's own OBD monitor table ($1EE60,
    13 rows) puts them on rows 2/3 with the fault rows of P0133/P0153, as the reference's
    MonStatusO2Resp1/2, and AcClutchControl and ObdMonitorBits test them as the reference tests those.
    The first resolution kept MonStatusO2Sensor1/2 because of their bit texts, but those texts had been
    carried from the reference by name, not read from C. Also from the table: $00B8/$00B9 are
    MonStatusCatBank1/2 (rows 0/1, P0420/P0432), and the row 7 byte (A/05269854 $00AF, B $00B7, C $00BC,
    was MonStatusO2Sensor4 on C) is MonStatusO2Heaters: the 128 KiB families have one heater monitor
    row where the 256 KiB images have four (MonStatusO2Sensor1-4). 05269854 $00B2 is MonStatusMisfire
    (row 12), as on A.
  - IoDriver6E / IoOcChan0: on C $086E was named IoOcChan0, but it is the reference's IoDriver6E
    (Reset writes $2000, ChargeControl, Isr_PIT, HardwareCheck); $0824, which Reset clears with
    IoOcChan1-3, is IoOcChan0. Checking the same reset sequence showed that A, B, C and 05269854 had
    IoDriver6C on $084E: $084E/$0850 are IoPurgePwmA/B (PurgeDutyOutput only, as in the reference) and
    $086C is IoDriver6C (Reset, HardwareCheck, PurgeDutyOutput). $086E is IoDriver6E on all four.
  - C $02D1 is IdleMonTimer (was PspSwitch667): IdleRpmMonitor and CalcEngineRpm use it as the
    reference uses IdleMonTimer, IdleDropCount/IdleDropRpmRef follow it, and C has no PspSwitchMonitor.
  - C $00B5/$00B6 are ObdPriorFailSwitch/ObdPriorFailO2 (were MonFlags09D/09E): the two-trip latches
    that pair with SwitchMonFlags and O2MonFlags, the canonical names of
    [diagnostic-symbol-canonicalization.md](diagnostic-symbol-canonicalization.md). SwitchMonFlags stays.
Every image rebuilds byte for byte. Comments and operand names only.
