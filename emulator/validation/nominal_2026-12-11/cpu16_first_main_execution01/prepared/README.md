# CPU16-G05-FIRST-MAIN-EXECUTION-01-20261211

Status: ADAPTER UNIT PASS / NATIVE PENDING. Pinned historical functional core unchanged. No stock image, MMIO, physical outputs, peripherals or timing. New native executions: 0. Unit tests exercise an interface double, not CPU16. Three prior archives verified by SHA-256 and ZIP CRC, five copied dependencies by byte parity. No prior native rerun performed here.

CPU-only fixture: reuse four synthetic reset-handler fixtures, then four bounded iterations of LDD EXT / ADDD IMM16 / STD EXT / BRA REL8 over a synthetic RAM word. Admission uses explicitly empty peripheral requirements; no peripheral readiness inferred. Each step checks PC, D, CCR, access sets, all memory, preserved registers and retirement count. Model accesses are not bus cycles. Known-mask reasoning is scoped to the previously checked startup sequence. Unspecified POR inputs are concrete fixture choices only.

32 planned scenarios = 2 core classes × 4 address fixtures × 2 reset types × 2 CCR representatives. Four iterations each, four instructions per iteration = 128 loops / 512 main instructions. 192 setup instructions counted separately (not new ISA coverage, not added to prior nominal totals). No repository changes.

Run from WSL in extracted directory: `bash run_wsl.sh` or `bash run_wsl.sh /path/to/firmware`. Launcher verifies SHA256SUMS and uses exact pinned Git objects. Result archive, log and exit code appear on Windows Desktop. Send result archive for review. Native acceptance remains pending. Subsequent block: separate synthetic peripheral lifecycle contract.
