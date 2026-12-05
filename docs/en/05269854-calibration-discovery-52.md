# CAL-DISCOVERY-52 — computed-write census refinement and local stack model

2026-12-05. Read-only continuation of CAL50–51. Re-fetched exact source pin 6a128c3eb135f90bfbaf6e77cb61612e8c0db0f5, bank0 a29905d26d99f79d36cf41ae991b0f764dea5b11 and bank1 d52ae25c07425b84b3b70d4dba4e6aa60cfc4d26. Executed independent JavaScript lexical grouping and local control-flow/stack-set model on those source texts.

## Refined indirect write census

Reproduced the CAL50 population exactly: 323 X/Y-indexed and 97 computed-Z sites, total 420. Grouped by nearest preceding named non-local source label (lexical section, not a proved runtime owner), instruction mnemonic and width.

| Bank | X/Y | Computed Z | Byte writes | Word writes | Total | Named sections |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 215 | 6 | 174 | 47 | 221 | 31 |
| 1 | 108 | 91 | 159 | 40 | 199 | 67 |
| Total | 323 | 97 | 333 | 87 | 420 | 98 |

All 420 assigned to a named source section. No additional computed destination or runtime owner qualified by this grouping. The CAL51 four scoped destination-range checks are not repeated or counted as new. Global explicit PSHM sites reproduced: 95+82=177; PULM sites 69+70=139. Raw count difference is not evidence of an unbalanced stack because control flow and shared paths matter.

## Local stack-set control-flow model

Used the same twelve source intervals as CAL51. Constructed instruction nodes and local label targets, followed both sides of conditional branches (flag feasibility not assumed), tracked a stack of sorted register-set signatures for explicit PSHM/PULM, and deduplicated states by instruction index plus local frame signatures. Direct calls treated as locally neutral, with each named callee separately checked; return-address frames and interrupt frames not modeled. Repeated abstract states are not instruction execution counts.

| Routine | Abstract states | Return sites | Save sites | Restore sites |
|---|---:|---:|---:|---:|
| KickWatchdogsLong | 13 | 1 | 1 | 1 |
| NvChecksum | 12 | 1 | 0 | 0 |
| QspiCommandInit | 13 | 1 | 1 | 1 |
| QspiDevice2Xfer | 9 | 1 | 1 | 1 |
| EepromReadByte | 18 | 1 | 0 | 0 |
| QspiStartupConfig | 11 | 1 | 0 | 0 |
| ObdReadiness | 60 | 1 | 1 | 1 |
| DelayLoop | 18 | 3 | 1 | 3 |
| RawScaleF4 | 6 | 1 | 0 | 0 |
| QspiWaitIdle | 10 | 1 | 0 | 0 |
| Lookup2D | 128 | 1 | 1 | 1 |
| Sub_0B5B2 | 36 | 1 | 0 | 0 |
| Total | 334 | 14 | 6 | 8 |

12/12 positive local models: zero frame mismatch, nonempty local frame at return, unresolved branch, or fallthrough errors. Maximum local frame count one, NOT maximum hardware stack depth. Eight negative controls independently substituted a no-op for each of the eight reachable restore sites in the in-memory model, one at a time. All 8/8 rejected. No source edit or actual instruction stream modification. Combined 20/20 model checks, not native CPU16 executions.

## Limits and next work

Local register-set consistency does not prove CPU16 push/pull encoding, byte order, register values, physical SP bounds, call/return frames, exceptional entry or IRQ nesting. Branch model overapproximates local paths, not actual reachability. No native CPU16, new ROM fetch, generation, DNS check, hardware, or TunerPro test. Next priority: native read-only execution of scoped startup callees in a suitable validated CPU16 environment, stack boundary observations and indirect destination qualification. No ASM, FLASH, calibration values, XDF, generator, CI or hardware changes. S01 OPEN.
