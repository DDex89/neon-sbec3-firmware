# OBD monitors by family (2026-12-22)

Russian version: [../ru/obd-monitors-by-family.md](../ru/obd-monitors-by-family.md).

Read-only survey for the ReCore OBD item (owner request 2026-12-21): which OBD monitors each stock
image has, which it runs, and which the older families lack. Taken from each image's own code and
data; no change to any image. For the hardware side see
[hardware-compatibility-matrix.md](hardware-compatibility-matrix.md).

## Sources in the code

- **Monitor table** read by `ObdMonitorMain`, 20 bytes per row: status byte (`MonStatus*`), run
  period, fault table row (or a record for monitors with several codes), three condition lists,
  result byte. 128 KiB: 13 rows at $1F000 (A, 05269854), $1F006 (B), $1EE60 (C). 256 KiB: 16 rows
  at $20000.
- **Option table** read by `ObdRecordFlags` at reset and on a code clear: one option byte and mask
  per row; a set bit enables the row (status bit 7). 128 KiB: $1F550 (A, 05269854), $1F5D0 (B),
  $1FAE8 (C), option bytes $0328-$032A; 256 KiB: $20CBE (05293190AC), $20C94 (AH/AI/AJ),
  $20C96 (05032017AA), option bytes $033E/$033F.
- **Fault table** (P-codes) and the **monitor routines**.

## Monitor rows and what each image enables

The 128 KiB families have one row for all O2 heaters (row 7, a record with the heater codes); the
256 KiB images have one row per heater (P0135, P0155, P0141, P0161). The other twelve rows are the
same in all families. B reaches its catalyst rows through a record instead of a fault table row.

| Monitor | 04887050 | 04887051 | 05293013AC | 05293014AC | 05269854 | 05007038 | 05293148AA | 05293190AC | 05269833AH | 05269833AI | 05269834AJ | 05032017AA |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Catalyst bank 1 (P0420) | on | on | on | on | on | on | on | on | on | on | on | off |
| Catalyst bank 2 (P0432) | off | off | off | off | off | off | off | off | off | off | off | off |
| O2 response 1 (P0133) | on | on | on | on | on | on | on | on | on | on | on | off |
| O2 response 2 (P0153) | off | off | off | off | off | off | off | off | off | off | off | off |
| EVAP purge flow (record) | on | on | on | on | off | on | off | on | on | on | on | off |
| EGR flow (P0401) | on | on | on | on | on | on | on | on | on | on | on | off |
| Leak detection pump (record) | on | on | on | on | off | on | off | on | on | on | on | off |
| O2 heaters, one row (record) | on | on | on | on | on | on | on | - | - | - | - | - |
| O2 heater 1 (P0135) | - | - | - | - | - | - | - | on | on | on | on | off |
| O2 heater 2 (P0155) | - | - | - | - | - | - | - | off | off | off | off | off |
| O2 heater 3 (P0141) | - | - | - | - | - | - | - | on | on | on | on | off |
| O2 heater 4 (P0161) | - | - | - | - | - | - | - | off | off | off | off | off |
| Fuel system lean 1 (P0171) | on | on | on | on | on | on | on | on | on | on | on | off |
| Fuel system lean 2 (P0174) | off | off | off | off | off | on | on | on | on | on | on | off |
| Fuel system rich 1 (P0172) | on | on | on | on | on | on | on | on | on | on | on | off |
| Fuel system rich 2 (P0175) | off | off | off | off | off | on | on | on | on | on | on | off |
| Misfire (record) | on | on | on | on | on | on | on | on | on | on | on | off |

Notes:
- Bank 2 rows (P0432, P0153, sensors 2/4 heaters) are off in every image: these are four-cylinder,
  single-bank engines. Family C and the 256 KiB images still enable the bank 2 fuel system rows.
- 05269854 (1996 PL, export calibration) has the purge flow and leak detection rows off.
- 05032017AA has every row off: its option bytes $033E/$033F are $00. It is the 2001 JR 2.4 L
  turbo calibration for Mexico (Chrysler flash availability list, see the hardware matrix), so no
  OBD-II monitoring is expected there.

## Monitor routines

Routines found under the same name in some families but not in others (names from the annotations;
a missing name can also mean the routine exists but was not named, so this list is a lead, not proof):

| Routine | A, B, 05269854 | C | 256 KiB |
|---|---|---|---|
| CatMonitorBank1/2 | yes | - | - |
| CatMonitorBank1, CatTempMonitor (catalyst temperature model) | - | yes | yes |
| EgrMonitorTask | yes | - | - |
| EgrFlowMonitor | - | yes | yes |
| EgrPositionMonitor (linear EGR, P0404-P0406) | - | - | yes |
| CoolantWarmupMonitor | yes | - | - |
| MapSensorMonitor | yes | yes | - |
| O2DownResponseMonitor | yes | - | - |
| O2HighVoltMonitor | yes | yes | - |
| O2LowVoltMonitor | - | yes | - |
| CamCrankMonitors, CamMonitors, SwitchMonitors (grouped monitors) | - | - | yes |
| PurgeMonitorArm/Limit/ValueInit/ValueMin | - | - | yes (not AH) |
| WotLeanMonitor | yes | - | yes |

Common to all: brake switch, park/neutral, power steering switch, TCC, VSS, thermostat, idle rpm,
charging high/low, fuel sender, cam sensor, cam/crank sync, fuel system lean/rich, O2 heater, O2
idle, leak detection pump, vacuum leak, misfire, speed control cancel.

## Fault codes the code reports

Counted strictly: a P-code counts when an instruction loads its fault table row address or the
monitor table points to it. Codes reported through descriptor lists inside the monitors are not
all counted, so "only in" lists are lower bounds. The fault tables also hold codes nothing refers
to (about 40 in each 128 KiB table, for example cylinders 7-10; 2 in the 256 KiB tables).

- 04887050 and 05269854: the same set. A and B differ in P0106, P1296 and the catalyst codes
  (reached through B's record).
- C against B: C adds P0705, P0106 (key-on MAP check) and P1482-P1484; the strict count also listed
  P0121-P0123, P0132, P0152 and P0743, but A and B report those through descriptor tables (see the
  per-monitor table below). B has P0139, P0176, P0178, P0179, P1298 that C does not use.
- Only in the 256 KiB images: P0135, P0155, P0141, P0161 (per-sensor heater rows), P0404, P0405,
  P0406 (EGR position), P0460, P0462, P0463 (fuel level circuit), P0645 (A/C clutch relay),
  P0320, P0234, P0243 (05032017AA, turbo), and Chrysler codes P1105, P1243, P1281, P1389, P1478,
  P1479, P1594, P1595, P1597-P1599, P1602, P1682, P1683, P1685-P1687.
- Only in the 128 KiB images: P0139, P0705, P1296.
- 05293190AC, 05269833AH and 05269833AI differ only in P1602 and P1695.

## Condition lists per monitor (2026-12-22)

Each monitor row points to three condition lists. `ObdMonitorMain` handles them the same way in all families; this was checked in 05293190AC, 04887050 and 05007038:

- **List 1.** If it fails, the row's status bits $C9 are cleared and the monitor is reset for this pass. In practice this is the "no stored fault that would spoil the test" list (`FaultMem*` bytes that must be clear).
- **List 2.** If it fails, DiagStatusFlags bit 0 is set: the enable conditions are not met.
- **List 3.** It is checked only while status bit 4 is set or the row's byte 5 bit 6 is set. If it fails, DiagStatusFlags bit 1 is set: the running conditions failed.

Every image's source now lays out these lists with each entry decoded. The 128 KiB images have their monitor table declared at $1F000, $1F006 or $1EE60, and 05269833AH/AI/34AJ and 05032017AA at $20000. The option-bit table is declared too. In the images other than 05293190AC the lists keep the name `CondListXXXX`, and their header says which monitor row and list uses them. The table gives the number of entries in lists 1/2/3:

| Row | 04887050/51 | 05293013AC/14AC | 05269854 | 05007038, 05293148AA | 05293190AC, 05269833AH/AI/34AJ | 05032017AA |
|---|---|---|---|---|---|---|
| Catalyst bank 1 | 10/9/3 | 10/9/3 | 14/9/2 | 16/4/8 | 19/4/12 | 0/0/0 |
| Catalyst bank 2 | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 | 19/4/12 | 0/0/0 |
| O2 response 1 | 10/10/0 | 9/10/0 | 14/9/0 | 16/1/4 | 20/1/5 | 0/0/0 |
| O2 response 2 | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 | 20/1/5 | 0/0/0 |
| Purge | 10/7/6 | 10/7/6 | 14/13/1 | 19/2/6 | 23/3/15 | 0/0/0 |
| EGR | 11/12/2 | 11/12/2 | 14/12/1 | 18/4/6 | 21/4/14 | 0/0/0 |
| Leak detection pump | 10/4/0 | 10/4/0 | 0/0/0 | 5/0/1 | 17/0/2 | 0/0/0 |
| O2 heaters (128 KiB: one row; 256 KiB: four rows) | 5/0/0 | 5/0/0 | 13/0/0 | 15/0/0 | 15/1/1 each | 0/0/0 |
| Fuel system lean 1 | 10/6/0 | 10/6/0 | 12/7/0 | 16/2/2 | 20/2/5 | 0/0/0 |
| Fuel system lean 2 | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 | 20/2/5 | 0/0/0 |
| Fuel system rich 1 | 10/7/0 | 10/7/0 | 12/7/0 | 16/2/5 | 20/2/6 | 0/0/0 |
| Fuel system rich 2 | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 | 19/2/6 | 0/0/0 |
| Misfire | 6/8/0 | 6/8/0 | 13/6/0 | 15/3/2 | 17/2/7 | 0/0/0 |

What follows from the table:

- **Lists are calibration.** 05269854 shares its code base with 04887050, yet its lists are longer. The newer families hold more conditions in the lists, and their list 2 is shorter. In list 1, more stored faults block each monitor.
- **The second-bank rows of the 128 KiB images have empty lists.** Those monitors are off anyway (the option bits and the hardware profiles).
- **05032017AA has every list empty**, which matches its monitor options all being $00.

The detail of every entry is in each image's `src/<PN>/bank0.asm`. Which fault code blocks which monitor in each image, entry by entry, is in [obd-pcode-blocking.md](obd-pcode-blocking.md) (generated by `tools/obd_pcode_blocking.py`, 2026-12-23). Which OBD-II modes, PIDs and TIDs each image answers is in [obd-services-by-family.md](obd-services-by-family.md) (`tools/obd_services.py`).

## Paths into the lists and writers of what they test (2026-12-28)

[tools/obd_condition_writers.py](../../tools/obd_condition_writers.py) reads `build/<PN>.bin` and the generated lists. It answers two questions for each image with sources.

**Paths.** Every call of ConditionTable has a resolved list pointer:

| Images | Calls | From the monitor table | Immediate list |
|---|---|---|---|
| 04887050, 05293013AC, 05269854, 05007038, 05293148AA | 7 | 3 (ObdMonitorMain, LDY $08/$0A/$0C,X) | 4 (O2HeaterMonitor 2, MisfireEnableCheck 2) |
| 05293190AC, 05269833AH/AI, 05032017AA | 13 | 3 | 10 (O2HeaterMonitor 8, MisfireEnableCheck 2) |

The table-driven calls take the list from the row (+8, +A, +C), and those rows are decoded already. No call takes its pointer from anywhere else. Every entry uses one of the four test codes that ConditionTable's jump table handles (0, 2, 4, 6).

**Writers.** For each entry the tool looks for direct Z-relative writes of the tested bits (an overlapping bit mask, or a byte or word store). Without one, an entry is assigned to the indexed writers already known: the fault reporting code for FaultMem/FaultSet, and ObdMonitorMain for row status bytes.

| Image | Entries | Direct writer | Fault bytes (indexed) | Other |
|---|---|---|---|---|
| 04887050 | 156 | 73 | 82 | 1: DriveFlags bit 4 |
| 05293013AC | 155 | 73 | 81 | 1: DriveFlags bit 4 |
| 05269854 | 173 | 67 | 106 | none |
| 05007038, 05293148AA | 188 | 51 | 137 | none |
| 05293190AC, 05269833AH/AI | 424 | 133 | 289 | 2: mask $00 |
| 05032017AA | 0 | | | |

- **DriveFlags bit 4 (A and B).** List 2 of the O2 response row needs this bit clear. No instruction sets, clears or tests the bit, and DriveFlags has no whole-byte store, so the bit keeps the zero that Reset's clear loop leaves. The entry always holds. The bit text now says so.
- **Mask $00 (05293190AC, AH, AI).** List 3 of the purge and EGR rows each has an entry "MonStatusO2Resp2 needs clear" with mask $00. BITA (or ANDA/EORA) with $00 gives zero, so the entry always holds. The source comment now says "tests no bit: always holds".
- No direct-written bit test is written in one direction only.

Limits: this is static analysis of the decoded code. It does not prove that some other computed store never reaches a tested byte. The 421 indexed store sites of 05269854/04887050 ([catalogue](../catalogue/05269854.md)) are not traced one by one.

## Two monitors read in detail (2026-12-23)

**O2 heater test after key-off** (O2HeaterMonitor, called on power-down). Each sensor has a
descriptor: A and 05269854 at $17456, 4 × $21 bytes; B at $1A0D6, C at $17BF8 and the 256 KiB images
at $28CD0, 4 × $2A bytes (the longer form adds the mode 6 records and a "completed by count" flag,
O2HtrCountDone). The test runs in stages (O2HeaterSample):

1. Start: the sensors that are fitted and free of faults are marked active (O2HeaterFlags high nibble).
2. After O2HeaterSampleTime: two ADC readings per sensor, with IoCtl12 bit 13 set (O2HtrSampleN) and
   clear (O2HtrSampleRefN); their difference is O2HtrDeltaN. A sensor whose delta is already above
   O2HtrStartDeltaMaxN leaves the test.
3. Every 32 steps: a sensor whose delta rose by O2HtrDeltaRiseMinN is marked responding; the stage
   waits up to O2HeaterSettleTime for all of them. The reading then becomes the base (stored in
   O2HtrDeltaN) and TR0 bit 12 is driven.
4. The test moves on once a reading falls by O2HtrDropStartN below its base.
5. Each sensor completes when its reading has fallen by more than O2HtrDropDoneN, or after more than
   O2HtrFallCountMaxN falling steps. O2HeaterFlags2: high nibble tested, low nibble failed (still in
   stage 4 at O2HeaterTestTime, or still in the test after O2HeaterCountMin passes).

Start conditions differ: A, B and 05269854 need BatteryVolts2 at or above O2HeaterVoltsMin, RunTime at
or above O2HeaterRunTimeMin and more cruise than idle (O2HtrCruiseCount minus O2HtrIdleCount above
O2HtrCruiseExcessMin); C and the 256 KiB images test O2ActivityFlags bit 2 instead. Correction: on A and
B the name O2HeaterRunTimeMin had been carried onto the voltage constant ($2566/$2580); the run time
constant is the next one ($2567/$2581).

**Purge flow test** (PurgeFlowTest). A, B and 05269854 use their own test: at idle in purge cell 1 the
purge command is ramped up from its start value (PurgeTestRamp, PurgeTestRampUp/Down) and the test
looks for a response against the values taken at the start (PurgeTestState bit 3): IAC drop
(PurgeFlowIacDrop), filtered short-term trim drop (PurgeTestTrimDrop), RPM rise (PurgeTestRpmRise) or
spark drop (PurgeTestSparkDrop). PurgeFlowFailCount tests without a response set the purge flow
failure. C and the 256 KiB images run the later test with the leak detection pump state, filtered
trims and a settle time (PurgeFlowTestFlags/PurgeFlowTestResult).

## Per monitor: what the older families lack and whether it can be carried

Checked again with references through descriptor tables (the strict count above misses them): a
code counts when an instruction loads its fault table row, or a table that an instruction loads
holds the row address or row number. The fault tables of all families share their row numbering,
which makes rows comparable directly.

| Monitor or code | In 128 KiB families | Carry into A/B/05269854? |
|---|---|---|
| O2 heater per sensor (P0135, P0141) | yes: the one heater row reports per-sensor codes through its record ($1F134/$1F138 on A) | nothing to carry; only the readiness row is shared |
| Engine cold too long (row $21, blink code 17) | yes, same row and routine (ThermostatMonitor); 256 KiB gives it P-code P1281 | only the P-code (fault table bytes); optional |
| Fuel level sender (rows $95-$97, blink code 42) | yes (FuelSenderMonitor); 256 KiB gives them P0462, P0463, P0460 | only the P-codes; optional |
| Battery temperature sensor (row $47, blink code 44) | yes; 256 KiB gives it P1478, A also reports P1492/P1493 | only the P-code; optional |
| MAP check at key-on (P0106) | C only (MapSensorMonitor: MAP against baro before the engine runs, counter $0210) | yes: logic only, inputs exist (MAP, rpm, crank/cam flags, baro); needs a counter byte, two flag bits and three calibration bytes |
| Catalyst temperature (P1482, P1483, P1484) | C only (CatTempMonitor, curve CatTempSensorCurve on the air temperature input slot) | needs a catalyst temperature sensor on that input; not for the units without it |
| EGR position (P0404, P0405, P0406) | none | needs a linear EGR valve with a position sensor; the older units drive a vacuum EGR solenoid |
| Fuel level circuit as an ADC input | the 256 KiB code reads FuelSenderRaw | see fuel level sender above; the input path differs |
| Transmission fan relay (P1479), SKIM (P1685), bus timeout (P1687) | none | needs the output, the immobiliser or the PCI bus |
| PCM not programmed (P1602) | none | not needed |
| 05032017AA (2001 JR turbo) codes: P0234, P0243, P1105, P1243 (boost), P0320, P0645, P1389, P1594, P1595, P1597-P1599, P1682, P1683, P1686 | none | turbo codes need a turbo; the others are another vehicle's hardware and numbering |

Also between the 128 KiB families: A, B and 05269854 report P0139 (O2DownResponseMonitor) and
P1296/P0106-numbered 5 V supply checks that C does not use; C has P0705 (HardwareCheck, Reset).

Result: apart from the hardware-bound monitors, the older families already run the same monitors as
the newer images; most differences are P-code numbers in the fault table. The one monitor with
logic only that A, B and 05269854 lack is the key-on MAP check (P0106) of family C.

## Correction made with this survey

The monitor tables show that family C's $00BA/$00BB are the O2 response monitor status bytes
(rows 2/3, P0133/P0153), not the heater bytes MonStatusO2Sensor1/2: an earlier resolution on the
same day went by bit texts that had been carried from the reference by name. Renamed to
MonStatusO2Resp1/2; $00B8/$00B9 are MonStatusCatBank1/2, and the row 7 byte of the 128 KiB families
(A/05269854 $00AF, B $00B7, C $00BC) is MonStatusO2Heaters. See
[stock-128k-symbol-review.md](stock-128k-symbol-review.md).

## Decisions (owner, 2026-12-22)

- **P-codes for the engine-cold, fuel level and battery temperature rows**: added as descriptions.
  In the 128 KiB images, rows $21 (blink code 17), $47 (44) and $95/$96/$97 (42) now carry the
  P-code that the 256 KiB images use for the same row: P1281, P1478 and P0462/P0463/P0460. These
  descriptions are in the source comment of the fault table row and in the catalogue page. The data
  is `pcodes_from_256k` in `annotations/hardware_profiles.json`. The image bytes are not changed.
  Writing the codes into the ReCore fault table remains possible later (ReCore TODO).
- **Key-on MAP check (P0106)**: kept as a possible ReCore improvement. It will be considered if
  flash and RAM remain free once the planned ReCore scope is done.
- **Hardware differences per image**: listed in
  [hardware-compatibility-matrix.md](hardware-compatibility-matrix.md), section "Per image".

## Next

Proposal for the owner: carry the key-on MAP check (P0106) of family C into a ReCore module for A
and B (the ReCore targets), with the fault row that A's table already holds for P0106 unused (B already uses its P0106 row for the 5 V supply check, so B needs another row or shares that code), one RAM
counter, two flag bits and three calibration bytes; optional: P-codes for the engine-cold, fuel
level and battery temperature rows. No change until the owner approves the RAM and the hook.
