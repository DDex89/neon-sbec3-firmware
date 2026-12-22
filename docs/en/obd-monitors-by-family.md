# OBD monitors by family (2026-12-22)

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
| CatMonitorSetup, CatTempMonitor (catalyst temperature model) | - | yes | yes |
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
- C against B: C adds P0121-P0123, P0132, P0152, P0705, P0743, P1482-P1484; B has P0139, P0176,
  P0178, P0179, P1298 that C does not use.
- Only in the 256 KiB images: P0135, P0155, P0141, P0161 (per-sensor heater rows), P0404, P0405,
  P0406 (EGR position), P0460, P0462, P0463 (fuel level circuit), P0645 (A/C clutch relay),
  P0320, P0234, P0243 (05032017AA, turbo), and Chrysler codes P1105, P1243, P1281, P1389, P1478,
  P1479, P1594, P1595, P1597-P1599, P1602, P1682, P1683, P1685-P1687.
- Only in the 128 KiB images: P0139, P0705, P1296.
- 05293190AC, 05269833AH and 05269833AI differ only in P1602 and P1695.

## Correction made with this survey

The monitor tables show that family C's $00BA/$00BB are the O2 response monitor status bytes
(rows 2/3, P0133/P0153), not the heater bytes MonStatusO2Sensor1/2: an earlier resolution on the
same day went by bit texts that had been carried from the reference by name. Renamed to
MonStatusO2Resp1/2; $00B8/$00B9 are MonStatusCatBank1/2, and the row 7 byte of the 128 KiB families
(A/05269854 $00AF, B $00B7, C $00BC) is MonStatusO2Heaters. See
[stock-128k-symbol-review.md](stock-128k-symbol-review.md).

## Next

Per monitor, whether it can be carried into an older image: inputs (the EGR position and fuel
level monitors need inputs that only the 256 KiB code reads), RAM, timing and fault table room.
Decisions are the owner's; no patch without approval.
