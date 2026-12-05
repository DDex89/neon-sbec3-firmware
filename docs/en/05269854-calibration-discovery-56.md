# CAL-DISCOVERY-56 — nominal Lookup2D instruction-level regression

2026-12-05. Continued CAL51–55 startup callee review. Local Python 3.13.5, four retained CPU16/ISA files verified using git hash-object and compared with current repository tree 21f8d6fd646d44e10c29214ee536275c1404c0ea: all four match the CAL55 pins. GitHub hostname probe still yielded no address. Re-fetched pinned original 131072-byte 05269854 image through the ReCore connector at revision 93e9658ba48077c5a859d703110e9eca15de09ad, returned blob e61e8c99813e95d2cfb4c8327c58bb2922fd01d0. Only the isolated 272-byte routine excerpt transferred locally, SHA-256 ffed57c7c833dcc2f7460d89ed9614486e42effbcc93b0710f1cab2a5273c0c0. No fresh complete local ROM digest. Checked against pinned bank0 source blob a29905d26d99f79d36cf41ae991b0f764dea5b11, lines 18127–18277.

## Nominal interpolation regression

32 deterministic synthetic table fixtures across eight point counts (1,2,3,4,5,8,16,32); constant, ascending, descending and alternating output patterns; strictly increasing input axes. Two ordinary unsigned table formats, all 256 byte inputs, each of CPU and RawFrameCPU. No production calibration values used, no malformed table cases, no ECU I/O. The two classes share an instruction interpreter.

| Measure | CPU | RawFrameCPU | Total |
|---|---:|---:|---:|
| Calls | 16384 | 16384 | 32768 |
| Modeled instructions | 852138 | 852138 | 1704276 |
| Clamped | 6584 | 6584 | 13168 |
| Exact knots | 568 | 568 | 1136 |
| Interior interpolation | 9232 | 9232 | 18464 |

All completed calls agree exactly with the independent integer interpolation oracle in accumulator A. E, Y, Z, K, SP and SK preserved/restored; code and synthetic input tables unchanged. 16384 fixture/input combinations per frame model, not independent CPU implementations or proof of complete instruction semantics. Preliminary exploratory runs excluded from counts.

The initial exploratory probe also assumed that B would duplicate A. This assumption did not hold; A was correct in the explored cases. The final regression deliberately tests A, not B. Source annotation and exact binary instruction/branch correspondence, and the complete output-register and scratch-memory contract, require separate review. Do not infer a core defect or certify B or all memory side effects from this pass.

## Reproducibility

Published tools/stock_05269854_lookup_nominal.py, commit a1c6c8f05f00441b6ec265f35313370c2640650d. Local and remote Git blob 1daf118a05514c0e1344a76277444f8a1ba7d148; SHA-256 3a418abaa1f358fb5d4b67e1fc8430f7096ff4fdcd69eafa2da79b2cde6d6996. py_compile PASS. Tested with verified excerpt input, output log SHA-256 b4cfaa3ae919b6b05e7514c53900d19c33948c23b997590652af3efaa9f7ddd8. Script supports a hash-checked complete original image as input, but full-image input mode was not run here. The execution fixture is sparse and synthetic in either mode; no complete stock startup claim.

## Disposition

RawScaleF4, DelayLoop and Lookup2D now have partial isolated nominal instruction-level evidence among the 12 startup callees. Signed and other table formats, complete side effects, actual startup, stack/IRQ/timing, indirect ownership and physical retention remain open. No modification of core, firmware, ASM, FLASH, calibration values, XDF, generator, CI or hardware. S01 OPEN.
