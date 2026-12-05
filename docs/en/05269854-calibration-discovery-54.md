# CAL-DISCOVERY-54 — restored CPU16 synthetic regression and exhaustive byte ALU

2026-12-05. Retained CAL53 extracted CPU16/ISA files available locally; verified exact Git blob identities again: cpu16.py 9da4a5068bda97cd35f7b0f7556c166edeee2085, cpu16_isa.json 7cc7427ae08bd042e4ec007aab8f3458257d5742, cpu16frames.py 2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7, cpu16sim.py 6d3b53e241085d4f686af59a06cb5a3c05315d37. Python 3.13.5. DNS probe returned no GitHub address. Three existing synthetic regression scripts fetched through GitHub and reproduced locally with exact blob hashes.

| Existing regression | Blob | Executions |
|---|---|---:|
| cpu16_alu_regression.py | bc778d3222e36b8ef35215fb91e67a2cd4c3748b | 531548 |
| cpu16_shift_mul_regression.py | a6db53a79f737e26e5eb378bd44972cc30a7b298 | 151168 |
| cpu16_memory_regression.py | 7f079fa8199903f355c207a448244f459d8318fe | 46836 |

All three exited zero; 729552 rerun executions, not new unique coverage. ALU: 17 mnemonics. Shift/multiply/divide suite reports ASLM/ASRM unsupported, not implemented or qualified. Load/store: 117 forms, 14 mnemonics, ordinary synthetic memory only. Checked results, selected flags, instruction advancement, read/write accounting, neighboring bytes within that suite's fixtures. No timing or hardware claim.

## New exhaustive byte ALU suite

Published tools/cpu16_alu8_exhaustive.py at commit 8aa83904e7c33205ffff260bc90a72d58699a8f6. Exact local and re-fetched remote blob 77ae203382105dd2bac3e00019116bc46b4c4065; local SHA-256 d799876b69a3d88645b0d06fa982f794c8c56c2cfe9086c921ffd90cd1c6b85f.

Uses the existing ALU regression's arithmetic oracle, independent of the interpreter, not a new independent oracle. Completes full byte operand-pair x both carry inputs x both frame classes coverage for 16 remaining immediate ALU mnemonics, omitting ADDA and SUBA already exhaustive in the earlier suite. Checks result, N/Z/V/C, preservation of the other accumulator, PC advance, and no data-memory reads or writes. Final full run 4194304 executions, 16/16 mnemonics PASS. Initial run stopped after 13 passing mnemonic groups because of incorrect ORB spelling in new test code; corrected to ORAB and reran the entire suite. No CPU16 core defect inferred from this fixture error. Preliminary run excluded from totals. Together with ADDA/SUBA in the original suite: 18 byte immediate mnemonics, 4718592 exhaustive executions. Of the new suite's executions, 3388 operand/mode combinations overlap the original ALU sample sets; no claim of novelty across all historic audits. CPU and RawFrameCPU share an interpreter, not independent emulators.

Final successful runs total 4923856 executions (729552 existing regression reruns plus 4194304 extended regression). All synthetic; no ROM or physical device. Log SHA-256:
- alu.log 0e220e11b4147696275a1d3bf2dc36ede1180bc8a9cf68aa1e3e9508d89bb1f2
- shift.log 6930b722991c43bf71c5fca95f7b104f0d36b527c273743b107fee3a100efc36
- memory.log 038508c3a5aa4904429ea99002d892eae3be0aec85515f64a047c717f7618caf
- alu8.log afe2ca3b84c02529c160a7a4c6b2e4eb4d19a9f8f05042a66eb4841ef80d64a4

## Disposition

CPU16 arithmetic and ordinary synthetic load/store confidence improved. Does not complete actual stock startup, indirect RAM ownership, hardware stack/IRQ, physical retention, full instruction coverage, or timing qualification. No new stock ROM execution during CAL54. No changes to core, firmware, ASM, FLASH, calibration values, XDF, generators, CI or hardware. S01 OPEN.
