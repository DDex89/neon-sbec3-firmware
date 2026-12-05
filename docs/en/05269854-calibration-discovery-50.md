# CAL-DISCOVERY-50 — explicit write inventory and first-use boundary

2026-12-05. Read-only continuation of CAL48–49. Exact source pin 6a128c3eb135f90bfbaf6e77cb61612e8c0db0f5. Fetched bank0 a29905d26d99f79d36cf41ae991b0f764dea5b11, bank1 d52ae25c07425b84b3b70d4dba4e6aa60cfc4d26, equates e510d3e87bda0bd149d810dd883fd147888086f1. No fresh ROM fetch or native execution this pass.

## Write-site census

Executed two independent JavaScript lexical passes: parse 119 numeric EQU definitions; strip source comments; classify explicit memory-write instructions using a mnemonic/operand-width dictionary; resolve literal and named fixed Z-relative offsets and compare byte spans with the CAL48 candidate adaptation region. Second pass classified operand forms separately and enumerated mnemonic counts. Results:

| Class | Bank0 | Bank1 | Total |
|---|---:|---:|---:|
| Fixed Z-relative explicit write | 2178 | 2903 | 5081 |
| X/Y-indexed explicit write | 215 | 108 | 323 |
| Computed E,Z explicit write | 6 | 91 | 97 |
| Total explicit writes in scanned set | 2399 | 3102 | 5501 |
| Fixed Z-relative overlap with candidate arrays | 0 | 0 | 0 |
| Unclassified operand forms within scanned set | 0 | 0 | 0 |
| PSHM sites (separate, not counted above) | 95 | 82 | 177 |

This is a lexical site inventory, not executed write transactions or proof of unique physical destinations. Fixed-Z comparisons assume the established ordinary Z base context; exceptional register contexts, implicit stack writes, peripherals, interrupts and unknown instruction semantics are not fully qualified. The 420 computed write sites are a global review population, not 420 demonstrated conflicting owners. No inferred safety of reusing the region.

## First-use boundary

In bank0 source interval 15928–16530, the selected startup section through the conditional initialization caller, 27 explicit subroutine call sites reference 12 distinct callees; one non-Z explicit write site is the previously reviewed broad clear loop. These are lexical counts, not actual executed paths. A transitive call/side-effect and interrupt review is still needed before proving first-use correctness. CAL48 checksum coverage and clear-range conclusions remain unchanged.

## Disposition

Expanded fixed-address write census complete for this scoped mnemonic set and source pin. Computed writes, register contexts, transitive startup effects, implicit stack effects and actual retention remain OPEN. No new CPU16 execution, hardware/TunerPro tests, native generation or ROM digest. No source, ASM, FLASH, calibration values, XDF, generator, CI or hardware modifications. S01 OPEN.
