# CAL-DISCOVERY-55 — isolated nominal DelayLoop instruction execution

2026-12-05. Continued CAL51–54 startup callee qualification. Retained local CPU16 files from CAL54 independently checked with git hash-object: cpu16.py 9da4a5068bda97cd35f7b0f7556c166edeee2085, cpu16sim.py 6d3b53e241085d4f686af59a06cb5a3c05315d37, cpu16frames.py 2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7, cpu16_isa.json 7cc7427ae08bd042e4ec007aab8f3458257d5742. All match prior CAL54 pins. Local GitHub hostname lookup returned no address. The two checked archives do not contain a complete original 05269854 image. Original ROM was fetched through connector from ReCore revision 93e9658ba48077c5a859d703110e9eca15de09ad, decoded length 131072, blob e61e8c99813e95d2cfb4c8327c58bb2922fd01d0; only the DelayLoop excerpt was transferred into the local sparse fixture, no fresh complete ROM SHA-256. Reviewed source pin 6a128c3eb135f90bfbaf6e77cb61612e8c0db0f5 bank0 blob a29905d26d99f79d36cf41ae991b0f764dea5b11, DelayLoop source lines 18604–18625. Excerpt SHA-256 3dcd89bfb924ff088bb3bb433f44a3c4c14720bc6fde1f4fa5529297d434ad1a.

## Native Python interpreter execution

Executed the two supported ordinary loop paths with 513 nominal delay inputs (512 and below through the supported ordinary interval, plus five larger inputs) crossed with five initial D values in both CPU and RawFrameCPU. These are two frame models sharing the same instruction interpreter, not independent CPU implementations.

| Measure | CPU | RawFrameCPU | Total |
|---|---:|---:|---:|
| Calls | 2565 | 2565 | 5130 |
| Modeled instructions | 1521910 | 1521910 | 3043820 |
| Odd remainder path | 1270 | 1270 | 2540 |
| Even remainder path | 1295 | 1295 | 2590 |

All assertions passed: D, index registers, K, SP and SK restored or preserved as expected; E terminal value zero; executed instruction count matches independent closed-form loop count. Per-call instruction count 9–20000, not E-cycles. 2565 distinct input combinations, 5130 calls across the two modes. This is isolated nominal arithmetic and return behavior, not actual startup execution or a full write-set audit.

Portable test tools/stock_05269854_delay_nominal.py published at commit 15c6913ffbfa24eeee4b40cf3f7a9eac70b69251. Exact local and re-fetched Git blob 854b3cbd38e63eafbebde237f36f5fc85f90b9b2; script SHA-256 b3f627d84a5e16da0a177b2f064b67ebb50594b9e25b5718c65d56739e50c7c7. py_compile PASS. Execute with python tools/stock_05269854_delay_nominal.py. Portable rerun output byte-identical to initial local output; log SHA-256 c46a91e13b76876da093c8d7af218ff2dbd0e602a1bc42a755013dd2ca36f28c. Repeat executions are not new unique tests and not added to the headline count.

## Remaining qualification

The short-delay ASLM branch is not covered (ASLM is unsupported in the current interpreter per CAL54). Of the 12 CAL51 startup callees, RawScaleF4 (CAL53) and DelayLoop (CAL55) have partial isolated nominal instruction-level evidence; neither this nor CAL52 proves complete startup. The other ten callees have not newly been executed in this stage. Full ROM local reconstruction, actual startup sequence, physical SP bounds, timing, interrupt behavior, indirect ownership and retention remain open. No hardware, CI, firmware, core, ASM, FLASH, XDF or calibration changes. S01 OPEN.
