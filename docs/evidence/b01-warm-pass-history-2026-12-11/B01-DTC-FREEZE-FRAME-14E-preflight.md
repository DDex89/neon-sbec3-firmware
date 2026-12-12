# B01-DTC-FREEZE-FRAME-14E — selection and clear contract

Status: STATIC PASS for primary-family source control flow and descriptor layout; NATIVE READY, not executed or compiled in this turn. Independent history increment zero. B01 148 + B02 269 = 417 per existing intake records. Existing directed 13A count remains 6548 executions / 6468 distinct ROM-input states.

## Source inspection performed

Read pinned src/04887050/bank1.asm and src/05293013AC/bank1.asm from Stock commit 804af3afbc053940aba680dd3c234df2c558ce55. Examined FreezeFrameSelect and all three call sites in each primary (ObdFaultProcess, ObdResetInit, ObdFaultAging). Extracted the contiguous source dc.b block immediately before ObdMonitorMain, anchored by its labeled entry, retaining 342 bytes for A (1F000..1F155) and 360 bytes for B (1F006..1F16D). Independently decoded 13 twenty-byte monitor descriptors for each family, their +6 pointer words and the selected indirect reference lists. Checked CPU16 call/reset and memory-read interface in pinned tools/cpu16sim.py. Sibling ROM descriptor identity remains a runtime guard; no independent sibling binary inspection performed in this turn.

## Source-derived contract

A Select 1F240 calls Clear 1F42E only if the byte at the resolved bank-zero reference equals FreezeFrame01. The two special descriptors X=F08C/F0F0 use a single bank-one indirection before the comparison. Other eleven descriptors take their +6 word as the bank-zero reference. A does not iterate the special lists. Some references are outside the ordinary fault row table; preserve literal ROM byte semantics instead of assigning an unverified P-code.

B Select 1F25E calls Clear 1F4A8 unconditionally for nine direct descriptor values (the LDAA before the call does not control a conditional branch). Four special values scan a zero-terminated bank-one word list, reading the referenced bank-zero byte and clearing only on a match. No match returns without clearing.

| Family | Descriptor X | List address | Number of checked references |
|---|---|---|---:|
| A | F08C | F134 | 1 |
| A | F0F0 | F13C | 1 |
| B | F056 | F156 | 2 |
| B | F07E | F15C | 3 |
| B | F092 | F13A | 4 |
| B | F0F6 | F144 | 8 |

Clear is separate from metadata; both primary routines explicitly clear 14 payload bytes. Natural selection eligibility is controlled by calling routines and is not established by a directed synthetic call.

## Prepared directed matrix

Runner tools/qualification/run_b01_dtc_freeze_frame_14e.py, publication 7a8d073f03742ee2f2d2e3761f14be076b0188f3, Git blob 8e8046e827a3ccc5d66d4bd37154eec154e13bc2. Re-read the published tree and runner identity. Test all 13 descriptor values per ROM: match/miss for each direct or single-reference path, every list position plus a missing ID for each B special path. The row-byte values are read from exact input ROM at run time, with explicit distinct-ID and pointer/terminator guards. No ROM patching.

| ROM | Clear expected | Preserve expected | Planned |
|---|---:|---:|---:|
| 04887050 | 13 | 13 | 26 |
| 04887051 | 13 | 13 | 26 |
| 05293013AC | 35 | 4 | 39 |
| 05293014AC | 35 | 4 | 39 |
| Total | 96 | 34 | 130 |

The checks include full payload, actual Clear entry count, ROM data-read order, exact set of payload write offsets, separate metadata, restored D/X/Y/E/K and stack, synthetic sentinel return, and bounded stack/payload write scope. All expected counts are planned, not native results. Synthetic tests do not represent arbitrary on-vehicle use or natural call eligibility.

## Package state

14A and 14B already registered; 14C, 14D, 14E prepared for common package. Combined new directed plan 992 + 130 = 1122 cases, separate from 14C's four observational histories. Next: offline OBD payload presentation (14F), then one common launch command. No native rerun, no direct archive reinspection in this turn, no firmware, calibration or emulator changes. 
