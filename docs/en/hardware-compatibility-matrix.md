# Hardware compatibility matrix of the stock images (2026-12-22)

Step 1 of the ReCore item "newer Chrysler firmware as the base" (ReCore TODO, owner request
2026-12-21): what hardware each stock image sets up and drives, read from its own code. Read-only.
The values are what the code writes and reads, not a board schematic; they show where two images
agree on the hardware and where they differ. Data: [hardware-matrix.json](hardware-matrix.json),
produced by `python3 tools/hw_matrix.py --json docs/en/hardware-matrix.json` from the byte-identical
sources. Siblings with the same code: 04887051 = 04887050, 05293014AC = 05293013AC,
05293148AA = 05007038, 05269834AJ = 05269833AI.

## Result: three hardware groups

| Group | Images | Flash | External I/O chip | QSPI | Bus | SKIM |
|---|---|---|---|---|---|---|
| H1 | 04887050/51 (A), 05293013AC/14AC (B), 05269854 | 128 KiB, 1 wait state | at $F8800 (Z+$0800) | one fixed 12-entry queue, polled | CCD | none |
| H1C | 05007038, 05293148AA (C) | 128 KiB, 1 wait state; CS1 development port | at $F8800, uses part of the newer register set | as H1 | CCD | security exchange over SCI only |
| H2 | 05293190AC, 05269833AH, 05269833AI/34AJ, 05032017AA | 256 KiB, 0 wait states | at $F9000 (Z+$1000), full newer register set | interrupt-driven frames | CCD and PCI (J1850) | full SKIM |

The CPU module set-up is the same in all twelve images: SIMCR $6148, SYNCR $7F80 (clock), SYPCR $94
(watchdog), PICR $338 / PITR $7 (PIT), GPTMCR $7, ICR $B340, OC1M $8, DDRGP $78, QSMCR $4089, QIVR $FE,
SPCR0 $8108, SCCR1 $100C, PEPAR $FC, PFPAR $14, CSPAR0 $FF. The same MCU runs all three groups.

## Memory and chip selects

| Register | H1 | H1C | H2 | Meaning |
|---|---|---|---|---|
| CSBARBT / CSBAR0 | $4 | $4 | $5 | block size 128 KiB / 256 KiB at address 0 |
| CSORBT / CSOR0 | $6870 / $7070 | as H1 | $6830 / $7030 | flash access with 1 wait state (H1) or none (H2) |
| CSBAR1 / CSOR1 | $100 / $0 (off) | $203 / $7830 | $400 (AH: $100) / $0 (off) | C: 64 KiB device at $20000 |
| CSBAR2 / CSOR2 | $FF88 / $7870 | $FF88 / $7870 | $FF90 / $7870 | external I/O chip at $F8800 or $F9000 |

The 128 KiB and 256 KiB programs differ in the boot chip-select block size, the flash wait states
and the address of the external I/O chip. The I/O chip registers move with it: Z+$08xx in H1/H1C,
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
conversion). H2 reads four inputs the 128 KiB programs do not have (battery temperature sensor,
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
peripheral chip selects differ between the groups.

## External I/O chip registers

Common to all: bus data/status, configuration $14/$18/$1C, control $04/$12/$13, injector timers
0-5, output-compare channels 0-5, purge PWM A/B, IoDriver62/68/6C/6E, inputs 0, interrupt
enable/status, timers $06/$08/$10/$4A/$4C, event registers $70-$7A.
Only H1C and H2: IoCfg1E, IoFanPwmA, IoFanPwmRead, IoInputs1 (family C already uses this part of the
newer chip). Only H2: IoCfg1D/1F/20, IoDriver64/66/6A, IoPwmC18A/B/Read, IoKnockRead, IoStatus0A.

## EEPROM

Addresses passed to the EEPROM routines: $00C, $097, $099 (H1); $097 (H1C, no power-down write);
$00C, $097 (H2; 05032017AA also $100 at power-down). The EEPROM sits on the QSPI in all images.
The full layout (calibration copies, trims, SKIM data) needs the producer audits; this is only what
the code reads directly.

## Bus and immobiliser

H1/H1C have the CCD bus only (CcdReceive/CcdTransmit, IRQ4). H2 has CCD and PCI (J1850 VPW:
PciReceive, PciService, the frame state machine) selected by option, the security message on the bus
(CcdTxECSecurity, BusTxSecurity) and the SKIM exchange (SkimState, SkimSeedCalc, SkimKeyCheck,
SkimEepromSave). H1 has only an SCI security receive; H1C adds SecurityExchange.

## What this means for step 2 (proposal; decisions are the owner's)

- **Same hardware, carry the logic.** Within H1, A, B and 05269854 run on the same set-up; the newer
  logic of one can be carried into another, or an image rebuilt from another as reference. H1C
  differs only by the development port, the IC2 interrupt and some newer I/O chip registers; it is
  the closest 128 KiB family to H2.
- **H2 logic into H1 is a port, not a copy.** The H2 programs assume the I/O chip at $F9000, the
  interrupt-driven QSPI frames, PCI, SKIM and four more analog inputs. A 128 KiB board would need its
  inputs, outputs and logic mapped to the H1 hardware: possible for logic (fuel, spark, OBD monitors),
  not for functions that need inputs the board lacks (linear EGR position, fuel level, battery
  temperature sensor) unless the board has them.
- **Larger flash (step 3)** is a separate hardware question: the code shows the boot block size and
  wait states can be set for 256 KiB, but whether the 128 KiB board decodes A17 and takes the larger
  chip, and the I/O chip address ($F8800 vs $F9000) on that board, need the board and chip data.

The OBD comparison (which monitors and services the older families lack) is the next ReCore item.
