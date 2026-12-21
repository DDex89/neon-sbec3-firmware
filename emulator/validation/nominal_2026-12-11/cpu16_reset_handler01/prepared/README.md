# CPU16-G05-RESET-HANDLER-01-20261211

Status: ADAPTER UNIT PASS / NATIVE PENDING. The four pinned core blobs in firmware `afa7bdb4043e2b3341a329a5c1bcca48dba3304e` are the qualified Q01 core. The two reset modules are unchanged from the verified owner native receipt `cpu16_reset_ingress_20261211_095331.zip` (SHA256 `5bd4fd0da65e6cfc4cdbede5a50e2298ca47b6d0aacbdb927b2acc6f251bfddf`). 128 prior cases reused as prerequisite, not rerun or credited as new executions.

## Scope and native gate

Four synthetic layouts, two core classes (CPU/RawFrameCPU), POR/warm, two concrete CCR representatives. BKPT=(1,1) only; no debug lifecycle claim. Each vector is eight bytes, code six instructions: LDD IMM16, STD EXT, LDE IMM16, LDX IMM16, LDS IMM16, JMP EXT20. The final marker contains NOP but is never executed. A bounded loop calls step(), never call(). Each successful step checks opcode, next PC, concrete CCR, selected registers, exact read/write sets and full memory, including stack guard bytes. 32 scenarios, 192 expected instruction retirements, 16 scenarios cross a 64 KiB program bank. No new ISA forms. No ROM or physical reset, no peripherals, no automatic IRQ, no hardware timing, no propagation of unknown CCR bits after entry. Explicit SP write by LDS is not a return frame. Flat memory is a test fixture; no physical RAM retention claim. Main is a synthetic marker, not any B01–B04 firmware entry.

## Owner run

Extract the archive and run `bash run_wsl.sh` in WSL. Optional first argument: explicit firmware Git repository. The script searches earlier clean copies and otherwise clones the qualified branch. It verifies package hashes, extracts pinned Git objects without checkout, records the native JSON, logs and exit code, and creates a timestamped result ZIP on the Windows desktop even on failure. Send this ZIP for review. A successful run is required before claiming native coverage.

## Review

Local tests: 14/14 after correcting a transient-memory-write detection gap. First failing unit run retained in validation.log. The double does not qualify instruction semantics. No CPU16 instructions executed locally. GitHub connector verified branch/ISA/core source; local git DNS fails. No repository edits, no branch or CI modifications. Separate staging directory only. Next: review native results, then establish common reset-handler/first-Main interface with groups 03–04; those groups own firmware fixtures.
