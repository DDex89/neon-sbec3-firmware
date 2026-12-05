# Tools and build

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
| `tools/gen_source.py` | Writes `00_equates.asm` and one source file per 64 KB bank, with names and notes from `annotations/` |
| `tools/caltables.py` | Finds the calibration tables from the calls to the lookup routines |
| `tools/catalogue.py` | Writes the calibration catalogue (`docs/catalogue/`) |
| `tools/xref.py` | Cross-reference of RAM variables and calibration addresses: who reads and writes them |
| `tools/port.py` | Carries the reference annotations over to another image (`annotations/ports/`). `--via` and `--hand` stand in for the VIA and HAND entries of an image that is not listed |
| `tools/isr_races.py` | Candidate races between interrupt levels (lost updates, torn reads and writes, clobbered temporaries) and handlers that lower their own mask; interrupt levels from the init code, IPL by a context-sensitive walk with the call stack and a constant A. Read only |
| `tools/isr_races_report.py` | Runs `isr_races.py` on one image per family and writes [isr_races.md](isr_races.md) with the review notes from `annotations/isr_races_review.json` |
| `tools/sci_peek.py` | Read-only memory access to a stock 128 KiB SBEC3 PCM over SCI with a ChryslerScanner (V1 or V2): stock command `$26` (bank $00/$01 flash, $0F RAM), nothing else is sent. Modes: `poll` (RAM range to CSV, e.g. the ReCore candidate bytes $F85F2..$F85FF), `dump` (128 KiB flash, resumable; one byte per request, roughly four main-loop passes each, so expect a few hours), `peek`, `selftest` (simulated scanner with the stock PCM in the CPU16 model; needs pyserial only for real hardware) |
| `tools/fault_rows.py` | Lists the FaultTable rows of an image: P-code, blink code, attribute bits (report gate, MIL/freeze frame, charge lamp) and the routines that load each row |
| `tools/flag_xref.py` | Checks, per image, that descriptions citing a bit of a RAM flag byte (default EquipmentFlags) name a bit the reading routines test, and that each bit text matches the code; run after `port.py` and `gen_source.py` |
| `tools/bench_io_report.py` | Writes [bench-io-128k.md](bench-io-128k.md): analog inputs, temperature range switching, crank/cam inputs, outputs and the fault rows by bench item for 04887050 and 05293013AC |
| `tools/crank_cam_fixture.py` | Runs an ECU-Test-Bench crank/cam profile (default: the vendored copy of NEON_420A_CANDIDATE_01 in `third_party/ecu-test-bench/`) through the stock interrupt code of a 128 KiB image in the CPU16 model, with a small GPT/ADC/QSPI model: every input polarity and 0/360° cam shift at several rpm and start angles; reports sync, drops, cam errors, cylinder index per candidate TDC, interrupt length and output compare edges. `--scenarios` runs speed ramps, missing pulses and glitches. `--main` boots through Reset and runs the stock main loop and PIT between interrupts, with modelled sensors (about 20 times slower). `--relays` records when the ASD and fuel pump relay bits change after Reset (key-on, cold key-on, cranking and stop, no cam signal, running and stop, after more than 12 s of running, cold cranking at low battery). `--check` compares any of these runs with the recorded result. Result: [bench-io-128k.md](bench-io-128k.md#crank-and-cam-signals) |
| `tools/newimage.py` | From a new dump to annotated source and an XDF in one run, in a copy of the repository under `out/newimage/<name>/` (the repository is only read): identifies the dump (`dumpcheck.py`), picks the closer stock image or the hand-annotation family, carries the annotations over (`port.py`), writes the source and checks the byte-identical rebuild, writes the XDF. Tried on stock images as if unknown (`--exclude` the image and its family): A, C and E images carried over with 95-100 % of the names at the addresses of their committed ports, rebuilds byte-identical |
| `tools/cpu16sim.py` | Instruction-level CPU16 simulator for running single routines of an image ([fuel-pulse.md](fuel-pulse.md)) |
| `tools/cpu16frames.py` | Opt-in variant of the simulator that keeps the real stacked return frames (PC and CCR) for subroutine calls and supplied interrupts; it does not model interrupt recognition or timing |
| `tools/simtest.py` | Checks signed `EDIVS` and compares stock `Lookup3D` and `CalcFuelPulse` with independent models |
| `tools/revision.py` | Flash and RAM inventory of an image: free space, stubs, routines switched off by the calibration ([revision.md](revision.md)) |
| `tools/caldiff.py` | Compares two images of one family table by table (`docs/diffs/`) |
| `tools/xdf.py` | Writes the TunerPro definition of an image (`xdf/`) |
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

## CPU16-ISA-CLOSURE-06 — system instructions and opcode dispatch (2026-12-05)

Candidate based on `d1cfc81fa772ac7c6248b5e203149f6039c14617`. Reference: [CPU16RM](https://www.nxp.com/docs/en/reference-manual/CPU16RM.pdf), CCR §3.3.1, instruction glossary, timing §8 and exceptions §9.7.2/§9.8.

- LPSTOP with S=1 continues as a NOP. With S=0 it suspends and captures IP for the wake decision. This follows the CCR definition, detailed glossary prose and §8.2.2.5, which resolve the conflicting short operation text.
- WAI suspends at the next instruction boundary. In the raw frame model the explicit accepted maskable IRQ input can resume WAI or LPSTOP above the relevant IP, preserving the existing level 1–6 contract. Synthetic register reset clears suspension. Hardware reset/vector sequencing, IRQ7, sampling delays and arbitration are outside this model.
- SWI uses data vector $000C. BGND with BDM disabled takes the documented illegal-instruction vector at $000E. The bank-zero target and stacked next-instruction address plus six support architectural RTI in both frame modes. Enabled BDM suspends normal execution. BDM serial commands and GO, physical FREEZE, clock control and peripheral state remain open.
- Full-form dispatch exposed missing mask words for BCLRW $2708 and BSETW $2709. The decoder table now uses their documented six-byte form, with signed offset followed by the word mask. Tests check the eight BCLR/BSET word forms, access sets, flags and instruction length. For BSETW, the detailed glossary preserves C despite the inconsistent summary flag symbol.

Windows CLI, Python 3.13.5. 15/15 selected runners exited 0 in the final run. Handler inventory: 842/842 forms, 261 mnemonics. Decoder: 4,210 bundled-table comparisons; dispatch: 1,684 benign single-step cases in two frame modes. Separate targeted checks: 351 system scenarios and 64 word-mask cases. The legacy integer shift suite now leaves DSP shift assertions to the existing dedicated DSP runner.

CLOSURE-01–04 rerun: 1,710,848 executions, including 2,592 conversion cases with unspecified results excluded from the relevant output assertions; six DAA policy stops are separate. CLOSURE-05 rerun: 41,860 defined-state executions, 149,162 accumulation iterations and 12 separate mask-policy stops. Earlier reruns: ALU 531,548; memory 46,836; integer shifts/multiply/divide 151,168; division reference 16,320 (including model-policy cases); register transfers 27,200; RMW/half carry 44,736; raw frame 190 call/RTS and 384 accepted IRQ/RTI plus controls. These are overlapping runs of synthetic fixtures.

| Reference form | Nominal CPU16 clocks (CLT) | Timing evidence |
|---|---:|---|
| LPSTOP, S=1 / S=0 | 4 / 20 | Glossary; §8 table 8-4 distinguishes the IP write when stopping |
| WAI | 8 | Glossary; timing covers entry, with standby duration external |
| SWI | 16 | Glossary; §8 table 8-2 lists three program and three operand accesses |
| BGND | N/A | Glossary; separate handling for BDM entry and illegal instruction |
| RTI | 12 | Glossary; §8 table 8-2 lists three program and two operand accesses |
| BCLRW / BSETW | 10 | Glossary; nominal six-byte forms |

Reference values assume the aligned 16-bit, two-clock bus used by §8.3. The Python emulator has no E-cycle counter or bus timing trace. Full instruction/CCR semantics, cycle-accurate timing, hardware and stock-ROM execution remain open. The RMAC count discrepancy, DSP save layout and asynchronous DSP suspend/resume are still open. Family G stays deferred and S01/B03/B04 stay open.

## CPU16-SEMANTIC-QUALIFICATION-01 (2026-12-05)

Baseline candidate `0c64813cf9ad46e2a727165f70505770373a4e1c`. [Executed manifest](cpu16-qualification-01-manifest.json) and [842-form matrix](cpu16-qualification-01-opcodes.csv). Reproduce with `python tools/cpu16_qualification.py --output <new-directory>`. The runner records each input's Git blob and SHA-256, exit status, elapsed time, stdout/stderr fingerprints and opcode observations. The new output directory also contains per-suite stdout, stderr and trace files.

The baseline SXT test failed for B=0 and CCR=0 because Z remained clear. SXT now sets N and Z from A and preserves the other CCR bits, per [CPU16RM](https://www.nxp.com/docs/en/reference-manual/CPU16RM.pdf) p. 6-213. CPU16RM §4.3 and the instruction glossary are the reference for the expanded ALU/address checks. The oracle computes signed overflow and unsigned carry/borrow from arithmetic bounds. LD/ST tests now include all 15 LDS/STS forms and check preserved stack bank, full CCR, and data-access sets.

CPython 3.13.5 on Windows completed all 18 suites with exit 0 and empty stderr (61.88 s aggregate suite time). New checks: 2,048 SXT result/CCR cases plus 233,280 result/CCR/access cases across 360 ALU forms. The expanded LD/ST suite covers 132 forms in 53,584 executions, including 6,748 executions in the 15 added LDS/STS forms. Three historical fixtures are imported byte-identically from main: exhaustive byte ALU (4,194,304 executions), transfer/exchange (196,608), and RMW/half carry (44,736; already exercised in CLOSURE-06). Reruns and two frame modes may cover the same architectural inputs. Individual suite exclusions and policy stops still apply.

The matrix records 842/842 decoder/dispatch forms, 614 forms observed in targeted suites and 493 with whole-CCR comparisons on selected input states from the expanded ALU and LD/ST suites. The remaining 228 forms have dispatch evidence alone. An observation can include an auxiliary instruction, an expected stop or an output excluded by a suite. Full per-form architectural qualification remains open.

CLT rules map all 842 forms to CPU16RM Table 6-36 and Section 8, using the earlier CPU16-TIMING-REFERENCE-01 transcription. There are 793 fixed nominal counts, 30 ordinary conditional branches, three parameterized costs, LPSTOP entry, 14 bit-branch forms with unresolved taken/not-taken ordering and BGND with no scalar. RMAC's iteration policy remains unresolved. The reference assumes the nominal aligned 16-bit two-system-clock bus. Independent per-form glossary verification, emulator cycle counting, external delays and physical timing remain open. DSP stack layout, asynchronous DSP behavior, firmware regression and S01/B03/B04 remain open.

## CPU16-SEMANTIC-QUALIFICATION-02 — indexed RMW (2026-12-05)

Owner-executed Windows CLI output: six dependency Git blobs exact; 99 previously dispatch-only indexed RMW forms, 313632 synthetic executions, zero assertion failures. Existing 22 EXT RMW forms were excluded. Reused the prior arithmetic oracle and ordinary-memory fixtures; both frame modes share the interpreter. [Execution record](https://github.com/DDex89/neon-sbec3-firmware/blob/7954ff98bd3b6c87aa641644e4c4d75cb6a2d9be/docs/en/cpu16-qualification-02-rmw-manifest.json), [updated matrix](https://github.com/DDex89/neon-sbec3-firmware/blob/7954ff98bd3b6c87aa641644e4c4d75cb6a2d9be/docs/en/cpu16-qualification-02-opcodes.csv). Targeted observations 713/842; full CCR comparisons unchanged at 493; 129 dispatch-only forms remain. No independent rerun or prior-suite rerun claimed; no firmware cases added, core/ROM/calibration/XDF/CI/hardware changes or merge. Full architectural/timing/physical qualification and S01/B03/B04 remain open.

## CPU16-SEMANTIC-QUALIFICATION-02 — bit evidence reconciliation (2026-12-05)

The already executed QUALIFICATION-01 inventory includes 64 selected word-bit assertions across eight BCLRW/BSETW forms (result, whole CCR, address access), previously counted only as dispatch. [Reconciled matrix](https://github.com/DDex89/neon-sbec3-firmware/blob/cb9e2a5181662bfc76e262c83209baf6a9800155/docs/en/cpu16-qualification-02-bit-reconciled-opcodes.csv) and [record](https://github.com/DDex89/neon-sbec3-firmware/blob/cb9e2a5181662bfc76e262c83209baf6a9800155/docs/en/cpu16-qualification-02-bit-reconciliation.json): 721 targeted forms, 501 selected whole-CCR forms, 121 dispatch-only. No new executions. New byte BCLR/BSET runner covers 14 forms with 561024 planned ordinary-memory checks based on CPU16RM pp. 6-48 and 6-68; published but not executed. Bit branches and timing OPEN. No firmware/core/hardware changes.

### Q02 parallel register unary regression (2026-12-05)

[Runner](https://github.com/DDex89/neon-sbec3-firmware/blob/705fcb99081e9b8d5519cc1696f8b8d0756b0068/tools/cpu16_register_unary_regression.py), blob `775c3f71d16c37d30f0433b56963fb6e5fc21433`. Published, execution pending. 20 previously dispatch-only inherent COM/NEG/CLR/TST/INC/DEC forms, 25600 planned synthetic steps using the existing RMW mathematical oracle; exhaustive byte values, 16 selected word values, two frame modes and selected initial NZVC states. Checks register result, NZVC, accumulator aliases, index preservation and PC/access. No full CCR or timing claim. Cross-check of remaining 121 dispatch-only forms against the other 17 Q01 suite traces found no overlap. Existing pending byte runner remains pending. No new executions or coverage increase.

### Q02 byte bit and register unary results (2026-12-05)

Owner Windows CLI output confirms BCLR/BSET 14 forms, 561024 steps PASS, and register unary 20 forms, 25600 steps PASS, with all reported dependency hashes matching the pinned Q01 candidate. [Execution record](https://github.com/DDex89/neon-sbec3-firmware/blob/e2520c2c2110d0c3bf85e21bc0862d630c0f3234/docs/en/cpu16-qualification-02-byte-unary-manifest.json) and [matrix](https://github.com/DDex89/neon-sbec3-firmware/blob/e2520c2c2110d0c3bf85e21bc0862d630c0f3234/docs/en/cpu16-qualification-02-byte-unary-opcodes.csv). Q02 cumulative new 133 forms and 900256 synthetic steps, excluding the previously recorded RMW transcript repeated in the owner message and 64 reused word checks. Targeted observations 755/842; selected whole CCR 515/842; dispatch-only 87. Byte bit runner checks selected full CCR, unary runner checks NZVC only. No independent or full-suite rerun, no timing or hardware qualification, no firmware cases added, no core or firmware changes. S01/B03/B04 OPEN.

### Q02 relative and bit-branch functional regression (2026-12-05)

[Runner](https://github.com/DDex89/neon-sbec3-firmware/blob/1a65ebae7d102532d883a7df9c2c6f51d7203605/tools/cpu16_relative_branch_regression.py), blob `f8a3affcc4f207abf12ab484f08d4ac4ec812840`. Published, owner execution pending. 46 dispatch-only forms cross-checked against the current matrix and the 17 non-inventory Q01 suite traces (zero overlap). Planned 43008 relative-branch steps over 32 forms and 230400 bit-branch steps over 14 forms. Single-step only, ordinary synthetic instruction/data memory, selected full CCR and general register preservation, no target execution. CPU16RM 7.3 PC+6 displacement rule; no resolution of 14 timing source conflicts or cycle counting. No new execution count, coverage increase, firmware or core changes. Current coverage 755 targeted / 515 selected full CCR / 87 dispatch-only.

### Q02 relative and bit-branch results (2026-12-05)

Owner Windows PowerShell transcript: 32 relative forms (43008 steps) and 14 bit-branch forms (230400 steps), all 46 forms PASS, all five dependency hashes match pinned candidate. [Manifest](https://github.com/DDex89/neon-sbec3-firmware/blob/7e748621b6cb89b1cb923c0f830cd4b6f90c33f9/docs/en/cpu16-qualification-02-branch-manifest.json), [matrix](https://github.com/DDex89/neon-sbec3-firmware/blob/7e748621b6cb89b1cb923c0f830cd4b6f90c33f9/docs/en/cpu16-qualification-02-branch-opcodes.csv). Cumulative Q02 179 newly tested forms and 1173664 steps, no duplicate count for the previous byte/unary transcript. Targeted observations 801/842; whole CCR on selected states 561/842; dispatch-only 41. Single-step synthetic model evidence; 14 timing source conflicts remain OPEN. No independent/full-suite rerun, core or firmware changes, hardware execution or global firmware cases added. S01/B03/B04 OPEN.

### Q02 accumulator and index arithmetic preparation (2026-12-05)

[Runner](https://github.com/DDex89/neon-sbec3-firmware/blob/495fa9d57c34bebebff1df0bd368e16f45fba9e9/tools/cpu16_register_arithmetic_regression.py), blob `b03bf353c8dd5acee03c46520af9690eb66f6817`. 22 dispatch-only forms verified against the current 41-form gap: five accumulator forms and 17 index/SP arithmetic forms. Planned 1585664 synthetic register-only steps, including exhaustive byte operand pairs for ABA/SBA/CBA and selected word operands, full CCR on selected initial states, no operand memory access. CPU16RM glossary: 6-3 to 6-6, 6-17 to 6-27, 6-73, 6-195 and SDE. AIX/Y/Z Z result uses low 16 bits; AIS preserves CCR. Owner execution pending; no new executions counted, no core, firmware or hardware changes. Coverage unchanged at 801 targeted / 561 selected whole CCR / 41 dispatch-only.

### Q02 accumulator and index arithmetic results (2026-12-05)

Owner Windows PowerShell transcript: all 22 forms and 1585664 synthetic steps PASS, including exhaustive byte operand pairs for ABA/SBA/CBA and selected word operands. Four reported dependency hashes match the pinned Q01 candidate. [Execution record](https://github.com/DDex89/neon-sbec3-firmware/blob/ced5c406592117760944265bd35d31d53a8c8258/docs/en/cpu16-qualification-02-arithmetic-manifest.json), [updated matrix](https://github.com/DDex89/neon-sbec3-firmware/blob/ced5c406592117760944265bd35d31d53a8c8258/docs/en/cpu16-qualification-02-arithmetic-opcodes.csv). Q02 cumulative 201 newly tested forms and 2759328 steps. Coverage 823/842 targeted, 583/842 selected whole CCR, 19 dispatch-only. No independent or full-suite rerun, no timing qualification, no core or firmware changes, no hardware execution or global firmware cases added.

### Q02 CCR transfer and logical instructions preparation (2026-12-05)

[Runner](https://github.com/DDex89/neon-sbec3-firmware/blob/8ff7551568135f5474c17e5a28b38ba60f5a1e86/tools/cpu16_ccr_transfer_regression.py), blob `25cbc2945de65a2d4fccb56a2fa14e5d273b2593`. Six remaining forms TPA/TPD/TAP/TDP/ANDP/ORP, 74560 planned synthetic single-step cases. CPU16RM section 5.9, table 5-29 (https://www.nxp.com/docs/en/reference-manual/CPU16RM.pdf), exhaustive 12-bit status readback over four selected program banks, selected write inputs and masks, PC and register preservation. Interrupt recognition and the post-write interrupt acknowledgement delay described in section 5.9 are outside this model test. Published; execution pending. No new executions counted. Current coverage 823/842 targeted, 583 selected whole CCR, 19 dispatch-only. No core, ROM, calibration, XDF, CI or hardware changes.

### Q02 CCR transfer and logical instructions results (2026-12-05)

Owner Windows PowerShell transcript: all six CCR forms and 74560 synthetic steps PASS; four reported dependency hashes match the pinned Q01 candidate. [Manifest](https://github.com/DDex89/neon-sbec3-firmware/blob/a38cc7f6e990892785f6ba0b5fc9eeea0a5e92d0/docs/en/cpu16-qualification-02-ccr-manifest.json), [matrix](https://github.com/DDex89/neon-sbec3-firmware/blob/a38cc7f6e990892785f6ba0b5fc9eeea0a5e92d0/docs/en/cpu16-qualification-02-ccr-opcodes.csv). Cumulative Q02: 207 new forms, 2833888 steps. Coverage 829/842 targeted, 589/842 selected whole CCR, 13 dispatch-only. No independent or full-suite rerun, interrupt recognition or timing qualification, core or firmware changes, hardware execution or global firmware cases added.

### Q02 ordinary stack data transfers preparation (2026-12-05)

[Runner](https://github.com/DDex89/neon-sbec3-firmware/blob/039d379254b17f80b34937405417afb4f18e64d6/tools/cpu16_stack_data_regression.py), blob `a397b38714d374b019da9c6362e67073b43eae14`. Six remaining PSHA/PULA/PSHB/PULB/PSHM/PULM forms, 40960 planned ordinary synthetic steps. CPU16RM table 5-28 and glossary 6-171–177: exhaustive byte values, all 128 defined seven-bit register masks, four ordinary in-bank stack locations, four initial CCR states and two frame modes. Checks architectural data transfers, SP, selected full CCR and register preservation in bounded synthetic RAM. Reserved mask bit, stack address-limit behavior, hardware prefetch, interrupt recognition and timing excluded. Published; owner execution pending because direct download failed DNS. No new executions counted. Coverage unchanged 829/842 targeted, 589 selected whole CCR, 13 dispatch-only. No core, ROM, calibration, XDF, CI or hardware changes.

### Q02 ordinary stack data transfers results (2026-12-05)

Owner Windows CLI output: all six ordinary stack data forms and 40960 synthetic steps PASS; four reported dependency hashes match the pinned Q01 candidate. [Manifest](https://github.com/DDex89/neon-sbec3-firmware/blob/30975e54d83b4d6adeb4aaf3a271fffe0982f7f6/docs/en/cpu16-qualification-02-stack-manifest.json), [matrix](https://github.com/DDex89/neon-sbec3-firmware/blob/30975e54d83b4d6adeb4aaf3a271fffe0982f7f6/docs/en/cpu16-qualification-02-stack-opcodes.csv). Cumulative Q02: 213 new forms, 2874848 steps. Coverage 835/842 targeted, 595/842 selected whole CCR, seven dispatch-only. Ordinary bounded RAM only; reserved masks, address-limit behavior, prefetch and timing remain outside scope. No independent or full-suite rerun, core or firmware changes, hardware execution or global firmware cases added.

### Q02 final JMP/JSR functional preparation (2026-12-05)

[Runner](https://github.com/DDex89/neon-sbec3-firmware/blob/914be9516f0f803e01b3d107260380b77c57c691/tools/cpu16_jump_call_regression.py), blob `9638148a78dc6f233696c4d0976a633da1ae23ce`. Seven remaining forms verified against the current matrix and non-inventory Q01 suite traces; zero overlap. 1824 planned primary synthetic JMP/JSR steps and 864 supporting normal RTS steps (not additional forms). Ordinary in-range program destinations, selected full CCR, register preservation and normal call/return SP, using only frames generated by normal calls. Reference: existing CPU16RM 4.3.3 and JMP/JSR glossary notes. No address-limit, malformed-frame, hardware or timing qualification. Published; owner execution pending. No new executions counted. Coverage unchanged 835/842 targeted, 595 selected whole CCR, seven dispatch-only. No core, ROM, calibration, XDF, CI or hardware changes.

### Q02 final targeted instruction coverage (2026-12-05)

Owner Windows CLI output: all seven remaining JMP/JSR forms, 1824 primary steps and 864 supporting RTS steps PASS; four reported dependency hashes match pinned Q01. [Manifest](https://github.com/DDex89/neon-sbec3-firmware/blob/43583a4c025f06fa76f6eb8e44ea9ca5b7b20f66/docs/en/cpu16-qualification-02-jump-call-manifest.json), [final matrix](https://github.com/DDex89/neon-sbec3-firmware/blob/43583a4c025f06fa76f6eb8e44ea9ca5b7b20f66/docs/en/cpu16-qualification-02-final-opcodes.csv). Q02 cumulative 220 newly exercised forms, eight reconciled existing forms, 2876672 primary steps plus 864 supporting RTS steps (2877536 total). Targeted observations 842/842; dispatch 842/842; selected whole CCR 602/842; dispatch-only zero. The 100% figure denotes instruction-form coverage, not complete architectural conformance. Remaining selected whole CCR gap 240 forms. Nominal timing, 14 timing-source conflicts, interrupt recognition, RMAC iteration timing and physical qualification remain open. No independent/full-suite rerun, core/firmware changes, hardware execution or global firmware cases added.

### Q03 RMW and unary full CCR preparation (2026-12-05)

Q02 final matrix `1def15215a6a96fb4cffc8245ecadf7c606b195d` has 842 targeted forms, 602 selected full CCR, 240 remaining. Q03 first group: 99 indexed RMW, 22 extended RMW and 20 register unary forms. [Runner](https://github.com/DDex89/neon-sbec3-firmware/blob/923aa414dcb94b6baf718adb0e9bdaffec4af5bb/tools/cpu16_q03_rmw_ccr_regression.py), blob `ea155bd27c77e615354c9cf387cd7ca31f62a3e4`, 36096 planned steps (141 forms x 256 cases). Reuses the prior arithmetic oracle for NZVC and separately compares the entire modeled CCR, including preservation outside NZVC, with eight initial status patterns, 16 selected data values, two CPU frame modes and a fixed ordinary operand fixture for memory forms. This is a model consistency regression, not independent hardware verification. Execution pending; coverage unchanged until PASS. No core, firmware, calibration, XDF, CI or hardware changes.

### Q03 RMW and unary full CCR results (2026-12-05)

Owner Windows CLI output: all 141 ordinary RMW/unary forms and 36096 synthetic steps PASS; six reported dependency hashes match the pinned Q01 candidate. [Manifest](https://github.com/DDex89/neon-sbec3-firmware/blob/b56678e55a8fee28e8fa92152e681eef5945cb78/docs/en/cpu16-qualification-03-rmw-ccr-manifest.json), [matrix](https://github.com/DDex89/neon-sbec3-firmware/blob/b56678e55a8fee28e8fa92152e681eef5945cb78/docs/en/cpu16-qualification-03-rmw-ccr-opcodes.csv). Targeted instruction-form coverage remains 842/842; selected whole modeled CCR comparison expands from 602 to 743/842, leaving 99 forms. No independent rerun, complete architectural conformance, timing, interrupt recognition, hardware execution, core/firmware changes or global firmware cases added.

### Q03 transfer reconciliation and integer CCR preparation (2026-12-05)

[Reconciliation record](https://github.com/DDex89/neon-sbec3-firmware/blob/97af0ade4e76c654615c707b8758cfa2be6fe128/docs/en/cpu16-qualification-03-transfer-reconciliation.json) and [matrix](https://github.com/DDex89/neon-sbec3-firmware/blob/97af0ade4e76c654615c707b8758cfa2be6fe128/docs/en/cpu16-qualification-03-transfer-reconciled-opcodes.csv). Q01's transfer/exchange suite explicitly compared whole modeled CCR on 12 forms (16384 completed steps per form, exit 0). Reused 196608 existing steps; no new execution count. Selected whole CCR coverage now 755/842 (87 remain). [New runner](https://github.com/DDex89/neon-sbec3-firmware/blob/7fbd1e20ee9fc8f253a8a3667408d098e751b061/tools/cpu16_q03_transfer_integer_ccr_regression.py), blob `d35ddcddce8abcefe2525ea7224639eada7f3986`: 22 index/bank transfers, 20 shifts, 4 multiplies and 4 normal division forms, 9472 planned selected synthetic steps using pinned prior oracles. Normal nonexceptional division only; no timing or interrupt recognition, no hardware claim. Published; execution pending. After PASS, selected whole CCR coverage would be 805/842. No core, firmware, calibration, XDF, CI or hardware changes.

### Q03 transfer and integer full CCR results (2026-12-05)

Owner Windows CLI output: all 50 forms and 9472 selected synthetic steps PASS; six reported dependency hashes match pinned Q01. [Manifest](https://github.com/DDex89/neon-sbec3-firmware/blob/332d05a3fb41b5b32a46389c476d8acf87d8708c/docs/en/cpu16-qualification-03-transfer-integer-ccr-manifest.json), [matrix](https://github.com/DDex89/neon-sbec3-firmware/blob/332d05a3fb41b5b32a46389c476d8acf87d8708c/docs/en/cpu16-qualification-03-transfer-integer-ccr-opcodes.csv). Cumulative Q03: 191 newly tested forms, 45568 new steps, 12 reconciled existing forms (196608 existing steps, not recounted). Targeted form coverage 842/842; selected full modeled CCR 805/842, 37 remain. Normal nonexceptional division only in this suite. No independent rerun, full architectural conformance, timing, interrupt recognition, hardware execution, core/firmware changes or global firmware cases added.
