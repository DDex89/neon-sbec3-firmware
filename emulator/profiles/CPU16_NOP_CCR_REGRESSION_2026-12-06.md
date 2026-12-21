# CPU16 ordinary NOP CCR regression — 2026-12-06

Status: PREPARED / execution pending. [Pinned runner](https://github.com/DDex89/ECU-Test-Bench/blob/6ac9b025374c2d06ef65b43ef12110e03cc93540/tools/cpu16_nop_ccr_regression.py), Git blob bc2c36cc1b9005dcdb29c03ae1d3c84eb57ce395.

## Scope

One ordinary NOP form. 4096 upper CCR patterns in each shared-interpreter CPU and RawFrameCPU mode, with the entry bank selected deterministically from the input pattern; 8192 planned executions. No cross-bank transitions. Assert complete modeled CCR equality, preservation of selected data/index/DSP registers, ordinary next PC, no data accesses and preservation of instruction bytes. The runner verifies its four input Git blob hashes before importing the candidate. No ROM, peripheral, exception, interrupt or timing tests. This is not independent hardware conformance.

## Evidence and counting

[Q01 manifest](https://github.com/DDex89/neon-sbec3-firmware/blob/aa1984f1721dd60c5e3ed302baf710b3c7124658/docs/en/cpu16-qualification-01-manifest.json); [Q03 matrix](https://github.com/DDex89/neon-sbec3-firmware/blob/136d0ecc936036a99c825054f12b746162805665/docs/en/cpu16-qualification-03-transfer-integer-ccr-opcodes.csv); [prior DAA/NOP reconciliation](https://github.com/DDex89/ECU-Test-Bench/blob/5fba6e42c80004d0c2e35f57c29a4455d76655b6/profiles/CPU16_DAA_NOP_CCR_REFERENCE_2026-12-06.md).

The pinned core's ordinary NOP handler is a no-op after normal next-PC update. Static inspection is not a new dynamic PASS. No executions credited and authoritative 805/842 whole-modeled-CCR matrix unchanged; prior 24 reconciliation candidates and separate DAA defined-field candidate remain distinct. Run with Python -B from the pinned candidate source directory (or pass --source). Capture input hashes, output and exit code. No firmware, core, calibration, CI or hardware changes.

## Owner execution and newline reconciliation

Owner Windows CLI, 2026-12-06: CPU NOP 4096 PASS, RawFrameCPU NOP 4096 PASS, total 8192, exit 0. Reported core pins: cpu16sim.py f5c4cfb51094d65720a95ce361888025dac3b65c; cpu16frames.py eb61ab99665496de6c06d94efd42b32c1cb49e58; cpu16.py 9da4a5068bda97cd35f7b0f7556c166edeee2085; cpu16_isa.json 63f0b9ba88564ec65ea8768e58d8545180a14047. All match runner pins. Reported runner raw Git blob 72cf9852a9720fe505fb343cd4399a4c1e1995d9 equals independently calculated Git blob SHA-1 of the published runner after LF-to-CRLF conversion (published LF blob bc2c36cc1b9005dcdb29c03ae1d3c84eb57ce395). Both calculated hashes match their respective records; no semantic difference is indicated. Owner-executed PASS; no independent execution by this agent. One new selected whole-modeled-CCR form and 8192 new test executions relative to Q03 matrix; no new firmware cases. Canonical matrix not modified here. Previous preparation status superseded by this result. Prior 24 reconciliation candidates and separate DAA defined-field candidate remain pending matrix integration. With NOP alone 806/842; with all candidates 830/842 whole modeled CCR plus DAA separately (831/842 selected defined-field scope). No timing/hardware claim.
