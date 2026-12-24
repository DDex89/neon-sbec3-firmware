# Routine notes (reference image 05293190AC)

Each `## ADDRESS Name` heading names a routine; the lines under it become the comment block above
the routine in the generated source. Keep the notes short and factual; mark guesses as such.

## 0D08C Reset
Reset entry (vector 0). Sets SK = ZK = $F, SP = $8FFE, Z = $F8000 (RAM base), EK = 0 so that
extended addresses read the calibration in bank 0. Then: SYNCR = $7F80 (512 x the reference: 16.000 MHz), SIMCR,
SRAM at $FF8000, PIT period 7 x 4 / 31250 Hz = 0.896 ms (16.000 MHz system clock) on level 3 vector $38, software watchdog
(SYPCR = $94), chip selects (CSBOOT/CS0 = flash, CS2 = 2 KB external device at $F9000), ports E/F,
GPT (ICR = $B340: level 3, vectors $40-$4B), counts the reset causes from RSR, one nibble each, into ResetCountsExtSw and ResetCountsHltPow, and
continues with the module and RAM initialisation before entering MainLoop.

## 0DC36 MainLoop
Background loop, one pass every 14 PIT ticks (about 12.5 ms). Each pass runs a fixed list of
routines, then one sub-loop group chosen by the lowest set bit of MainLoopCounter (group n runs
every 2^(n+1) passes), then a second fixed list. It then waits for LoopTickCounter to reach $0E,
calling MeasureLoopTime, clears the counter and starts again.

## 0C000 MainLoopCounters
Increments MainLoopCounter. Every 256 passes (3.21 s) increments the saturating Count3s and, while
the engine turns, copies it to RunTime and counts FlexLearnStartCoolantValue down to zero; every 16 passes (201 ms) increments the saturating Count191ms. Stores in
MainLoopPhaseMask a mask of the trailing one bits of the counter: bit n is set once every
2^(n+1) passes, so routines test it to run at a slower rate.

## 08344 Isr_PIT
Periodic interrupt, every 0.896 ms. Increments PitTickCounter and LoopTickCounter (the main-loop
pacing) and runs work selected by the low bits of PitTickCounter: odd ticks every 1.79 ms; ticks
2 mod 4 start the next ADC conversion sequence (ADCTL1 = $24); ticks 4 mod 8 call IacStepperDrive.
Every 24 ticks (21.5 ms) CcdTransmit runs, or PciPitTick with Options032E bit 2. Every tick it also
drives the generator field PWM (IoDriver6E bit 13) with Options0338 bit 1 and calls FanPwmOutputCheck
with Options0334 bit 4. While O2HeaterSample is set the handler does nothing (the counters stop).

## 080B4 UnexpectedInterrupt
Common tail of the handlers for interrupts that should never occur (IRQ1, IRQ3, IRQ5-7, GPT OC1,
GPT PAOV). Each handler first disables its own source, then passes a bit in D; the bit is ORed
into UnexpectedIrqFlags and two words of the interrupted stack frame are saved in UnexpectedIrqStack4 and UnexpectedIrqStack6.

## 0C420 KickWatchdogs
Services both watchdogs: toggles PORTC bit 5 (external watchdog) and writes $55/$AA to SWSR
(software watchdog of the SIM); it does not return itself but falls through into ServiceWatchdog.

## 35A4C DiagWriteRamByte
SCI diagnostic service: stores one received byte into the RAM buffer at $F8700-$F87FF, only after
the RAM access has been unlocked (DiagRamFlags bit 0).

## 35A98 DiagRunRamCode
SCI diagnostic service: checks the downloaded RAM routine (length byte, checksum, last word
$27F7 = RTS) and runs it with JMP $F8700. This is how a tester can execute its own code in the
ECU without reflashing.

## 3D000 EmptyHook
An RTS; called from several places, probably left for development or calibration variants.

## 0C08E Lookup2D
2D table lookup with linear interpolation. X = table, A = input; result in A and B and in
LookupResult. Table: n, flags, then n (x, y) byte pairs with x ascending. Inputs below the first
or above the last x give the first or last y. Flags: $80 unsigned, $20 signed y, $10 steps (no
interpolation), $40 a zero y counts as 256; with flags $00 the table address is kept in Lookup2DC56.

## 0C214 Lookup3D
3D table lookup with bilinear interpolation. X = table, A = row position 0-255 (usually the
result of a Lookup2D scale table), B = column input. Table: rows, columns, signed flag, the
column axis (one byte per column, ascending), then the values row by row.

## 0C28C Lookup3DNorm
As Lookup3D, but both inputs are positions 0-255 and the table has no column axis.

## 0C36A Lookup2DRev
2D lookup on a table whose pairs are stored as (y, x). Used twice.

## 11F40 CalcFuelPulse
Fuel pulse width, called from Isr_GPT_IC1 on every reference event. Base pulse width
(Map - MapOffset) * (256 + K) / 16, zero when MAP is below the offset; part-throttle or WOT
constants and tables are chosen by FuelModeFlags bit 5. The base is multiplied by 1 + v / 256, where v
is the signed value of PartThrottleFuel or WotFuel (rows by MAP through the scale table, columns
by the high byte of EngineRpm). BaroFuelAdder is added at the end; the result goes to FuelPulse and Temp4F6.

## 1105E ScaleByFraction
E = E * (1 + A / 256), saturating at $FFFF; the result is also stored in LookupResult.

## 246A0 FaultListAdd
Called by ReportFault with the fault row index in A. The list of stored faults is $0142-FaultListLast
(newest in FaultListLast, $0149). An index already in the list is moved to the newest place, a new
one pushes the oldest out. FaultListInfo1-3 ($014C-$014A) hold one byte for each of the three newest
entries, cleared for a new entry.

## 24222 FaultListRemove
Removes the index in A from the list $0142-FaultListLast and shifts FaultListInfo1-3 with it.

## 242F2 MisfireFaultLookup
Looks for the misfire fault row ($45AC) among the three newest list entries and returns its
FaultListInfo byte in Scratch9. The third compare reads FaultList6 again instead of FaultList5, so the
third entry is never found; this looks like a slip in the original code.

## 1E418 UnusedCylSparkSet
Never runs: the BRA just before it ($1E416) always jumps over it, here and in families D and E.
Writes CylSparkOverride[CylinderIndex] (RAM $0D7A, one byte per cylinder) = CylSparkOverrideBase
($04A2, only with Options033D bit 0 set and FuelPulseOptFlags bit 1 clear; otherwise A as left by
the code before) + CylSparkOverrideValues[CylinderIndex] ($04A3), signed, held at -128/+127.
The block ends at $1E450; from L1E452 on the code belongs to SparkEventCalc again.

## 1E65C UnusedCylSparkOverride
Never called. Takes the cylinder number in A; if it is below the high nibble of BusInfoByte3, it
returns CylSparkOverride[cylinder] instead of SparkAdvanceD11, but only if the value lies between
$D6 and $62 (signed) and RefPeriodLow passes a limit ($4400 or $0C00 depending on the value);
otherwise SparkAdvanceD11. So the value replaces the spark advance of one cylinder on a request
from the bus, which looks like a test function. It has the same interface as GetSparkAdvance (cylinder
in A, spark advance back in A), and all three callers of GetSparkAdvance load CylinderIndex into A
first, which GetSparkAdvance ignores: GetSparkAdvance looks like the stand-in for this routine.

## 1E656 GetSparkAdvance
Returns SparkAdvanceD11 in A. Its callers (Isr_GPT_OC4, SparkOutputOc2, KnockCylinderRetard) load
CylinderIndex into A before the call, which this routine does not use; see UnusedCylSparkOverride.

## 30802 CcdTxA5FanStatus
CCD transmit slot: sets CcdTxId = $A5 and falls through into BusMsg91Build, which supplies the data
(fan status byte and the MAP-high bit).

## 30900 CcdTxA4SparkStatus
CCD transmit slot: sets CcdTxId = $A4 and falls through into BusTxSparkStatus, which supplies the data.

## 3096C CcdTxECSecurity
CCD transmit slot: sets CcdTxId = $EC and falls through into SecurityStatusCalc, which supplies the
data.

## 2F000 TccControl
Torque converter lock-up of a PCM-controlled 3-speed automatic. Calls TccEnableUpdate, then
TccLockupControl while EquipmentFlags bit 4 is set. Named as A/C routines (AcControl,
AcRequestUpdate, AcCutControl) before 2026-11-29: the gating by transmission type, the in-gear and
brake conditions and the calibration values match the FCC 31TH lock-up routine ControlPTU_MM.

## 2F010 TccEnableUpdate
Clears EquipmentFlags bit 4 (PCM lock-up control) with a manual (Options032E bit 6) or with
EquipmentFlags bit 5 (transmission module on the bus). Otherwise sets it, and TransmissionType = 3,
with Options0333 bit 5, or once the engine turns and TccEnableCount reaches 3: the count steps
every 256 passes while BusMsgBEFlags bit 6 is set or bit 4 is clear, and is cleared otherwise. The
bit stays set once set.

## 2F06A TccLockupControl
Lock-up flag ControlFlags943 bit 7: set = lock-up off, clear = applied. Set at once with the
throttle closed, out of gear (DriveFlags bit 5), coolant below TccCoolantMin, the brake on while
BrakeOnTime (time with the brake on, steps of about 1.6 s) is not above TccBrakeTimeMin, so a
brake switch read as on for longer no longer blocks the lock-up, a throttle or MAP sensor fault or some stored faults, a
MAP rise from TccMapRef of TccMapRiseMax or more below speed TccSpeedSplit, or a MAP drop of
TccMapDropMax (TccMapDropMaxLow below throttle TccMapDropThrottle). While applied, the throttle must
stay below TccHoldThrottleMax and not below TccHoldThrottleMin against vehicle speed. While off, the
throttle must be inside TccApplyThrottleMin to TccApplyThrottleMax for TccApplyDelay (TccApplyDelayLow
below TccSpeedSplit) before the flag clears. Actuator test steps $0F and $14 toggle the flag with
MainLoopCounter bit 7. TccMapRef takes MAP at the rate set by TccMapRefMask.

## 1D8F0 AcClutchSpark
A/C clutch spark correction (the real A/C). Runs only with the drivetrain coupled: a manual, a
transmission module with BusFlags9CE bit 7 set (lock-up on the bus, probably), or the PCM lock-up
applied (ControlFlags943 bit 7 clear).

## 0C1A8 PeriodChangeTrack
Extends a 16-bit TCNT period past one timer wrap. X points to a period record: $00,X counts TCNT
half-wraps (32768 counts, 32.77 ms) since the last edge, $01,X keeps the high byte of the period,
$04,X holds the TCNT of the last edge; D = TCNT now. It subtracts the last edge time and, when the
parity of the count disagrees with bit 15 of the difference, adds one to the count (saturating at
255); then raises $01,X to count / 2 if that is larger. A caller must come at least once per
half-wrap to keep the count right. The crank record is X = $8ABC: RefHalfWraps, RefPeriod (high
byte), CrankAC0; CalcEngineRpm calls it every main-loop pass, Isr_GPT_IC1 derives the period
high byte from RefHalfWraps on each reference (CrankPeriodDelta) and clears it, and Reset sets it
to $FF (engine stopped).
AsdRelayControl compares RefHalfWraps with AsdOffRefCount*, so those are times without a reference
in steps of 32.77 ms. Other records serve the vehicle speed and cam inputs. Unless Options032B
bit 7 is set, PeriodChangeTrack2 repeats the update on CrankPeriodWork for the crank record.

## 39000 AsdRelayControl
Main-loop control of the ASD and fuel pump relays (ControlFlags943 bits 4 and 3; formerly named
RunModeSwitch). The output bits that SwitchBitsCollect sends to the QSPI output driver are active
low: CheckPowerDown writes $FFFF to TR0 and $FF to ControlFlags943/944 (all off), Reset writes
$E7 (only the two relays on, the key-on prime) and O2HeaterTest switches on only the ASD relay. It
first returns without a change during the listed actuator tests and while MonTaskC holds the
relay (LdpFlags3 bit 3), answers diagnostic command $18, and keeps the relays on while
CamFaultTimer counts down (Options032B bit 6, FaultSet01 bit 1). Otherwise it sets both bits
(relays off) when RefHalfWraps has reached AsdOffRefCount* (time without a crank reference, 32.77
ms steps; the Running value once ControlFlagsC33 bit 5 is set, the ColdLowVolts value cold below
11.0 V) and the main-loop pass count Count3s:MainLoopCounter has reached AsdOffTimeWarm or
AsdOffTimeCold (coolant below 15 °C); else it clears them. The count restarts at reset, at the first
cam/crank sync and at the engine start, so after key-on without cranking the relays stay on for
about 0.73 s warm or 1.48 s cold (stock), and after a stall they go off once references have been
missing for 0.52-2.26 s. Isr_GPT_PAI (and Isr_GPT_IC1 in some images) clears the bits and sends them
to the driver at once when the engine turns. Finally it sets ControlFlagsC33 bit 5 once the engine
has turned for 1024 passes.

## 3821C SwitchBitsCollect
Builds the two output driver bytes from one of three bit maps (Options032D bits 3 and 5 choose
the PCM variant): SwitchBits0 from ControlFlags943 (and FanBusFlags), SwitchBits93B from
ControlFlags944; callers write them to TR0 for the QSPI output driver and keep a copy in
OutputStatusPrev. The driver bits are active low, a set bit is an output off: CheckPowerDown writes
$FFFF to TR0 and $FF to both flag bytes, Reset writes $E7 to ControlFlags943 (ASD and fuel pump on
for the key-on prime), O2HeaterTest switches on only the ASD relay, FanControl clears both fan bits
(fans on) when the coolant sensor has failed, and the torque converter lock-up and starter outputs
are off while their bits are set.
