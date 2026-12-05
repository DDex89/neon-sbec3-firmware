# MAIN-67 — DelayLoop variant evidence and missing-only nominal execution

2026-12-05. Reuse gate MAIN-62 applied. Stock reference index and DelayLoop commit search reviewed before test; CAL55 previously tested the 05269854 nominal ordinary paths, excluding the short ASLM path. CAL76, published during this pass, adds existing composed startup evidence for two other helpers and is complementary; no repeat of its work.

## Actual local archive and binary evidence

Python CLI read the retained owner-supplied archives and ROM files. All 12 complete ROM SHA-256 values matched the manifest; the previously documented duplicate 05293013AC halves matched before canonicalization. The complete original 05269854 digest is aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38. Its 42-byte DelayLoop fragment matches the exact published CAL55 fixture byte for byte; SHA-256 3dcd89bfb924ff088bb3bb433f44a3c4c14720bc6fde1f4fa5529297d434ad1a. This is independent corroboration of that specific historical fragment, not of disputed Lookup2D.

Seven 128-KB images (04887050/51, 05269854, 05293013AC/14AC, 05007038, 05293148AA) match the 42-byte reference. Four 256-KB images (05269833AH/AI, 05269834AJ, 05293190AC) have a distinct 68-byte implementation, SHA-256 24e5af32f7455792eb759803306454620fb7ddfa2591f099867475ffffca43c5 in each. Boundaries taken from archived routine and next-section headers. Sibling-label projections used for 04887051, 05293014AC and 05269834AJ; independent full-image identities and compared routine bytes match. Family G lacks a separate DelayLoop label in reviewed archived source; no claim of absence in binary. Byte identity supports selected routine reuse, not full caller, calibration or timing equivalence.

## Actual new nominal execution

The four archived CPU16 component blob IDs match prior baseline pins (cpu16.py 9da4a5068bda97cd35f7b0f7556c166edeee2085; cpu16sim.py 6d3b53e241085d4f686af59a06cb5a3c05315d37; cpu16frames.py 2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7; cpu16_isa.json 7cc7427ae08bd042e4ec007aab8f3458257d5742). Used one representative original 05269833AH only, not redundant runs on all four matching routine bodies. E inputs 0..512, five D patterns (0, 1, 0x1234, 0x8000, 65535), both shared-interpreter frame modes. The first exploratory run stopped at E=6 due to an erroneous instruction-count expectation (21 expected, 22 observed). Independent byte decode and subsequent automatic source-text count both confirm five NOP instructions in the relevant loop segment. The initial manual count of four was mistaken; there is no established source/ROM discrepancy. Corrected oracle for r=E-4: 7 instructions for r<=0; 12+9*floor(r/2) for positive odd r; 13+9*floor(r/2) for positive even r. Checked exact instruction count, D, X/Y/Z, K, SP/SK preservation and terminal E (16-bit subtraction result for short input, zero for ordinary inputs). This is isolated nominal routine arithmetic; no interrupt, caller timing, hardware, physical cycle or memory-ownership claim.

| Frame mode | Completed calls | Modeled instructions | Short / odd / even |
|---|---:|---:|---|
| CPU | 2565 | 2935145 | 25 / 1270 / 1270 |
| RawFrameCPU | 2565 | 2935145 | 25 / 1270 / 1270 |
| Total | 5130 | 5870290 | 50 / 2540 / 2540 |

All final assertions passed. Instruction count range 7..2299. Exploratory aborted execution not added to completed counts. Test executed using inline Python CLI; no portable runner or local stdout digest published in this pass. These are new representative-variant fixture executions, not globally unique firmware coverage. Prior reported MAIN completed execution aggregate 1144640 plus 5130 = 1149770; earlier totals not independently rerun here.

## Disposition

Reuse CAL55 ordinary 128-KB evidence and MAIN67 256-KB representative evidence, with distinct caller and physical time qualifications. The 128-KB short ASLM path remains outside CAL55; Family G remains unqualified. CAL76's two additional composed startup observations are independently owned. Lookup2D remains deferred/provenance-blocked; physical work TODO; Windows/TunerPro DEFERRED_POST_S01. No firmware, ASM, FLASH, calibration, XDF, core, CI or hardware changes. B03/B04/S01 OPEN.
