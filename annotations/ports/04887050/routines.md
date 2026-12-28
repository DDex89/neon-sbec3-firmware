# Routine notes for 04887050 (family A)

Read from the code of 04887050; also valid for 04887051 (same code). Routines not listed here carry
their name over from 05293190AC or 05293013AC (tools/port.py).

## 06EFC FuelCorrections
Main-loop fuel corrections with everything inline that later programs call as subroutines
(FlexFuelFactors, WarmupFuel, PartThrottleFuelCalc in 05293190AC): the flex fuel factors (with
Options0324 bit 0 every 8th pass from ethanol content and coolant, otherwise neutral; 05007038 keeps
only the neutral part, FlexFactorDefaults), the warm-up factors, EgrFuelCorrection while the EGR
solenoid is on, the returnless fuel pressure scale and the air temperature and MAP corrections.

## 11212 FlexSensorCheck
Flex fuel sensor: P0176 (circuit), P0178 and P0179 (signal low and high).

## 0DB5A GptRegisterCheck
GPT register check of HardwareCheck (HwCheckCode). There are three variants of it for different
hardware: HardwareCheck calls GptRegisterCheck with Options031D bits 5-6, GptRegisterCheck2 with
bits 3-4, GptRegisterCheck3 with bits 0-2 or 7.

## 158AE EgrOutputControl
EGR output control (ControlFlags944 bit 2): cold-start hold, rpm/MAP and vacuum/throttle limits
with hysteresis (EgrMonFlags bit 6); forces the output on or off in the two phases of the EGR flow
monitor (P0401). With Options0325 bit 6 set it also runs that monitor; otherwise EgrMonitorTask
runs it from the OBD monitor list. EgrMonTest and EgrMonCalc measure the trim change while EGR is
switched, EgrFlowReport and EgrMonReset close the test. Was EgrFlowMonitor (carried name).

## 16F00 FuelSysTooRich1Monitor
Fuel system monitors, bank 1 and 2, too rich and too lean (FuelSysTooRich1Monitor,
FuelSysTooRich2Monitor, FuelSysTooLean1Monitor, FuelSysTooLean2Monitor) from the adaptive values
and the short-term trims; FuelSysMonStep is their shared step.

## 18846 CatMonitorBank1
Catalyst monitor, bank 1 (MonStatusCatBank1); CatMonitorBank2 for bank 2. CatMonConditions
checks the entry conditions, CatMonEnableTimer and CatMonO2Activity prepare them.

## 18434 O2DownResponseMonitor
Downstream O2 sensor slow response (P0139).

## 1AF40 O2HighVoltMonitor
O2 sensors shorted high: P0132, P0152, P0138, P0158 from the descriptor list at $1AF00.

## 1A2B2 LdpCircuitCheck
Leak detection pump solenoid circuit (P1495).

## 1B0CA IdleRpmMonitor
Idle speed not reached (P1294); IdleMonitorEnable checks the conditions.

## 1B388 PnSwitchMonitor
Park/neutral switch (P1899), two checks (PnSwitchMonitor2).

## 1B482 CoolantWarmupMonitor
Closed-loop temperature not reached in time (P0125).

## 1A9FC FieldCircuitCheck
Generator field output circuit check (row without a P-code).

## 121B8 SriMileageStore
Queues service reminder mileage. P1697 records an unusable EEPROM ring.

## 1C92E CheckedSparkTrim
A spark trim byte kept with its complement ($62/$63): used only when the two agree, limited to
plus or minus 12.

## 0E516 PeriodChangeTrack
As in 05293190AC: extends a 16-bit TCNT period past one wrap; $00,X counts TCNT half-wraps
(32.77 ms) since the last edge, $01,X keeps the period high byte as count / 2. The crank record is
X = $8362 (RefHalfWraps, RefPeriod, CrankAC0); with any of Options031D bits 7, 2-0 set it takes
the last edge time from $06,X instead of $04,X. Called by CalcEngineRpm every main-loop pass, by
Isr_GPT_IC1 and RefPeriodUpdate; AsdRelayControl compares RefHalfWraps with AsdOffRefCount*.

## 15200 AsdRelayControl
As in 05293190AC: main-loop control of the ASD and fuel pump relays (ControlFlags943 bits 4 and 3,
active low: set = off; formerly named RunModeSwitch). Both are set (relays off) once RefHalfWraps
has reached AsdOffRefCount* and the main-loop pass count Count3s:MainLoopCounter has reached the
AsdOffTime value for the coolant; otherwise cleared. The pass count restarts at reset, at the first
cam/crank sync and at the engine start, so this is the key-on prime and the stall shut-off.

# SCI diagnostic command handlers of BusDataRequest (named 2026-12-29 by command number)

## 12D60 DiagCmd10
Handler of SCI diagnostic command $10, entry $00 of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 12D9E DiagCmd11
Handler of SCI diagnostic command $11, entry $01 of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 12DB8 DiagCmd12
Handler of SCI diagnostic command $12, entry $02 of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 12DD0 DiagCmd13
Handler of SCI diagnostic command $13, entry $03 of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 12E3E DiagCmd14
Handler of SCI diagnostic command $14, entry $04 of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 12F6E DiagCmd2A
Handler of SCI diagnostic command $2A, entry $1A of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 12FBA DiagCmd17
Handler of SCI diagnostic command $17, entry $07 of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 12FD8 DiagCmdNone
Shared handler of the SCI commands without a function here ($15, $16, $18, $19, $1C, $1D, $1E, $24,
$2B, $2C, $2D): RTS. BusDataRequest jumps through its table at $12700 (offset (command - $10) x 4;
commands $10-$2D).

## 12FDA DiagCmd1A
Handler of SCI diagnostic command $1A, entry $0A of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 13036 DiagCmd1B
Handler of SCI diagnostic command $1B, entry $0B of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 130F6 DiagCmd21
Handler of SCI diagnostic command $21, entry $11 of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 1315C DiagCmd22
Handler of SCI diagnostic command $22, entry $12 of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 131D0 DiagCmd23
Handler of SCI diagnostic command $23, entry $13 of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 132B0 DiagCmd25
Handler of SCI diagnostic command $25, entry $15 of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 133E0 DiagCmd26
Handler of SCI diagnostic command $26, entry $16 of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 13402 DiagCmd27
Handler of SCI diagnostic command $27, entry $17 of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 13444 DiagCmd28
Handler of SCI diagnostic command $28, entry $18 of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).

## 1346C DiagCmd29
Handler of SCI diagnostic command $29, entry $19 of the BusDataRequest jump table at $12700 (offset
(command - $10) x 4; commands $10-$2D).
