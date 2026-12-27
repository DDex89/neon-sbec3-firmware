# Hardware compatibility matrix of the stock images (2026-12-22)

Russian version: [../ru/hardware-compatibility-matrix.md](../ru/hardware-compatibility-matrix.md).

Step 1 of the ReCore item "newer Chrysler firmware as the base" (ReCore TODO, owner request
2026-12-21): what hardware each stock image sets up and drives, read from its own code. Read-only.
The values are what the code writes and reads, not a board schematic; they show where two images
agree on the hardware and where they differ. Data: [hardware-matrix.json](hardware-matrix.json),
produced by `python3 tools/hw_matrix.py --json docs/en/hardware-matrix.json` from the byte-identical
sources. Siblings with the same code: 04887051 = 04887050, 05293014AC = 05293013AC,
05293148AA = 05007038, 05269834AJ = 05269833AI.

## Caution: code groups, not proven boards

The groups below are groups of **firmware configuration**: what each program sets up and drives.
Two images that configure the hardware differently may still run on the same board (a program can
leave a circuit unused), and two that configure it the same may sit on different boards. Whether a
board differs has to be checked on the units themselves, by their hardware numbers and by opening
them (see "Verification" below). Until then, every statement about boards in this document is a
hypothesis from the code.

## Result: three configuration groups

| Group | Images | Flash (as configured) | External I/O chip (as addressed) | QSPI | Bus | SKIM |
|---|---|---|---|---|---|---|
| H1 | 04887050/51 (A), 05293013AC/14AC (B), 05269854 | 128 KiB, 1 wait state | at $F8800 (Z+$0800) | one fixed 12-entry queue, polled | CCD | none |
| H1C | 05007038, 05293148AA (C) | 128 KiB, 1 wait state; CS1 development port | at $F8800, uses part of the newer register set | as H1 | CCD | security exchange over SCI only |
| H2 | 05293190AC, 05269833AH, 05269833AI/34AJ, 05032017AA | 256 KiB, 0 wait states | at $F9000 (Z+$1000), full newer register set | interrupt-driven frames | CCD and PCI (J1850) | full SKIM |

The CPU module set-up is the same in all twelve images: SIMCR $6148, SYNCR $7F80 (clock), SYPCR $94
(watchdog), PICR $338 / PITR $7 (PIT), GPTMCR $7, ICR $B340, OC1M $8, DDRGP $78, QSMCR $4089, QIVR $FE,
SPCR0 $8108, SCCR1 $100C, PEPAR $FC, PFPAR $14, CSPAR0 $FF. All twelve programs are written for the same MCU.

## Per image: the hardware each calibration is set up for

What each image's option bytes and code expect to find on the car and on the board. The images with the same code can still differ here, because the option bytes are part of the calibration. Read the table as "what this program drives", not as "what this board has" (see the caution above). The cited bits are checked against every image. Each image also carries this list:

- at the top of its `src/<PN>/bank0.asm`;
- in its catalogue page `docs/catalogue/<PN>.md`.

The data is in `annotations/hardware_profiles.json`.

| Item | 04887050 / 51 (A) | 05293013AC / 14AC (B) | 05269854 | 05007038 / 05293148AA (C) | 05293190AC | 05269833AH | 05269833AI / 05269834AJ | 05032017AA |
|---|---|---|---|---|---|---|---|---|
| Code group | H1 | H1 | H1 | H1C | H2 | H2 | H2 | H2 |
| Engine, vehicle | 1996 FJ 2.0 DOHC | 1997 420A | 1996 PL 2.0 SOHC, export | 1997-99 Neon (Mopar Performance) / 1998-99 PL 2.0 SOHC | 1999 420A | 1998 420A | 1998 420A | 2001 JR 2.4 turbo, Mexico |
| Transmission | 50 automatic, 51 manual | 13AC manual, 14AC automatic | automatic, 3-speed | manual / manual | manual | manual | AI manual; AJ automatic, controller on the bus | automatic, controller on the bus |
| **EGR** | solenoid, no position sensor; intrusive test EgrMonitorTask (P0401) | as A | as A | solenoid, no position sensor; flow monitor EgrFlowMonitor (P0401) | **linear valve with position sensor** (ADC ch1): P0404-P0406 plus flow monitor P0401 | as 05293190AC | as 05293190AC | **no EGR** |
| O2 sensors | 1 upstream + 1 downstream | as A | as A | as A | as A | as A | as A | **upstream only** |
| Catalyst temperature sensor | no code | no code | no code | code present (P1482-P1484), sensor off in both | code present, sensor off | as 190AC | as 190AC | as 190AC |
| Leak detection pump / purge flow test | yes / on | yes / on | **no / off** | 038: yes / on; 148AA: **no / off** | yes / on | yes / on (no purge monitor routines) | yes / on | **no / off** |
| Radiator fan | relay | relay | relay, single fan | **PWM output** | relay | relay | relay | relay |
| A/C | switch | switch | switch | switch | switch | switch | switch | **pressure sensor** |
| Power steering pressure switch | monitored | monitored | monitored | monitor off | fitted | fitted | fitted | fitted |
| Fuel level | sender monitor (rows $95-$97, blink 42), no ADC channel identified | as A | as A | from the bus, probably | **sender on ADC ch2**, P0460/P0462/P0463 | as 190AC | as 190AC | from the bus, probably; monitor off |
| Vehicle bus | CCD | CCD | CCD | CCD | CCD (PCI code present) | CCD (PCI code present) | CCD (PCI code present) | **PCI (J1850 VPW)** |
| Immobiliser | none | none | none | none (SCI security exchange) | **SKIM**, handling on | SKIM | SKIM | SKIM |
| Knock sensing | through the ADC | through the ADC | through the ADC | through the ADC | **knock chip on the QSPI** + ADC ch3 | as 190AC | as 190AC | as 190AC |
| Other | - | - | battery temperature (ch1) and flex (ch2) inputs read; flex off | development port code, off | battery temperature sensor (ch1, P1478) | as 190AC | as 190AC | boost codes; second tuning valve output, probably boost control; all OBD monitors off |

In short, the items that need different parts on the car are these:

- the linear EGR valve with its position sensor (H2 2.0 L);
- the catalyst temperature sensor (C and H2 code, fitted in none of these calibrations);
- the leak detection pump (absent on 05269854, 05293148AA and 05032017AA);
- the PWM fan (C);
- the A/C pressure sensor, the PCI bus and the turbo (05032017AA);
- SKIM (H2);
- the fuel level sender read by the PCM (H2).

Moving a calibration to a car with other parts needs the matching option bits changed, and the input or output must exist on the board. Neither is checked by the code alone.

## Memory and chip selects

| Register | H1 | H1C | H2 | Meaning |
|---|---|---|---|---|
| CSBARBT / CSBAR0 | $4 | $4 | $5 | block size 128 KiB / 256 KiB at address 0 |
| CSORBT / CSOR0 | $6870 / $7070 | as H1 | $6830 / $7030 | flash access with 1 wait state (H1) or none (H2) |
| CSBAR1 / CSOR1 | $100 / $0 (off) | $203 / $7830 | $400 (AH: $100) / $0 (off) | C: 64 KiB device at $20000 |
| CSBAR2 / CSOR2 | $FF88 / $7870 | $FF88 / $7870 | $FF90 / $7870 | external I/O chip at $F8800 or $F9000 |

The 128 KiB and 256 KiB programs set a different boot chip-select block size, flash wait states
and external I/O chip address; whether the boards differ is to be checked (see above). The I/O chip registers move with it: Z+$08xx in H1/H1C,
Z+$10xx in H2. Family C's CS1 window is a development port: the existing annotation reads it as an
external device at $20000, probably the dual-port RAM of a calibration tool (DevPortInit,
DevPortService); the fuel code writes to it only with Options0331 bit 4 set, which is clear ($00) in
05007038. It is not a production input or output.

## Interrupts and timer

All images install their own handler on every vector of the GPT (IC1-IC3, OC1-OC4, IC4/OC5, PAI,
pulse accumulator overflow, timer overflow), IRQ1-IRQ7, PIT and SCI; none is a bare RTI. Only H2 has
a QSPI interrupt handler (Isr_QSPI). Reset sets TMSK1 to $5 (IC1 and IC3 interrupts) in H1 and $7
(IC1, IC2 and IC3) in H1C; H2 sets it at run time. Capture registers read: TIC1 13-14 times in
H1/H1C and 4 times in H2, TIC2 1-2, TIC3 7-8, TI4O5 1 in all.
TOC1/TOC2 and the pulse accumulator are used the same way in all. GPT PWM: H2 drives PWMA (PWMC $18),
H1/H1C leave it off (PWMC $30).

## Analog inputs (ADC result registers and the variables they are stored in)

| Input | H1 | H1C | H2 |
|---|---|---|---|
| MAP | ch0 | ch0 | ch0 |
| coolant, downstream O2 1, knock 1 | ch1 (switched) | ch1 | ch1 (knock: ch3) |
| downstream O2 2 | ch1 | ch1 | ch2 |
| A/C pressure, air temperature | ch2 | ch2 | ch2 |
| knock 2 | ch2 | ch2 | ch3 |
| battery voltage | ch3 | ch3 | ch3, ch7 |
| upstream O2 1 / 2, O2 heater checks | ch4 / ch5 | ch4 / ch5 | ch4 / ch5 (also ch0 / ch1) |
| throttle | ch6 | ch6 | ch6 |
| ReadAnalogA4B | ch7 | ch7 | ch1 |
| battery temperature sensor | - (05269854: ch1) | - | ch1 |
| EGR position | - | - | ch1 |
| fuel level sender | - | - | ch2 |
| flex-fuel sensor | - (05269854: ch2) | - | ch2 |

Several channels carry more than one signal through the external I/O chip's switch (set before the
conversion). H2 code reads four inputs the 128 KiB programs do not read (battery temperature sensor,
linear EGR position, fuel level, flex sensor; 05269854 reads a battery temperature and a flex input).

## QSPI

| | H1 / H1C | H2 |
|---|---|---|
| queue | one frame, entries 0-11 (SPCR2 up to $F0B), transmit RAM TR0-TR2, TR4-TR8, TRB | frames of 4-5 entries (SPCR2 $8F04: end-of-queue interrupt), TR0-TR3 |
| receive RAM read | RR0, RR1, RR9, RRC | RR0-RR3 |
| command RAM | fixed | rewritten at run time (CR1-CR3, CR5-CR9) |
| QSPI pins | DDRQS $33, PORTQS $B0 | DDRQS $7B, PORTQS $F8 (more peripheral chip selects) |
| interrupt level | QILR $03 | QILR $1B |

The QSPI carries the output drivers, the EEPROM and in H2 the knock chip. The frame layout and the
peripheral chip selects the programs use differ between the groups.

## External I/O chip registers

Common to all: bus data/status, configuration $14/$18/$1C, control $04/$12/$13, injector timers
0-5, output-compare channels 0-5, purge PWM A/B, IoDriver62/68/6C/6E, inputs 0, interrupt
enable/status, timers $06/$08/$10/$4A/$4C, event registers $70-$7A.
Only H1C and H2: IoCfg1E, IoFanPwmA, IoFanPwmRead, IoInputs1 (the C program already addresses this part of the
newer chip). Only H2: IoCfg1D/1F/20, IoDriver64/66/6A, IoPwmC18A/B/Read, IoKnockRead, IoStatus0A.

## EEPROM

Addresses passed to the EEPROM routines: $00C, $097, $099 (H1); $097 (H1C, no power-down write);
$00C, $097 (H2; 05032017AA also $100 at power-down). The EEPROM sits on the QSPI in all images.
The full layout (calibration copies, trims, SKIM data) needs the producer audits; this is only what
the code reads directly.

## Bus and immobiliser

H1/H1C code drives only the CCD bus (CcdReceive/CcdTransmit, IRQ4). H2 code drives CCD and PCI (J1850 VPW:
PciReceive, PciService, the frame state machine) selected by option, the security message on the bus
(CcdTxECSecurity, BusTxSecurity) and the SKIM exchange (SkimState, SkimSeedCalc, SkimKeyCheck,
SkimEepromSave). H1 has only an SCI security receive; H1C adds SecurityExchange.

## Which units the images come from

From the part number lists and the option bytes. Sources disagree in places; where the code settles
it, the code is given.

| Image | Unit (sources) | Hardware number on the case | Code check |
|---|---|---|---|
| 04887050 | 1996 FJ 2.0 L DOHC, automatic (Chrysler flash availability list); 2GNT lists it as '96 manual | not found yet | Options0325 bit 5 clear: automatic |
| 04887051 | 1996 FJ 2.0 L DOHC, manual (flash availability list); 2GNT: '96 automatic | not found yet | Options0325 bit 5 set: manual |
| 05293013AC / 14AC | '97 420A manual / automatic (2GNT); one reseller lists 05293013AC as 1997 Neon | not found yet | 13AC manual, 14AC automatic (Options0325 bit 5) |
| 05269854 | 1996 PL 2.0 L SOHC, 3-speed automatic, export (owner's unit) | to read from the owner's unit | Options0325 bit 5 clear: automatic |
| 05007038 | Mopar Performance PCM P5007038 for 1997-99 Neon (CARB EO D-265-18, Neon FAQ: DOHC) | not found yet | Options0324 bit 3 set: manual |
| 05293148AA | 1998/99 PL 2.0 L SOHC manual, federal (flash availability list) | 05017961AA (flash availability list, resellers) | Options0324 bit 3 set: manual |
| 05269833AH / AI | 1998 2.0 L (420A) manual: Sebring, Avenger, Eclipse; "SBECIIIA (MMC)" (resellers) | 05017959AA (resellers) | - |
| 05269834AJ | 1998 420A automatic (05269834 is the '98 ATX number in the 2GNT list) | not found yet | - |
| 05293190AC | 1999 2.0 L manual (2GNT '99 MTX; reseller: 1999 Sebring 2.0 L, federal) | not found yet | - |
| 05032017AA | 2001 JR 2.4 L turbo, automatic, Mexico (flash availability list) | not found yet | all OBD monitor options off |

Two points from these sources. The Chrysler service bulletin on flash recovery (18-037-05) lists PCM
types by model year: SBEC 3 for most 1996-97 cars, SBEC 3+ for 1997 FJ/JA/JX, and SBEC 3A for most
1998-99 cars, with the 1998-99 PL 2.0 among the exceptions (the snippet seen does not show which
type those exceptions use). A diagnostic forum quotes that SBEC III needed different hardware inside
for 4- and 6-cylinder applications and for different data buses, and that the hardware part number
is on the case. So the type name (SBEC 3, 3+, 3A) and the hardware number decide the board, not the
model year.

Under that reading: H1 holds both 1996 FJ (SBEC 3, by the bulletin) and 1997 FJ (SBEC 3+) programs
and a 1996 PL program; H1C holds 1998/99 PL programs (hardware 05017961AA); H2 holds the 1998/99 FJ
programs (SBEC 3A, hardware 05017959AA for 05269833AH/AI) and a 2001 JR program.

Sources: [flash availability list (FCA wiTECH, Fedworld)](https://kb.fcawitech.com/assets/J2534-Fedworld%20(9).pdf),
[2GNT ECU info](https://www.2gnt.com/?d=ECU_Info),
[CARB EO D-265-18](https://ww2.arb.ca.gov/sites/default/files/aftermarket/devices/eo/d-265-18.pdf),
[Chrysler TSB 18-037-05](https://www.ertyu.org/steven_nikkel/neontsbs/2005/18-037-05.pdf),
[diag.net: Chrysler PCMs](https://diag.net/msg/m3w9ykpplptfor0tj7ugn576bd), reseller listings
(fs1inc.com, cliffordautoparts.com, ebay.com).

## Verification on the units

What to record for each unit before any image is moved to another unit:

1. **Numbers from the case label**: hardware number, software (service) number, PCM type if printed
   (SBEC 3 / 3+ / 3A), connector colour (black or grey). Two units with the same hardware number
   should have the same board.
2. **Board**: board number and revision, the flash chip marking (128 KiB or 256 KiB part, A17
   routed or not), the external I/O chip marking, the EEPROM, the parts on the QSPI (output drivers,
   knock chip), populated and empty footprints.
3. **Connectors**: which pins are populated and where they go, against the inputs and outputs in the
   tables above (battery temperature sensor, linear EGR position, fuel level, flex sensor, second
   fan output, PCI bus line, and the per-image items: EGR valve type, leak detection pump,
   fan relay or PWM, A/C switch or pressure sensor, catalyst temperature sensor, SKIM).
4. **Read-back**: the CPU chip-select set-up of a running unit can be compared with the table above;
   a program that sets up the I/O chip at $F9000 on a board whose chip answers at $F8800 would not
   run.

## What this means for step 2 (proposal; decisions are the owner's)

- **Within a configuration group** the programs set up the hardware the same way. Carrying logic
  between them is the lowest risk, once the hardware numbers show the boards are the same.
- **Between groups** the programs differ in flash size, I/O chip address, QSPI frames, bus and
  analog inputs. Whether that is a board difference or only a firmware difference needs the checks
  above; until then H2 logic in an H1 unit is treated as a port (map inputs, outputs and logic), not
  a copy.
- **Larger flash (step 3)**: the code shows the boot block size and wait states can be set for
  256 KiB; whether a 128 KiB board takes a larger chip needs the board data.

The OBD comparison is in [obd-monitors-by-family.md](obd-monitors-by-family.md).
