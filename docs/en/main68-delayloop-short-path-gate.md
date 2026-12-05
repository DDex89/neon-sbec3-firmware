# MAIN-68 — short DelayLoop path qualification gate

2026-12-05. Missing-only gate MAIN-62 applied. Recent stock, bench, FCC, ReCore and DinoFuel commit summaries and current central register reviewed. Existing CAL55 and MAIN67 ordinary-delay matrices were not repeated. S02 clock verification and CPU16 CLOSURE-03/05 synthetic instruction tests remain independently owned.

## Actual local evidence

Python 3.13.5, retained 131072-byte original 05269854 image: SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38. The 42-byte DelayLoop fragment SHA-256 is 3dcd89bfb924ff088bb3bb433f44a3c4c14720bc6fde1f4fa5529297d434ad1a, matching the CAL55/MAIN67 pin. Local Git blob identities checked by git hash-object: CPU16 core 6d3b53e241085d4f686af59a06cb5a3c05315d37, decoder 9da4a5068bda97cd35f7b0f7556c166edeee2085, frames 2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7, ISA 7cc7427ae08bd042e4ec007aab8f3458257d5742.

Executed only the previously excluded short-input domain E=0..4, initial D=0x1234, on the unmodified baseline CPU and RawFrameCPU. All 10 attempts reached ASLM and stopped on its existing NotImplementedError. Zero completed calls. This confirms nominal branch reachability under these isolated fixtures and a limitation of the baseline model, not a stock firmware failure. No unsupported instruction was bypassed. Do not add stopped attempts to the successful MAIN execution aggregate. No additional ordinary-delay fixtures were executed.

Remote CLOSURE-05 core at d1cfc81fa772ac7c6248b5e203149f6039c14617 has blob 977d31657202d6f74bb3558934840b47d6336d89 and an ASLM implementation. CLOSURE-03 documents the already-executed standalone DSP tests and model-policy ambiguities; no duplicate synthetic DSP regression is needed. Exact candidate working copy not locally available in this pass. Local getent hosts github.com returned exit 2. Connector remote read succeeded. No candidate execution or complete short-path qualification claimed.

## Remaining nominal qualification

Reuse the existing standalone instruction evidence. Once the exact published candidate checkout is available, verify its four component blob identities and full original ROM digest, then test only E=0..4 with the ordinary selected entry-state contract. Record normal return and independently established nominal arithmetic observations under the documented candidate policy; retain any hardware/CCR uncertainty separately. Do not modify Stock, force exceptional states or repeat the long-delay matrix.

Reported earlier MAIN completed-execution aggregate remains 1,149,770; not independently rerun. Short branch BLOCKED_LOCAL_CANDIDATE, Family G and physical duration open. Lookup2D deferred. No changes to firmware, ASM, FLASH, calibration, XDF, emulator, CI or hardware. B03/B04/S01 OPEN.
