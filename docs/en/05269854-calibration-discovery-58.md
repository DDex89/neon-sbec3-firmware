# CAL-DISCOVERY-58 — manual-derived transfer/exchange regression and annotation discrepancy

2026-12-05. Continued CAL57. Local Python 3.13.5; retained CPU16/ISA Git blobs verified: cpu16.py 9da4a5068bda97cd35f7b0f7556c166edeee2085, cpu16sim.py 6d3b53e241085d4f686af59a06cb5a3c05315d37, cpu16frames.py 2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7, cpu16_isa.json 7cc7427ae08bd042e4ec007aab8f3458257d5742. Retained CAL56 routine excerpt SHA-256 ffed57c7c833dcc2f7460d89ed9614486e42effbcc93b0710f1cab2a5273c0c0. No fresh complete ROM hash. Local GitHub hostname lookup returned no address.

## Manufacturer reference and new synthetic regression

Compared explicit encodings and instruction behavior with Freescale AN1283/D, Table 9 sheets 14–15 (printed pages 50–51): https://www.nxp.com/docs/en/application-note/AN1283.pdf#page=50 . Visually checked the manufacturer table. The 12 transfer/exchange encodings below match the decoder. Transfer result updates N/Z, clears V and preserves other checked flags; exchanges preserve CCR.

| Group | Executions | Result |
|---|---:|---|
| TAB, TBA, TDE, TED | 65536 | PASS |
| XGAB, XGDE | 32768 | PASS |
| XGDX, XGDY, XGDZ | 49152 | PASS |
| XGEX, XGEY, XGEZ | 49152 | PASS |
| Total | 196608 | PASS |

Each instruction: 16 source x 16 destination values x 32 initial H/N/Z/V/C combinations x two frame classes, 16384 executions. Assertions cover manual-derived decoding, destination/source register semantics, other general registers, CCR, K, SP, SK, PC advance, and no data reads/writes. No ECU ROM or peripheral state in this regression. 98304 distinct instruction/operand/flag tuples tested in each class; shared instruction interpreter, not independent CPU implementations. Sampled register values, not exhaustive 16-bit operand domains. No claim about E-cycles or unsupported instructions.

Published tools/cpu16_transfer_exchange_regression.py, commit 995d6c4e3c566b1d6bc60a1f55fbf03187fcbe3a. Local and re-fetched remote blob 3b39b5a4d2181f76ea84376f07f2205868f32adf; local script SHA-256 fdfae14781de8ca0acb9b07ab451dc99c4a8208f10e7144b9f7ac1a39385ad38; output SHA-256 a7012c8957b74098878ae38a7c3eb6911c59e7e05c27829ae264d992b26f24c7. Native local run and py_compile PASS. Run python tools/cpu16_transfer_exchange_regression.py.

## Independent archived-source check

Extracted bank0.asm directly from the user's previously supplied neon-sbec3-firmware-main.zip without modifying it; Git blob a29905d26d99f79d36cf41ae991b0f764dea5b11 matches CAL57 pinned source. Thus the observed discrepancy is also present in the archived exact source, not a connector line-range artifact. Repeated local alignment against the retained original excerpt: 128 annotated mnemonics, 125 decoded instructions, 124 matched, one four-to-one replacement region, 272/272 decoded bytes, all decoded static targets valid. The manufacturer's encoding and new independent transfer/exchange checks support the decoder's interpretation for the tested instructions. This establishes that the source listing cannot be treated as byte-exact for this region. It does not establish the history of the discrepancy, full semantic equivalence, or correct behavior of the unqualified formats. No source correction or new stock-routine execution this pass.

## Disposition

New synthetic CPU16 regression complete and reproducible. CAL57 nominal A output evidence retained; B contract remains format-dependent/unqualified outside tested population. Other formats, complete startup, dynamic ownership, IRQ, physical retention and timing remain open. Three of 12 startup callees have partial isolated nominal evidence. No core, firmware, ASM, FLASH, calibration values, XDF, generator, CI or hardware changes. S01 OPEN.
