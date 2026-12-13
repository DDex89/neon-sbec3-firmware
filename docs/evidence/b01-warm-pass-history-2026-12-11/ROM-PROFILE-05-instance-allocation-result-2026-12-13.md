# ROM-PROFILE-05 — owner CPU instance allocation result, 2026-12-13

Inspection owner HEAD 21a6f0acb544a9d089a3f09151229b6dab2ebdb4. Owner archive GROUP03_INSTANCE_ISOLATION_20261213_085925_600.zip, 5146 bytes, SHA-256 f9f4279885a99932cf2f3a832118c51fe3055dd21868bfe035259b4502f7382f, Git blob 3c6893e04b7d80631c1b5d36129a7cd5e390c67f. Original published byte-exact in originals/ alongside this report. Local archive CRC 5/5 and all four declared member SHA-256 values PASS. Local runner AST parses; runner blob 368dd6b9a8ed4e256b5d724d93900efd01b7358d equals published runner at edfdd6d1514369536ce9333d7c82985f5d81f7d3. Result JSON exactly matches structured full.log content; launcher status/exit/counts agree. First two runner acquisition attempts failed DNS, third succeeded, model pin acquired on first attempt. No test failure inferred from acquisition retries.

Owner environment Python 3.14.4, WSL2 Linux 6.18.58.1. Pinned model 804af3afbc053940aba680dd3c234df2c558ce55. Independent remote raw byte SHA-256 recomputation (standard abc self-test) confirms all four reported dependency hashes and Git blobs, 4/4: cpu16.py, cpu16_isa.json, cpu16frames.py, cpu16sim.py.

| Model pair | Owner reported | Reviewed JSON fields |
|---|---:|---:|
| CPU/CPU |16/16 PASS|16/16|
| CPU/RawFrameCPU |16/16 PASS|16/16|
| RawFrameCPU/CPU |16/16 PASS|16/16|
| RawFrameCPU/RawFrameCPU |16/16 PASS|16/16|

All four ordered combinations contain exactly sixteen named predicates; all true. Worker exit 0, no stderr, zero CPU steps reported. Constructor allocation, memory and access-set object separation, input copy, selected registers, bidirectional host-array probes and fresh allocation checked. Owner tests use synthetic 64-byte patterns; no real ROM loading, no instruction execution. Reviewer checked primary artifacts and source identities, did not rerun model.

Disposition: selected actual CPU constructor isolation subgate CLOSED / OWNER HOST PASS. Prior harness synthetic 64/64 and metadata 33/33 are separate checks, not new CPU coverage. Full peripheral isolation, retained EEPROM/snapshot lifecycle, integration with automatic runtime profile selection and 15C05 ordinary-input qualification remain OPEN. No claims of hardware or physical persistence. Existing ledger 417 historical (148+269), registered directed B01 15238, series 15 156; eight 15C04 consistency suffixes pending Group 01. No added execution credit. No common registry, main, core, firmware, calibration or other group changes.
