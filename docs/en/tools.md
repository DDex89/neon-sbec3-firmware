# Tools and build

Russian version: [../ru/tools.md](../ru/tools.md).

The SBEC3 firmware is rebuilt from source with the project's own CPU16 tools: no free assembler
supports the 68HC16. The disassembler and the assembler use the same opcode table, so a
byte-identical rebuild checks both at once.

## Building

```sh
python3 tools/build.py              # assemble src/<part number>/ and check the SHA-256
```

This needs only Python 3 and the sources; no ROM image. The result goes to `build/`. CI runs the same
command on every push.

Regenerating a source from an image (needed only when the generator changes or for another image):

```sh
python3 tools/gen_source.py roms/05293190AC.bin src/05293190AC
python3 tools/survey.py roms/*.bin  # header, checksum and families of all images
```

## Files

| File | Purpose |
|---|---|
| `tools/cpu16_isa.json` | All 842 CPU16 opcodes: mnemonic, addressing mode, operand fields, size |
| `tools/cpu16.py` | Instruction decoder |
| `tools/syntax16.py` | Assembly syntax, shared by the generator and the assembler |
| `tools/asm16.py` | Two-pass assembler |
| `tools/analyse.py` | Code-flow analysis: what is code and what is data |
| `tools/gen_source.py` | Writes `00_equates.asm` and one source file per 64 KB bank, with names and notes from `annotations/` Bitmap bits (FaultSet/FaultMem) get their DTC from the FaultTable through `tools/fault_helpers.py`, which finds each bitmap byte by address, not by name: the bases come from the ReportFault code and the table from its row structure, with the annotations as a cross-check (warnings on disagreement) and as the fallback. Since 2026-12-20 the 128 KiB bitmap bytes at offsets 5/$0D/$12 are FaultSet05/FaultSet0D/FaultSet12 (were FaultSet12/BusModuleFlags/SensorFaultFlags2); tasks for runners and reports that used the old names: [ECU-Test-Bench TODO, SBEC3-FAULT-BITMAP-NAMES-20261220](https://github.com/DDex89/ECU-Test-Bench/blob/main/TODO.md#fault-bitmap-renames-on-the-128-kib-images--sbec3-fault-bitmap-names-20261220-owner-decision-2026-12-20) (private bench repository) |
| `tools/caltables.py` | Finds the calibration tables from the calls to the lookup routines |
| `tools/catalogue.py` | Writes the calibration catalogue (`docs/catalogue/`) |
| `tools/xref.py` | Cross-reference of RAM variables and calibration addresses: who reads and writes them |
| `tools/port.py` | Carries the reference annotations over to another image (`annotations/ports/`). `--via` and `--hand` stand in for the VIA and HAND entries of an image that is not listed. A table read with another input than in the reference loses its x unit ("read here with another input"); since 2026-12-21 the final RAM names, hand names included, are checked again and the unit comes back when the input has the reference input's name or, for a one-input table, when every one-input 2D reference table reading a variable of that name uses the same unit |
| `tools/isr_races.py` | Candidate races between interrupt levels (lost updates, torn reads and writes, clobbered temporaries) and handlers that lower their own mask; interrupt levels from the init code, IPL by a context-sensitive walk with the call stack and a constant A. Read only |
| `tools/isr_races_report.py` | Runs `isr_races.py` on one image per family and writes [isr_races.md](isr_races.md) with the review notes from `annotations/isr_races_review.json` |
| `tools/fcc_bugfix_crosscheck.py` | Checks whether the SBEC3 images still have the errors that the FCC OEM Bugfix repairs: bounds of scan tool command `$14`, bit sources of CCD `$A4`, FreezeFrameSelect for every OBD record (model), the knock retard decay of KnockLearn with the knock step of KnockSample injected at every instruction boundary (model), every change of the base register Z, the tables of SurgeControl through their lookup routines with a test pattern (model) and the two spark time calculations of Isr_GPT_IC1 against the exact product (model); [fcc-bugfix-crosscheck.md](fcc-bugfix-crosscheck.md) |
| `tools/rpm_mask_family_audit.py` | The CalcEngineRpm IPL 7 leak on every 128 KiB family (04887050, 05269854, 05293013AC, 05007038, 05293148AA): start, stall, key-off and rekey, a cancelled key-off and an 8000 rpm overrev, each on the stock image and on the same image with a model-only fix that it finds in the image (the join after the stopped-value branch moved into a helper that runs ANDP first, in an erased block, checksum corrected); compares relay changes, Reset entries and ResetCheckWord and reports the masked windows and IC1 overruns. Result: [calcengine-rpm-mask.md](calcengine-rpm-mask.md#every-128-kib-family-against-the-model-only-fix-2027-01-01) |
| `tools/sci_peek.py` | Read-only memory access to a stock 128 KiB SBEC3 PCM over SCI with a ChryslerScanner (V1 or V2): stock command `$26` (bank $00/$01 flash, $0F RAM), nothing else is sent. Modes: `poll` (RAM range to CSV, e.g. the ReCore candidate bytes $F85F2..$F85FF), `dump` (128 KiB flash, resumable; one byte per request, roughly four main-loop passes each, so expect a few hours), `peek`, `log` (named RAM parameters from the image's labels, one CSV row per sweep; default sets `fuel` (the inputs and output of CalcFuelPulse, the O2 trims, coolant) and `ignition` (final spark angle, base table, EGR, coolant and intake air terms, knock retard, EGR output bit); 16-bit values read high, low, high so no torn word; `log --list --pn <image>` shows them; see [fuel-logging.md](fuel-logging.md)), `selftest` (simulated scanner with the stock PCM in the CPU16 model for 04887050, 05293013AC and 05269854, including a log sweep, a torn-word case and the automatic port search; needs pyserial only for real hardware). The port defaults to `--port auto`: each serial port is tried with the ChryslerScanner handshake and the first that answers is used; `--port COM5` picks one by hand |
| `tools/sci_tables.py` | What each SCI data request reads on a family A/B 128 KiB image: the `$14` table and the high-speed RAM tables `F4`/`F5` (request `$12`, 62500 baud), located in the code and read from the ROM; `--check` runs every request through the stock receive code in the CPU16 model; `--md` writes [sci-data-tables-05269854.md](sci-data-tables-05269854.md) |
| `tools/fault_rows.py` | Lists the FaultTable rows of an image: P-code, blink code, attribute bits (report gate, MIL/freeze frame, charge lamp) and the routines that load each row |
| `tools/flag_xref.py` | Checks, per image, that descriptions citing a bit of a RAM flag byte (default EquipmentFlags) name a bit the reading routines test, and that each bit text matches the code; run after `port.py` and `gen_source.py`. Since 2026-12-21 it also reports a bit that keeps the reference text while the reference routines of that bit use another bit here (the layout moved; a family text is not checked this way); `--all` checks every flag byte (not the fault bitmaps), `--selftest` runs its synthetic cases. |
| `tools/bit_text_carry.py` | Carries family A / 05269854 bit texts to family B or C where every image of the family uses the bit the same way (same routines and instructions; cited routines, other cited bits and hex operands present; no image-, fault-code- or row-specific wording; whole bytes only); `--write` writes the hand and port bit files; hex operands are translated between lined-up routines (difflib on the mnemonics) when every image of the family agrees; `--from-B` takes the 05293013AC texts as the source (B to C); `--why` lists why each untexted byte was not carried |
| `tools/bit_text_routines.py` | For each image: every routine a bit text cites (outside a clause about another image) must touch that bit of that byte, itself or through its callees (two levels); reports routines that do not exist in the image or do not touch the bit, and counts the indexed citations it cannot check |
| `tools/obd_condition_writers.py` | OBD condition lists per image: where every ConditionTable call takes its list pointer (monitor table row or immediate), and who writes each tested byte (direct writes of the tested bits, the indexed fault and status writers); reports entries with no writer and entries that always hold ([obd-monitors-by-family.md](obd-monitors-by-family.md)) |
| `tools/sync_monitor_predecessor.py` | 05269854, full firmware with the main loop: watches CamCrankSyncMonitor's publication pass and IC1 entries inside it, steady and with a cam pulse out of phase (SYNC-MONITOR-01, [catalogue](../catalogue/05269854.md)) |
| `tools/bench_io_report.py` | Writes [bench-io-128k.md](bench-io-128k.md): analog inputs, temperature range switching, crank/cam inputs, outputs and the fault rows by bench item for 04887050 and 05293013AC |
| `tools/cpu_load.py` | Processor share of an image at steady engine speed in the full-firmware model of `crank_cam_fixture.py` (Reset, main loop, CPU16RM timing, 16.000 MHz, constant sensors): time in interrupts, in the main program and waiting for the next main loop pass (the wait loop is found by its instructions, also in modified images), and the pass length, mean and longest. `--pn` gives the labels, `--image` another build of that part number. Result: [fcc-crosscheck.md](fcc-crosscheck.md#processor-reserve) |
| `tools/crank_cam_fixture.py` | Runs an ECU-Test-Bench crank/cam profile (default: the vendored copy of NEON_420A_CANDIDATE_01 in `third_party/ecu-test-bench/`) through the stock interrupt code of a 128 KiB image in the CPU16 model, with a small GPT/ADC/QSPI model: every input polarity and 0/360° cam shift at several rpm and start angles; reports sync, drops, cam errors, cylinder index per candidate TDC, interrupt length and output compare edges. `--scenarios` runs speed ramps, missing pulses and glitches. `--main` boots through Reset and runs the stock main loop and PIT between interrupts, with modelled sensors (about 20 times slower). `--relays` records when the ASD and fuel pump relay bits change after Reset (key-on, cold key-on, cranking and stop, no cam signal, running and stop, after more than 12 s of running, cold cranking at low battery); recorded for 04887050, 05293013AC and 05269854 (FLASH from ReCore `references/05269854`, given by path). Names that the 05269854 source leaves unset come from `IMAGE_PROFILES`, which only `--relays` applies and only to the FLASH with the recorded SHA-256; another image with the same part number is refused, and no other mode, image or importing script sees the profile. Every run first identifies the image by size and SHA-256 from the table in `roms/README.md`: an unknown image, or a known one named or given (`--pn`) as another known part number, stops the run; a file name that is no part number (`flash.bin`) is ignored. A patched or new image runs only with `--unlisted --pn <labels>`, marked unqualified, without input profiles, recorded results or `--check`. `--check` compares any of these runs with the recorded result. GPT flags in TFLG1/TFLG2 clear only as on the MCU: a bit read as 1 and then written 0 (Motorola EB265); a zero write without that read, such as `CLRW TFLG1` in `CalcEngineRpm` while the engine is stopped, leaves the flag set. `--timing rm` replaces the rough instruction time (2 + 2 per byte, the default and the recorded results) by the CPU16RM timing of `cpu16_timing.py` and adds the interrupt measurements (IC1 delay and overruns, masked windows, nesting, lowest SP). ReadAnalogInputs and the fault table are looked up in all banks, so the 256 KiB images run in the model too (05032017AA stops at `PSHMAC`, which it does not execute). Result: [bench-io-128k.md](bench-io-128k.md#crank-and-cam-signals) |
| `emulator/peripherals.py`, `emulator/tools/test_peripherals.py` | GPT, SIM (SYNCR, PIT), ADC and QSM models as mixins for a CPU16 model; used by the fixture's Bench; self-test against the GPT and SIM rules ([MODULES.md](../../emulator/MODULES.md)) |
| `tools/cpu16_timing.py`, `tools/cpu16_cycles.json` | CPU16RM instruction timing: Table 6-36 cycles of 842 opcodes, program accesses of change-of-flow instructions (Table 8-2), operand word accesses, PSHM/PULM by register count, one wait state on the flash and on CS2 (CSORBT $6870), interrupt entry 22 clocks (an estimate: SWI 16 + IACK + waits). `python3 tools/cpu16_timing.py` is the self-test (CI). Used by `crank_cam_fixture.py --timing rm` |
| `tools/irq_timing_survey.py` | Full-firmware model (`--main`, `--timing rm`) of 04887050 and 05293013AC at fixed speeds: longest IC1 and PIT, IC1 delay and overruns, the IC1 service chain per group of references, masked windows per context (also during sync acquisition), nesting, lowest SP. Writes [irq-timing.md](irq-timing.md); `--from-json` rewrites the doc from a saved run |
| `tools/stock_rpm_mask_keyoff_audit.py` | Full-firmware model of exact 05269854 against a model-only fix of the CalcEngineRpm IPL-7 leak: start, stall, key-off to Reset and rekey, cancelled power-down and an 8000 rpm overrev; masked windows from CalcEngineRpm, IC1 overruns, PIT entries, the power-down sequence ([calcengine-rpm-mask.md](calcengine-rpm-mask.md)) |
| `tools/pit_tail_probe.py` | The PIT tail at IP 0 (IacSetTarget's ANDP #$FF1F): stock control runs, then IacChargeStep set non-zero in the model memory and the step conditions forced at every PIT entry; PIT duration with nested handlers, nesting into the tail, second PIT, lowest SP. Writes [pit-tail.md](pit-tail.md) |
| `tools/spark_event_check.py` | Coil edges against SparkAdvanceD11 in the full-firmware model: closed, part and wide open throttle, stock maps and maps at $7F, at the bottom and PT $80 (model memory, checksum corrected), constant speeds and ramps; edge error against angle / 2 + the 60-count lead, dwell, edges per cycle. Writes [spark-events.md](spark-events.md); `--from-json` rewrites the doc; `--sweep` writes `annotations/spark_scheduler_limits.json` for calcheck; `--image` runs another image (unqualified, e.g. the ReCore scheduler prototype) with `--loads`/`--maps`/`--rpm` selections, `--no-docs` and every coil edge in the JSON |
| `tools/newimage.py` | From a new dump to annotated source and an XDF in one run, in a copy of the repository under `out/newimage/<name>/` (the repository is only read): identifies the dump (`dumpcheck.py`), picks the closer stock image or the hand-annotation family, carries the annotations over (`port.py`), writes the source and checks the byte-identical rebuild, writes the XDF. Tried on stock images as if unknown (`--exclude` the image and its family): A, C and E images carried over with 95-100 % of the names at the addresses of their committed ports, rebuilds byte-identical |
| `tools/cpu16sim.py` | Instruction-level CPU16 simulator for running single routines of an image ([fuel-pulse.md](fuel-pulse.md)). `CLR`/`CLRW` on memory only write the operand, without a read (CPU16 Reference Manual 8.2.2.2: they are not read-modify-write instructions), so they cannot arm a flag clear or count as a read of a peripheral register. Runners that pin the previous blob 6d3b53e stop at their PIN check; re-pin tasks: [ECU-Test-Bench TODO, CPU16-CORE-CLR-WRITE-ONLY-20261218](https://github.com/DDex89/ECU-Test-Bench/blob/main/TODO.md#cpu16-core-correction--cpu16-core-clr-write-only-20261218-owner-decision-2026-12-19) (private bench repository) |
| `tools/cpu16frames.py` | Opt-in variant of the simulator that keeps the real stacked return frames (PC and CCR) for subroutine calls and supplied interrupts; it does not model interrupt recognition or timing |
| `tools/simtest.py` | Checks signed `EDIVS` and compares stock `Lookup3D` and `CalcFuelPulse` with independent models |
| `tools/revision.py` | Flash and RAM inventory of an image: free space, stubs, routines switched off by the calibration ([revision.md](revision.md)) |
| `tools/caldiff.py` | Compares two images of one family table by table (`docs/diffs/`) |
| `tools/xdf.py` | Writes the TunerPro definition of an image (`xdf/`) |
| `tools/xdf_limits.py` | Entry limits for the XDF from the code that reads each table and constant (sign extension, signed and unsigned compares, cuts after the read, divisors), per image, into `annotations/xdf_limits.json` (`--write`) and [xdf-limits.md](xdf-limits.md) (`--report`); `--units` lists items whose unit disagrees with the other items compared with or stored to the same RAM variable (also a section of the report); `tools/xdf.py` applies them ([tunerpro.md](tunerpro.md#entry-limits)) |
| `tools/calcheck.py` | Checks an edited image before flashing against the stock image of the same part number: checksum, entry limits and locked items, axes that go down or get equal points, bytes changed outside the known calibration items, spark map cells above the stock scheduler limits ([spark-events.md](spark-events.md)). Read only; exit code 1 on errors |
| `tools/test_research_xdf_current_05269854.py` | Current checks of the three 05269854 XDFs (in CI, after `tools/build.py`): the published XDF, the curated candidate and the discovery-24 geometry manifest are unchanged (SHA-256); the manifest corrections belong to that manifest and each one is a table read signed with negative values allowed; the generated candidate is exactly what `tools/xdf.py` writes now; it passes the full research geometry check, the envelope check and xdfcheck. If the candidate is stale: `python3 tools/xdf.py build/05269854.bin docs/research/05269854-generated-candidate.xdf`. See [05269854-generated-xdf-candidate.md](05269854-generated-xdf-candidate.md#files-entry-limits-and-checks-2026-12-24); `tools/test_research_xdf_identity_05269854.py` is the historical record of 2026-12-12 |
| `tools/fixsum.py` | Checks or corrects the image checksum after editing |
| `tools/dumpcheck.py` | Identifies an ECU dump: part number, checksum, the stock image with identical code (family), the calibration items that differ, and whether the `edited/` calibrations and the ReCore family C patches fit it. When no image has identical code (or with `--deep`) it also runs a shift-tolerant comparison (`tools/dumpmatch.py`): every stock routine is looked for anywhere in the dump, with other addresses and another RAM layout allowed. It reports a score per image, the dump addresses of the key routines (CalcFuelPulse, Lookup2D/3D, CalcBaseSpark), the moved code regions and the calibration items located through the code that reads them. Checked on the stock images with the image and its family left out: every key routine found was at its annotated address (CalcBaseSpark of family C is not found against A or B), 95-100 % of located items at their annotated addresses. Read only |
| `tools/autoname.py` | Gives the tables without a hand name a structural name (subsystem + inputs) |
| `tools/constants.py` | Finds every directly read constant and option bit, names it structurally and merges hand names (`annotations/tables.json` scalars) |
| `tools/subsystems.py` | Subsystem groups shared by `autoname.py` and `constants.py` |
| `tools/build.py` | Assembles and verifies against `tools/variants.json` |
| `tools/survey.py` | Survey of images (stage 1) |

`EDIVS` divides the signed E:D pair by signed IX. It puts the quotient in
IX and the remainder in D and checks the carry rounding threshold. The
instruction model stops at a zero divisor or a signed quotient overflow.
Divide-exception delivery and overflow results remain outside this model.
`simtest.py` checks 13 arithmetic cases and four stop controls.
[CPU16 reference manual, EDIVS on p. 6-102](https://www.nxp.com/docs/en/reference-manual/CPU16RM.pdf)

## Opcode table

The table was extracted from the CPU16 Reference Manual (CPU16RM/AD): Table 6-36 "Instruction Set
Summary" gives mnemonic, addressing mode, opcode and operand format, and Tables 7-2 to 7-5 list the
four opcode pages in order. Both agree on all 842 opcodes (246 on page 0, 186 on page 1 behind
prebyte $17, 202 on page 2 behind $27, 208 on page 3 behind $37). Every instruction is a whole
number of 16-bit words (2, 4 or 6 bytes), as the CPU16 requires.

Two CPU16 details matter for the tools:

- Branch offsets are relative to the address of the instruction **plus 6**, because of the
  three-word prefetch pipeline (CPU16RM 7.3). Offsets are added on 20 bits (PK : PC).
- `JMP` and `JSR` take a 20-bit address (EXT20) or a 20-bit offset from an index register (IND20).

## Syntax

Close to Motorola's, with every width explicit so that the assembler reproduces the original
encoding:

| Mode | Example | Note |
|---|---|---|
| Immediate | `LDAA #$12`, `LDD #$1234` | 2 hex digits = 8 bit, 4 = 16 bit |
| Indexed | `LDAA $12,Z`, `STD $7A04,Z`, `JMP $2CE5E,X` | 2 digits = IND8, 4 = IND16 (written unsigned), 5 = IND20 |
| Extended | `CMPA $19DC`, `JSR MainLoopCounters` | 4 digits = EXT (bank from EK), 5 digits or a label = EXT20 |
| Accumulator offset | `LDAA E,X` | |
| Branch | `BRA L08100`, `LBNE L08432` | Bcc = 8-bit offset, LBcc = 16-bit |
| Bit operations | `BSET $0A,Z,#$02`, `BRSET $0332,#$08,L1B57A` | address, mask, target |
| Move | `MOVB $05,X+,$1234`, `MOVW $1234,$5678` | |
| Register list | `PSHM D,E,X,Y,K`, `PULM K,X,D` | the order of the list does not matter |
| Symbol | `INC >PitTickCounter,Z`, `STD >SYNCR,Z` | `>` forces 16-bit, `<` 8-bit encoding, as in the original |

## Code-flow analysis

`tools/analyse.py` starts at the reset entry and at the exception vectors, follows branches, calls
and EXT20 jumps, and resolves **jump tables** reached by an indexed `JMP`:

- `JMP $base,X` or `JMP $base,Y` over a run of 4-byte `JMP $xxxxx` entries, a run of 4-byte
  `JSR $xxxxx` entries, or 6-byte `JSR` / `BRA` pairs. A preceding `CMPB #n` limits the count. An
  entry may be a short inline stub ending in `RTS`; if entry 0 is not a jump but entry 1 is, the
  caller never uses index 0 and the table starts at entry 1.
- `LDX #base` ... `CPX #limit` ... `JMP $00000,X`: entries between the two bounds.

In 05293190AC this finds 43,370 instructions (144,074 bytes) and 21 jump tables, with no unresolved
indirect jump. One jump goes into RAM ($F8700): a diagnostic service that runs code downloaded
through the SCI line (see [architecture.md](architecture.md)); it is listed separately, not as a
problem.

## Names and notes

`tools/gen_source.py` takes names from `annotations/`:

| File | Content |
|---|---|
| `labels.json` | code labels of the reference image |
| `vectors.json` | names of the exception vectors |
| `ram.json` | RAM variables, as offsets from Z |
| `hc16z_registers.json` | the 68HC16Z module registers (from the Z-series user's manual) |
| `routines.md` | notes printed above routines |
| `analysis.json` | where Z is not the RAM base; jumps into RAM |

Other labels are generated: `Sub_xxxxx` for call targets, `JumpTable_xxxxx`, `Lxxxxx` for the rest.
`$xxxx,Z` operands become `NAME,Z` when the offset is a known RAM variable or register; a byte access
to the low half of a 16-bit register gets the suffix `_L` (`SCDR_L` = low byte of SCDR). The symbols
used are written to `00_equates.asm`. Each routine has a header with its vectors, its callers and the
notes.

## Results

All eleven images rebuild byte for byte from generated sources. The repository holds the source of
one image per family (see [porting.md](porting.md)); the second image of a family differs only in
calibration bytes.

| Image | Instructions | Code bytes | Jump tables | Jump into RAM at |
|---|---|---|---|---|
| 05293190AC (reference) | 43,370 | 144,074 | 21 | $35AE2 |
| 05269833AI, 05269834AJ | 42,473 | 140,922 | 21 | $35ACE |
| 05269833AH | 41,340 | 136,844 | 21 | $35AA4 |
| 05032017AA | 43,970 | 145,938 | 21 | $35AC4 |
| 05293013AC, 05293014AC | 31,833 | 104,764 | 18 | $162F6 |
| 04887050, 04887051 | 30,371 | 99,534 | 17 | $130D6 |
| 05007038, 05293148AA | 33,139 | 107,118 | 19 | $1B158 |

Images of one family have the same instruction count, which supports the family grouping of
stage 1: same program, different calibration. No image has an unresolved indirect jump.

## Check against the 2GNT reference addresses

The calibration addresses that 2GNT lists for 05293190AC were checked against the analysis. All of
them lie outside the code, and most are loaded by code as table pointers:

| Address | 2GNT name | Referenced by |
|---|---|---|
| $1BFA | part-throttle spark | `LDX #$1BFA` at $1D2A6 |
| $1FAF | WOT spark | `LDX #$1FAF` at $1D2C4 |
| $08F8 | part-throttle Y scale | `LDX #$08F8` at $10F46, $1DA42 and others |
| $0904 | WOT Y scale | `LDX #$0904` at $1D2B4 |
| $24AB | knock sensor threshold | `LDX #$24AB` at $1F360 |
| $0B9E | returnless fuel scale | `LDX #$0B9E` at $1090A, $10AFC |
| $0B76 | injector dead time | `LDX #$0B76` at $10020 |
| $19DC | MTX / PN rev limit | `CMPA $19DC` at $101F8, `LDAB $19DC` at $20C86 |
| $4052 | fault attribute array | `ADDD #$4052` at $20A8C, `LDX #$4052` at $326BE and others |
| $2684 | target idle RPM | `LDX #$2684` at $1B344 |

The fuel tables ($0BF6, $0F6C) and their MAP offset and K constants ($0B92-$0B95) are not loaded
directly: their addresses appear as data words around $11F4E-$11FC2, so they are reached through a
descriptor table. That is a stage 4 topic.

## Memory model seen in the code

The reset routine sets SK = ZK = $F, SP = $8FFE and IZ = $8000, and EK = 0. So:

- **Z points at $F8000, the start of RAM.** `$xx,Z` and `$0xxx,Z` address RAM ($F8000-$F8FFF on
  the 4 KB parts); `$7xxx,Z` reaches the module registers at $FFxxx, for example `$7A00,Z` = $FFA00
  (SIM) and `$791F,Z` = $FF91F (general-purpose timer). RAM variables are named by their offset
  from Z.
- **Extended addresses (`$xxxx`, EK = 0) point into bank 0**, that is into the calibration. Code in
  banks 1-3 reads calibration with plain `LDAA $19DC` style instructions.
- XK and YK are set often (`TBXK` 92 times, `TBYK` 117 times), so indexed table access across banks
  needs register tracking in the next stages.

## Synthetic CPU16 ALU regression — 2026-12-05

[Reproducible runner](https://github.com/DDex89/neon-sbec3-firmware/blob/ff17b5404f5bedca19168c3765c961e7a39a6338/tools/cpu16_alu_regression.py), exact executed Git blob bc778d3222e36b8ef35215fb91e67a2cd4c3748b; SHA-256 ea452305ea9869adc5ed5a5bdcddf1f331bd7fc8822ccfe80cb80b34c8df7c83. Run `python tools/cpu16_alu_regression.py`. Actual run with Python 3.13.5 on the owner-supplied archived simulator: normalized LF Git blobs for cpu16sim.py, cpu16frames.py, cpu16.py and cpu16_isa.json matched current reviewed stock commit 547620bbd456a597c86615cfbcd0f38b2c0824f3 (6d3b53e241085d4f686af59a06cb5a3c05315d37, 2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7, 9da4a5068bda97cd35f7b0f7556c166edeee2085, 7cc7427ae08bd042e4ec007aab8f3458257d5742).

| Synthetic immediate instruction group | Executions | Result |
|---|---:|---|
| ADDA, exhaustive 8-bit pairs | 262144 | PASS |
| SUBA, exhaustive 8-bit pairs | 262144 | PASS |
| ADCA, SBCA, CMPA, ANDA, ORAA, EORA, BITA | 3388 | PASS |
| ADDD, ADCD, SUBD, SBCD, CPD, ANDD, ORD, EORD | 3872 | PASS |
| Total | 531548 | PASS |

Both initial carry states and both frame modes were exercised, with an integer-arithmetic oracle for register result and N/Z/V/C. ADD/SUB byte operands exhaustive; other operations use eleven representative boundary values per operand, not exhaustive. Comparison and bit-test preserve the tested accumulator. No mismatches or skipped selected mnemonics; exit 0. The frame modes share the same instruction interpreter; this is not a second CPU implementation. H and auxiliary CCR bits, other addressing modes and instruction families, peripheral timing, automatic IRQ recognition, and full ECU lifecycle are outside this test. No stock ROM, firmware or hardware execution, no global firmware-case count added, no emulator implementation change. S01/B03/B04 remain open; no CI run requested.

## Synthetic CPU16 load/store addressing regression — 2026-12-05

[Executed runner](https://github.com/DDex89/neon-sbec3-firmware/blob/7778b106a8c330aab30125389c41e5bdb7b3fef3/tools/cpu16_memory_regression.py), Git blob 7f079fa8199903f355c207a448244f459d8318fe, SHA-256 207579df6bb34fa89cc23e903ae5cbc02fc87e93dab849ed111d438a72682a39. Published blob matches the actual executed file. Python 3.13.5. Four CRLF-normalized simulator, frame, decoder and ISA files extracted from the supplied RAR match the reviewed GitHub stock revision 38095431aea16b0ec487135b02c7d5479e771ff4. Run python tools/cpu16_memory_regression.py.

| Synthetic addressing group | Executions |
|---|---:|
| IND8 X/Y/Z | 12600 |
| IND16 X/Y/Z | 21168 |
| E-indexed X/Y/Z | 8568 |
| EXT | 4320 |
| IMM8 / IMM16 | 180 |
| Total | 46836 |

All 46836 executed assertions passed, covering 117 mnemonic/addressing combinations, 14 load/store mnemonics and two shared-interpreter frame modes. Ordinary synthetic memory only. Representative values, positive and negative offsets, odd/even addresses, several extension banks and store-source/index aliases covered. Expected effective address, register and data result, N/Z/V/C, instruction length/PC, read or write set, store-adjacent canaries and synthetic code preservation checked. No mismatches. Stack-pointer load/store and other instruction families, complete operand space, peripheral registers, timing and hardware behavior not covered. This is supporting emulator evidence only: no ROM execution, new firmware-case count, ECU lifecycle closure, implementation changes, CI or hardware actions. S01/B03/B04 remain open.

## Synthetic CPU16 shift, multiply and division regression — 2026-12-05

[Executed runner](https://github.com/DDex89/neon-sbec3-firmware/blob/768f49e26f86d3032a2656fcf5805288a5d7056f/tools/cpu16_shift_mul_regression.py), Git blob a6db53a79f737e26e5eb378bd44972cc30a7b298, SHA-256 0f530a6f9ed4a06e4dc9905af5e921d44d5b041c26c95b3f43a3b040165448e6. Published blob matches the executed file. Run python tools/cpu16_shift_mul_regression.py. Python 3.13.5; four normalized dependency blobs from the supplied RAR match reviewed revision f747876e52c8e6512a9bf56c3a13b2222a98a646.

| Synthetic instruction group | Executions |
|---|---:|
| Accumulator shifts/rotates, 8-bit exhaustive values | 10240 |
| Accumulator shifts/rotates, 16-bit representative values | 640 |
| MUL, exhaustive byte operand pairs | 131072 |
| EMUL / EMULS / FMULS | 512 each |
| IDIV / FDIV | 480 / 240 |
| EDIV / EDIVS | 3840 / 3120 |
| Total | 151168 |

All selected assertions passed with zero mismatches, both shared-interpreter frame modes. Integer arithmetic oracle; shift results and NZVC, MUL result/C, extended multiply result/NZC (and FMULS V), in-range division quotient/remainder and selected flags. The division test excludes zero divisor and out-of-range quotient; not full exception qualification. ASLM and ASRM each explicitly raised NotImplementedError in the base interpreter; these two unsupported DSP instructions are excluded from PASS count and remain open. No claim of complete Motorola reference-manual conformance, memory shift coverage, full CCR, hardware timing or peripheral/lifecycle qualification. No ROM execution, implementation changes, firmware-case count, CI or hardware actions. S01/B03/B04 remain open.

## CPU16-DIVISION-REFERENCE-01 — manual-based correction of prior evidence (2026-12-05)

Reference: [Motorola CPU16RM, pp. 6-101, 6-102, 6-109, 6-111](https://www.nxp.com/docs/en/reference-manual/CPU16RM.pdf). Baseline `97616f1b836bcee4a429d60dc4711e19b2d202f5`, interpreter blob `6d3b53e241085d4f686af59a06cb5a3c05315d37`; the extracted local simulator/frames/decoder/ISA matched all four baseline blobs. Python 3.13.5, synthetic instruction memory only. The new manual-based [runner](https://github.com/DDex89/neon-sbec3-firmware/blob/4c0cf641cbb6df5d85d4569ab052be8900bf9416/tools/cpu16_division_reference_regression.py) blob `9b46f01281bfe0edec5f205e266eaad099125f7d`, SHA-256 `c265b9bb1d01be266f86aef202f4a0b9eaee320ddc0cdd60d2e4861532d8ee62`. All 16 initial NZVC patterns, representative operands, both shared-interpreter frame modes. Unspecified results after divide errors are deliberately excluded.

| Instruction | Executions | Baseline pass | Baseline fail | Candidate pass |
|---|---:|---:|---:|---:|
| IDIV | 3200 | 2960 | 240 | 3200 |
| FDIV | 3200 | 1880 | 1320 | 3200 |
| EDIV | 4800 | 2288 | 2512 | 4800 |
| EDIVS | 5120 | 5120 | 0 | 5120 |
| Total | 16320 | 12248 | 4072 | 16320 |

EDIV ordinary division: missing N update (1648 cases) and incorrect C rule (768 cases), overlapping counts. EDIV zero divisor: missing conservative stop (480 cases); hardware requires an exception, not merely a flag. IDIV zero divisor leaves Z/V stale; FDIV overflow leaves Z/C stale, and zero divisor leaves Z/V stale. EDIVS selected cases match the oracle including existing conservative stops. Overflow checks do not assert unspecified register/flag values; no real exception delivery or frame model qualification is claimed.

The previous 151168-execution shift/multiply/divide regression incorrectly expected C=0 for EDIV and did not test EDIV N. Its EDIV PASS is superseded as a conformance claim; retain historical execution counts, not an unqualified zero-defect claim. A separately published candidate [branch qualification/cpu16-division-reference-01](https://github.com/DDex89/neon-sbec3-firmware/tree/4c0cf641cbb6df5d85d4569ab052be8900bf9416) has a focused emulator-only correction and corrected prior oracle; verified candidate interpreter blob `4c23b87f4f9ed409f62b1309eb7bd9e23971dfb9` and prior runner blob `75b4a0938546f6fb2810fc2e7c3f86a6a7bd5ebd`. Both locally executed candidate tests pass: 16320/16320 manual-based checks and 151168/151168 corrected prior regression. ASLM/ASRM still unsupported. EDIV divide-zero Halt is only an instruction-model stop; EDIVS overflow Halt remains a conservative model policy. No full exception/timing/ROM regression. Candidate not merged into main, pending impact and stock regression; main remains FAIL for the stated division gaps. No stock FLASH, ASM, calibration, XDF, CI or hardware changes. S01/B03/B04 OPEN. Do not add synthetic runs to firmware counts.

## CPU16-DIVISION-REFERENCE-01 — candidate regression and register-transfer coverage (2026-12-05)

Candidate revision [30a6844](https://github.com/DDex89/neon-sbec3-firmware/tree/30a6844c3262c8f557e838baf381efae16e42d95). All nine locally executed interpreter/dependency/runner Git blobs match that revision: four core/dependency files and five runners. Baseline core blob 6d3b53e241085d4f686af59a06cb5a3c05315d37; candidate 4c23b87f4f9ed409f62b1309eb7bd9e23971dfb9. Local Python runs on synthetic instruction memory only.

| Candidate synthetic runner | Executions | Result |
|---|---:|---|
| Division reference | 16320 | PASS |
| Shift/multiply/divide with corrected EDIV oracle | 151168 | PASS |
| Immediate ALU | 531548 | PASS |
| Ordinary memory load/store | 46836 | PASS |
| New register transfer | 27200 | PASS |
| Total | 773072 | PASS |

Existing frame self-test separately passed (190 call/return and 384 already-accepted IRQ/RTI cases, plus nested/masked controls). The new [register-transfer runner](https://github.com/DDex89/neon-sbec3-firmware/blob/30a6844c3262c8f557e838baf381efae16e42d95/tools/cpu16_register_transfer_regression.py) has executed/published blob 9b5957106f3b681b9b63dffc91295f8b49551480. It covers 34 inherent mnemonics, with the register-data oracle based on [CPU16RM](https://www.nxp.com/docs/en/reference-manual/CPU16RM.pdf) tables 5-4, 5-5, 5-26, 5-27, 5-28. Counts per core: 3200 accumulator transfers, 6400 register exchanges, 9600 index/stack-pointer transfers, 4000 writes to extension fields and 4000 reads from extension fields. Both shared-interpreter frame modes tested, representative boundary values and four selected banks. Checked data/extension field values, preservation of other data, PC and absence of operand memory accesses. CCR conformance outside the new runner's scope. Both baseline and candidate pass all 27200 transfer executions and the existing frame self-test.

These are regression executions, not additive unique cases. The candidate has passed the selected synthetic suite; ASLM/ASRM remain unsupported, full ISA and CCR, peripheral timing, exception delivery and original-ROM regression remain open. No claim of a stock firmware or physical pass. Main core unchanged and candidate not merged. No firmware, calibration, XDF, hardware or CI changes. S01/B03/B04 remain OPEN.

## CPU16-DIVISION-REFERENCE-01 — selected stock-ROM regression (2026-12-05)

Independent local replay, Python 3.13.5, original private evidence ZIP (CRC passed, seven ROM SHA-256 identities matched the pinned manifest). Normalized baseline core blob 6d3b53e241085d4f686af59a06cb5a3c05315d37; candidate core blob 4c23b87f4f9ed409f62b1309eb7bd9e23971dfb9 matches [30a6844](https://github.com/DDex89/neon-sbec3-firmware/tree/30a6844c3262c8f557e838baf381efae16e42d95). Archived frame/decoder/ISA dependencies unchanged. Existing runners and gen_source blob identities match the reviewed main revision 677d33c86d48f3a773311c1df0c67abc17ff338d: stock_family_c_s01_audit.py 04cdabcd8b1c40b7765ace4279574729c20e5235, stock_family_c_rekey_audit.py 12583d900a9b233c1f3411f0bce9babeacd88395, its EEPROM fixture dependency 7a8db53eaa39202cf6501fe21785d539beeed6c1, simtest.py f03dbf033e5bab25ba1f3ff45f1d0ede3052a7bd, gen_source.py 99fc644acf90f072d7495779510bc32b597f6a85. Other annotation and analysis inputs from the archived snapshot, not independently matched to current main.

| Family C existing fixtures | Cases per core | Baseline | Candidate |
|---|---:|---|---|
| Reset marker | 64 | PASS | PASS |
| Modeled QSPI restore | 178 | PASS | PASS |
| Shutdown admission | 4096 | PASS | PASS |
| Early rekey | 2 | PASS | PASS |
| Total | 4340 | PASS | PASS |

Both original 128 KB Family C images passed the unchanged archived fixtures. Rekey milestone logs match exactly. Instrumented replay counted 27 IDIV executions in rekey per core, none of the four division mnemonics in the first three fixture groups. Supplied peripheral responses only.

| Stock ROM | Completed simtest model comparisons per core | Baseline / candidate | Substantive log SHA-256 |
|---|---:|---|---|
| 05007038 | 13310 | PASS / PASS | d0984ff7540120d617e7ba369442b072555fa5f462ce7cb0932325a3849e5598 |
| 05293148AA | 13310 | PASS / PASS | 5b3255288d3f06bcd504ad717fd4dcf63cbd24f20c915c269fc5baf3ffb69025 |
| 05269833AH | 13310 | PASS / PASS | cb4f4baa0decf37751c780d3ae8a0ed844f45d3ac1eaefa9e4a23ce444736f15 |
| 05269833AI | 13310 | PASS / PASS | f6f006628a4dac85b4137a04fa5faabd9d24bb237b8f9fcca68b1ea3029f0d1c |
| 05269834AJ | 13310 | PASS / PASS | f3518f1fd69871820532564bf9e3c051e024060e1bb714d295261e192a0ce2dc |
| 05293190AC | 13310 | PASS / PASS | 86768b1444ea223b1a5a5826d646f2b0352835fe19d1734714bbc0111f924b6a |
| 05032017AA | 5408 | PARTIAL / PARTIAL | 55779abcd358078c0064c63c6db2c5d8c542a00979df367a0ac8178c2b3cf7d5 |

Six complete simtest runs per core: four 52-by-52 Lookup3D grids and 2494 CalcFuelPulse comparisons each, existing tolerance criteria. Complete logs identical byte-for-byte, including counts from a non-mutating wrapper around the four division methods. This is aggregate oracle/output agreement, not comparison of every pair of intermediate register values. G completes two lookup grids before both versions fail at absent PartThrottleSpark annotation key; only the matching stdout prefix (before traceback) is hashed, not full exception logs. Initial parallel reference-image run exceeded the tool time budget; rerun completed on both versions and the table records only completed results. No inferred missing table aliases. Total 85268 completed simtest comparisons per core, plus 4340 existing Family C fixtures, 89608 per core / 179216 across both cores, not additional global unique cases. The existing synthetic EDIVS preamble (17 controls per ROM) is excluded from stock comparison counts. Instrumentation counted 85874 stock IDIV instructions in simtest, plus 27 in rekey per core; no observed stock FDIV, EDIV or EDIVS in these selected runs. Thus this is useful stock IDIV-path regression, not proof of the candidate's complete division behavior on all ROM paths.

**Selected stock regression PARTIAL PASS.** Family G annotation-aware fixture, complete stock path coverage, CCR/DSP, exception delivery, peripheral timing, natural Main/Shutdown and physical validation remain open. Candidate not merged; main core unchanged. No FLASH, ASM, calibration, XDF, CI, hardware or private binary publication. S01/B03/B04 remain OPEN.

## CPU16-DIVISION-REFERENCE-01 — Family G named-table lookup extension (2026-12-05)

[Read-only regression runner](https://github.com/DDex89/neon-sbec3-firmware/blob/0bad3d41e33d914661d7f6c0b74dc7669f7488e3/tools/stock_family_g_lookup_audit.py), executed/published Git blob 0c00e84e25b27ba0a8b8240718cf251bb5822eb2, SHA-256 109481c42590346422074c45f90e9ac603b07e0104ce18e7cbdca4d94731e002. Python 3.13.5. Local archived Family G ROM 05032017AA SHA-256 matches its pinned manifest and annotation identity. Local baseline core normalized blob 6d3b53e241085d4f686af59a06cb5a3c05315d37; locally reconstructed candidate blob 4c23b87f4f9ed409f62b1309eb7bd9e23971dfb9 exactly matches published candidate revision 30a6844c3262c8f557e838baf381efae16e42d95. Seven checked archived dependencies (decoder, ISA, gen_source, simtest, G stats/tables/labels) match the published runner revision after line-ending normalization. Not a verification of every archive file.

The earlier simtest assumes three absent Family G names: PartThrottleSpark, WotSpark and PartThrottleMapScale. No aliases or offsets were inferred. Instead, the separate fixture tests eleven already named 3D tables using the existing independent bilinear interpolation oracle and tolerance of one raw count. A 13-by-13 grid per table includes endpoints and representative interior values. Per core: 338 fuel-table inputs, 845 spark correction inputs, 676 driveline correction inputs, total 1859. Both cores completed all 1859 comparisons; max absolute error 0.8876953125 count, zero tolerance failures. A preliminary dual-core run also directly compared each output; zero disagreements. The subsequently published runner was independently run on both local cores: identical ordered output-byte SHA-256 391fefeae9db7c6c834f94747317280cbdbdd9b60b7df78096393b3d8aaa9493 and identical stdout SHA-256 f9d2f884192773a4b0e574d7fe69f5260105f7584d93d44ce4a4899e487485e2. Total 3718 comparisons across the two executions of the published runner. No additive global unique count (some overlap with prior lookup tests); preliminary run not added to totals.

This establishes selected Family G interpolation equivalence, not the missing base spark maps or the original CalcFuelPulse scenario, full simtest completion, complete CPU16 division path coverage, CCR/DSP, exception/timing, ECU lifecycle or physical qualification. Main core unchanged and candidate not merged. No stock ROM, ASM, calibration, XDF, CI, hardware or private binary changes. S01/B03/B04 OPEN.

## Synthetic CPU16 ordinary-memory RMW and half-carry regression — 2026-12-05

[Executed runner](https://github.com/DDex89/neon-sbec3-firmware/blob/29b4db69750d3265c60a357c5a8b02700292dc11/tools/cpu16_rmw_halfcarry_regression.py), verified published Git blob 358388032087cf4cf1b9f9e4230a852634038a7c, SHA-256 b57da334ba9dabc6a367870788c931601c3683d320987f21e78870b02f9fd1f1. Actual local execution using Python 3.13.5. Four normalized source/dependency blobs extracted from the supplied RAR match the reviewed main revision 6d6fad08f2c37afa518697b7d679a7dc818adce4. Baseline core 6d3b53e241085d4f686af59a06cb5a3c05315d37, reconstructed division candidate verified against published core blob 4c23b87f4f9ed409f62b1309eb7bd9e23971dfb9 at candidate revision 30a6844c3262c8f557e838baf381efae16e42d95. Identical runner on both versions, exit zero.

| Synthetic operation group | Baseline | Candidate |
|---|---:|---:|
| Byte RMW/TST, EXT | 11264 | 11264 |
| Word RMW/TST, EXT | 704 | 704 |
| Byte ADD/ADC, immediate, including H | 32768 | 32768 |
| Total | 44736 | 44736 |

22 memory mnemonic forms and four byte-add forms, both shared-interpreter frame modes. RMW exhausts byte values and samples 16 word values, both incoming C states, single ordinary synthetic memory address. Arithmetic expectations, NZVC, PC, expected reads/writes, code preservation and adjacent canaries checked. Byte ADD/ADC checks every low-nibble pair, four selected upper-nibble pairs, both incoming C and H states, result and NZVCH. Zero assertion failures on either core. Total 89472 executions across versions; not additive independent firmware cases. The oracle checks stated mathematical expectations, not full CPU16RM conformance; H preservation by other instructions, other RMW addressing forms, full CCR/DSP, timing, exceptions, stock path coverage and hardware remain outside the test. Main core unchanged, candidate not merged, no ROM/firmware/calibration/XDF/CI/hardware actions. S01/B03/B04 remain OPEN.

## CPU16-ISA-CLOSURE-01 — handler inventory and missing data instructions (2026-12-05)

Priority changed to complete CPU16 ISA/model coverage before returning to Family G. This includes documented DSP and infrequently used instructions, not only opcodes observed in stock SBEC3. Candidate branch qualification/cpu16-division-reference-01 extended from 30a6844c3262c8f557e838baf381efae16e42d95 to [77d6d94](https://github.com/DDex89/neon-sbec3-firmware/tree/77d6d94a43289f282201a64191a0c0f5881fe307). The archived simulator, frames, decoder and ISA files were extracted from the supplied RAR and LF-normalized; their four Git blob IDs matched the reviewed baseline. Reconstructed division candidate matched blob 4c23b87f4f9ed409f62b1309eb7bd9e23971dfb9 before new changes. Actual Python 3.13 instruction-model runs on synthetic data; no stock image execution.

| Page | Bundled opcode forms | Baseline handler paths (including raw-only) | Candidate handler paths (including raw-only) | Still absent |
|---|---:|---:|---:|---:|
| 00 | 246 | 240 | 244 | 2 |
| 17 | 186 | 186 | 186 | 0 |
| 27 | 202 | 187 | 189 | 13 |
| 37 | 208 | 199 | 202 | 6 |
| Total | 842 | 812 | 821 | 21 |

One form (RTI) is raw-only. The [inventory runner](https://github.com/DDex89/neon-sbec3-firmware/blob/77d6d94a43289f282201a64191a0c0f5881fe307/tools/cpu16_isa_inventory.py) (blob 1ade56c402eb35db0e6e880aa47297339fed3fa7) classified the existing table by explicit handler/alias and reviewed generic mnemonic groups. 261 distinct mnemonics, 4210 decoder comparisons PASS (five operand patterns per bundled form). This is consistency with the bundled table, not independent exhaustive verification of the manual or semantic execution of all forms.

New handlers implemented in candidate core blob 295c5b7873d3efeb13b18a42f1991d4d8a66fc8b. Reference: [Motorola CPU16RM](https://www.nxp.com/docs/en/reference-manual/CPU16RM.pdf), printed pp. 6-95/96 (DAA), 6-141 (LDED), 6-156/157 (MOVB/MOVW), 6-203 (STED). The [executed regression](https://github.com/DDex89/neon-sbec3-firmware/blob/77d6d94a43289f282201a64191a0c0f5881fe307/tools/cpu16_gap_data_regression.py) (blob f00c8f153ddab89673d5a49afb07a2b4f3301e49) tested both shared-interpreter modes.

| Added mnemonic | Forms | Defined-state executions |
|---|---:|---:|
| DAA | 1 | 40000 |
| LDED | 1 | 720 |
| STED | 1 | 720 |
| MOVB | 3 | 1800 |
| MOVW | 3 | 1800 |
| Total | 9 | 45040 |

All 45040 selected executions PASS. DAA covers all valid packed-decimal addend pairs with two incoming carries; undefined V is not asserted. Three representative undocumented input states per mode produce an explicit model Halt, not a hardware exception claim. Long-word transfers preserve CCR, sampled even/odd ordinary memory addresses; MOVB/MOVW cover all three forms with signed post-offset, sampled banks and values, expected NZV and preserved other flags, source/destination contents and adjacent data. No full address space, bus coherency, or cycle behavior asserted. Six additional DAA policy stops excluded from the PASS count.

Remaining absent forms: MAC, RMAC; LDHI, TEDM, TEM, TMXED, TMER, TMET, ASLM, CLRM, PSHMAC, PULMAC, ASRM; ACED, LBMV, LBEV; LPSTOP, WAI, SWI, TDMSK, BGND. RTI remains mode-specific. Full ISA semantics for existing handlers, complete CCR, DSP state, timing, model of stop/exception behavior and physical validation remain OPEN. Full previous-suite regression of the newly extended candidate has not yet been run. No new ROM or global firmware cases. Main core unchanged; no FLASH, ASM, calibration, XDF, CI or hardware changes. S01/B03/B04 remain OPEN.

## CPU16-ISA-CLOSURE-02 — DSP data state (2026-12-05)

[Candidate](https://github.com/DDex89/neon-sbec3-firmware/tree/e62862abf16982df2ed544a7988619ac304eb021), core blob 7d4edc3511a0177bd98369b7634f050c3a9b608f, [synthetic runner](https://github.com/DDex89/neon-sbec3-firmware/blob/e62862abf16982df2ed544a7988619ac304eb021/tools/cpu16_dsp_state_regression.py) blob 1976a53eef5c126da1a73a21b040bdbad43f2b3f. Both exact local executed blobs verified on GitHub. Local Python 3.13.5. Reference [CPU16RM](https://www.nxp.com/docs/en/reference-manual/CPU16RM.pdf) pp. 6-79, 6-142, 6-223, 6-226, 6-228, 6-231 and Fig. 11-1.

Implemented CLRM, TEDM, TEM, TMXED, TDMSK, LDHI in the candidate; introduced raw 36-bit AM, HR/IR and XMSK/YMSK fields with synthetic entry defaults (not hardware reset state). Actual synthetic checks in both shared-interpreter frame modes: CLRM 16384, TEDM 1024, TEM 131072, TMXED 16384, TDMSK 131072, LDHI 3072; total 299008 PASS. Exhaustive raw 16-bit inputs for TEM/TDMSK with rotating sampled CCR values; representative combinations for other operations, ordinary model memory, full tracked register snapshots, CCR, PC, access sets and unchanged data. No modulo-addressing execution or full DSP state conformance. Earlier DAA/LDED/STED/MOVB/MOVW suite reran: 45040 defined-state PASS plus six policy stops. Inventory rerun: 4210 decoder comparisons PASS against the bundled table; 827/842 forms have handler paths including raw-only RTI, 15 absent (MAC, RMAC, TMER, TMET, ASLM, ASRM, PSHMAC, PULMAC, ACED, LBMV, LBEV, LPSTOP, WAI, SWI, BGND). Handler presence is not full semantic qualification. Shift EV description in pp. 6-38/6-45 should be reconciled with signed range Table 11-1 before implementation; no assumptions added for those instructions. Full earlier-suite regression, complete CCR, DSP arithmetic, timing, exception and hardware state remain open. No original ROM execution, additive firmware cases, main core change, FLASH, calibration, XDF, CI or hardware action. Family G deferred; S01/B03/B04 OPEN.

## CPU16-ISA-CLOSURE-03 — AM arithmetic and flag branches (2026-12-05)

[Candidate](https://github.com/DDex89/neon-sbec3-firmware/tree/374e1939c3d8786f4f0eb84c5fa21964ecd4d0d7), core blob 7fccb9b740289b7f11bca6a19fd20da30989b54a; [runner](https://github.com/DDex89/neon-sbec3-firmware/blob/374e1939c3d8786f4f0eb84c5fa21964ecd4d0d7/tools/cpu16_dsp_arithmetic_regression.py) blob b90d55ec76cf0f8550c37e227c802276298c2f11. Both published blob IDs match the files actually executed. Reconstructed pre-change core matched published CLOSURE-02 blob 7d4edc3511a0177bd98369b7634f050c3a9b608f. A synthetic baseline ACE check observed AM=0x012345678, E=0x0003 for initial AM=0x012345678, E=1, D=2; the documented result is AM=0x012355678, E=1. Thus an existing handler was incorrect, not merely absent. Corrected ACE and added ACED, ASLM, ASRM, LBMV, LBEV.

Reference [Motorola CPU16RM](https://www.nxp.com/docs/en/reference-manual/CPU16RM.pdf), printed pp. 6-7/8, 6-38/45, 6-121/129 and 11-4/9. The instruction-specific ACED MV rule conflicts with the sticky MV description in 11.5.2. The ASLM/ASRM glossary EV description omits comparison with AM35, unlike Table 11-1. Candidate explicitly uses the section 11 signed-range/sticky-MV interpretation, sets EV on sign overflow, and tracks an internal SL bit; this is a model policy, not resolution by hardware evidence. SL stack restoration is not yet implemented.

Actual synthetic regression in both shared-interpreter modes: ACE 23520, ACED 23520, ASLM 480, ASRM 480, LBMV 80, LBEV 80; 48160 pass against selected model expectations. Of these 8556 cases distinguish competing glossary rules (8412 ACED, 144 ASLM); 39604 do not distinguish those specific conflicts. Do not treat the 8556 as independently resolved hardware semantics. Sampled boundary operands and flags, preserved accumulator data, modeled sign latch, PC and memory access sets checked. For branches only the next PC is observed, no target code executed. Existing CLOSURE-01 data suite reran: 45040 defined-state checks PASS plus six model stops. Bundled ISA inventory reran: 4210 decoder checks PASS; handler paths 832/842 incl. raw-only RTI, 10 absent: MAC, RMAC, TMER, TMET, PSHMAC, PULMAC, LPSTOP, WAI, SWI, BGND. Prior shift/multiply test includes expected ASLM/ASRM unsupported controls, which must be revised before a full previous-suite rerun. No full earlier-suite or DSP/CCR conformance, SL stack restoration, hardware timing or ROM regression asserted. Main core unchanged; Family G deferred. No firmware/calibration/XDF/CI/hardware changes; S01/B03/B04 OPEN.

## CPU16-ISA-CLOSURE-04 — DSP conversion (2026-12-05)

[Candidate](https://github.com/DDex89/neon-sbec3-firmware/tree/f5ff180e2908ed7ecbba3e084b48ec5f24def8e3), core blob 2e7424c9cb766cd9333f76c53e867a03e84d201d; [runner](https://github.com/DDex89/neon-sbec3-firmware/blob/f5ff180e2908ed7ecbba3e084b48ec5f24def8e3/tools/cpu16_dsp_conversion_regression.py) blob fc8831965423a8a1caa169e2a8f82233fe6dfe30. Executed local and published blobs match. Starting local core matched CLOSURE-03 blob 7fccb9b740289b7f11bca6a19fd20da30989b54a. Core SHA-256 79b05f9fd05d7acd998f95c25fd307ac2270c67ab3ee9c91563d2ec1d3c2071a; runner SHA-256 7f19d5a12b2b87d9c04bd17bb9f5428bb20153052ee43cc7f57a4997f1aa9ab3.

Implemented TMER/TMET. Reference [Motorola CPU16RM](https://www.nxp.com/docs/en/reference-manual/CPU16RM.pdf), pp. 6-229/230 and 11-4/6; Tables 11-1/2. TMER uses convergent rounding in temporary storage and retains prior overflow flags, setting new overflow flags where applicable; TMET preserves EV/MV. Saturation selects positive/negative limits using AM sign or SL; AM unchanged. Model policies: final E supplies N/Z (glossary), whereas TMET section 11.7.2.2 mentions AM31; EV retention on TMER follows its instruction glossary, no hardware resolution. Injected CCR/SL patterns include artificial combinations, not necessarily reachable hardware states. Undefined E with SM disabled and EV/MV set is represented by a deterministic low word, excluded from result and NZ assertions; overflow and unaffected state still checked. TMER EV on temporary extension overflow and sign-latch update are modeled according to selected interpretation. No claim of exhaustive reachable-state conformance.

Actual synthetic regression using Python Fraction/round reference, both shared-interpreter modes: TMER 659320 executions (657808 E/NZ asserted by the selected oracle, 1512 unspecified-result exclusions); TMET 659320 (658240 E/NZ asserted, 1080 exclusions). Total 1318640, all assertions pass. Of 1316048 E/NZ checks, 684 TMET cases distinguish final-E N from AM31 N; explicit model-policy subset, not independent resolution. Five upper-word values exhaustively exercise all 65536 fractional values per mnemonic/mode. Additional boundary grids, sampled CCR and both SL values; AM, other sampled registers, PC and absence of operand memory accesses checked. This is selected synthetic coverage, not an independent full hardware oracle.

Reran CLOSURE-01 data (45040 defined checks + six policy stops), CLOSURE-02 DSP state (299008), CLOSURE-03 arithmetic (48160, incl. 8556 previously identified policy conflicts). All assertions passed; no new unique cases from reruns. 4210 decoder consistency comparisons PASS; inventory 834/842 handler paths incl. raw-only RTI, eight absent: MAC, RMAC, PSHMAC, PULMAC, LPSTOP, WAI, SWI, BGND. Full earlier-suite rerun, DSP/CCR disputes, timing and physical qualification remain open. No original ROM execution, no additive firmware-case count. Main core unchanged; Family G deferred; no firmware, calibration, CI, XDF or hardware changes. S01/B03/B04 OPEN.

## CPU16-ISA-CLOSURE-05 — MAC/RMAC and DSP state preservation (2026-12-05)

[Candidate](https://github.com/DDex89/neon-sbec3-firmware/tree/d1cfc81fa772ac7c6248b5e203149f6039c14617), core blob 977d31657202d6f74bb3558934840b47d6336d89, SHA-256 04587d75f650320b75b3b909ba335d4bd766c6cd61a9d1f8f6c11a83d2b9659c. Starting local core matched CLOSURE-04 blob 2e7424c9cb766cd9333f76c53e867a03e84d201d. [MAC runner](https://github.com/DDex89/neon-sbec3-firmware/blob/d1cfc81fa772ac7c6248b5e203149f6039c14617/tools/cpu16_mac_regression.py) blob cb45c8db095a7421b4d5621e2825cba21b058db6, [DSP state preservation runner](https://github.com/DDex89/neon-sbec3-firmware/blob/d1cfc81fa772ac7c6248b5e203149f6039c14617/tools/cpu16_dsp_stack_regression.py) blob 58ff815600fbe569b00e5f4fd135e5c42f1ef065. All three published blobs match actual local executed files.

Reference: [Motorola CPU16RM](https://www.nxp.com/docs/en/reference-manual/CPU16RM.pdf), pp. 6-154/155, 6-174, 6-178/180 and 11.3/11.7.3/11.7.5. Implemented MAC, RMAC, PSHMAC, PULMAC in candidate. Actual synthetic instruction runs in both shared-interpreter modes: MAC 6568, RMAC 2524, PSHMAC 16384, PULMAC 16384; 41860 total. MAC operand offsets all 256 combinations with nine common mask settings; representative product/AM/CCR boundaries and selected RMAC repeat counts; 149162 accumulation iterations, confirmed by an additional non-mutating counter wrapper. Twelve undefined-mask policy stops excluded. The tests use ordinary synthetic DSP data and compare modeled data, flags, register values and memory access sets. RMAC is atomic in this instruction-level model; asynchronous suspend/resume and real cycle accounting are not modeled. The initial E=0x8000 iteration-count conflict (glossary 32769 vs section 11 32770) uses decrement/test policy yielding 32769; no hardware resolution. RMAC E and temporary D are not asserted as defined architectural results. Prior MV/EV/SL interpretation still applies. No bank-edge zero-mask transfer or exhaustive independent X/Y mask combinations are claimed.

PSHMAC/PULMAC tests cover normal synthetic round trips, preserving DSP state and unaffected CCR/data; six saved words and restored stack pointer. Section 11 save sequence and its inverse are a provisional model interpretation; conflicting glossary/section 11 layouts and reserved-bit content are not hardware-qualified. Round-trip success does not independently establish the physical stack layout. No asynchronous exception frame or actual interrupt resumption was tested.

Reran all CLOSURE-01/02/03/04 suites on the new core: 45040 + 299008 + 48160 + 1318640 = 1710848 executions; all performed assertions pass under previously documented model policies/exclusions, plus six DAA policy stops. Decoder 4210 comparisons PASS. Total current pass 1756918 instruction executions/decoder comparisons, not unique cases; control stops and internal MAC iterations not added. Inventory 838/842 handler paths including raw-only RTI. Four absent forms: LPSTOP, WAI, SWI, BGND. Full ISA semantics, conflicting reference rules, previous pre-CLOSURE suite rerun, timing and hardware validation remain OPEN. No original ROM execution or additive firmware cases. Candidate unmerged; main core unchanged. Family G deferred. No firmware/calibration/XDF/CI/hardware changes. S01/B03/B04 OPEN.
