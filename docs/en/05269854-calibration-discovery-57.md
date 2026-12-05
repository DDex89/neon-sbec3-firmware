# CAL-DISCOVERY-57 — nominal Lookup2D output contract and annotation reconciliation

2026-12-05. Continued CAL56. Local retained four CPU16/ISA file Git hashes rechecked: cpu16.py 9da4a5068bda97cd35f7b0f7556c166edeee2085, cpu16sim.py 6d3b53e241085d4f686af59a06cb5a3c05315d37, cpu16frames.py 2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7, cpu16_isa.json 7cc7427ae08bd042e4ec007aab8f3458257d5742. Retained nominal runner blob 1daf118a05514c0e1344a76277444f8a1ba7d148 and retained excerpt SHA-256 ffed57c7c833dcc2f7460d89ed9614486e42effbcc93b0710f1cab2a5273c0c0 confirmed locally.

## Annotation comparison

Re-read pinned bank0 source at revision 6a128c3eb135f90bfbaf6e77cb61612e8c0db0f5, blob a29905d26d99f79d36cf41ae991b0f764dea5b11, lines 18127–18277. Lexical mnemonic count 128. Independently decoded the retained 272-byte routine excerpt using the existing CPU16 ISA table: 125 instructions, complete byte coverage, 34/34 decoded static targets on instruction boundaries inside the excerpt. Sequence alignment yielded 124 identical mnemonics and one replacement region (four annotated instructions versus one decoded instruction). This is an annotation-versus-decoder discrepancy, not a demonstrated stock firmware or interpreter defect. Further reference-manual validation and annotation reconciliation needed; no source edit or broad semantic claim.

## Executed nominal output observation

Executed existing CAL56 fixture population with a new observational wrapper recording whether the decoded TAB instruction executes. Same 32 deterministic synthetic fixtures, two unsigned formats, 256 input values, two frame classes sharing a core. No production calibration data, malformed fixtures, forced hardware state or ECU I/O.

| Measure | CPU | RawFrameCPU | Total |
|---|---:|---:|---:|
| Calls | 16384 | 16384 | 32768 |
| Modeled instructions | 852138 | 852138 | 1704276 |
| TAB not executed | 16384 | 16384 | 32768 |
| B differs from A | 15200 | 15200 | 30400 |
| B equals A | 1184 | 1184 | 2368 |

All previous nominal A-oracle, E/Y/Z/K/SP/SK preservation and code/input-table integrity assertions passed again. B equality is not a general output contract for this population. Equality in some cases does not establish an executed transfer. The conditional check on B when TAB executes was not exercised, so no positive qualification of that path. This reruns CAL56 input cases, not new unique input coverage. Other formats, scratch-memory effects and physical timing remain open.

## Reproducibility

Published observational runner tools/stock_05269854_lookup_contract.py, commit a4afecb624d7e3138ffd2c107da5c6f447cbac7c, exact local and re-fetched remote Git blob acb59f11e801c49241941980365c2ef5fbd08030. Local script SHA-256 bb2bd6c575f962d55f2ab54ea1c2f09501b139c4767cc86c93ca7c74f0572f6f; executed log SHA-256 464bdc76210977f05caf717a64ddbf553a86147972895ec73786bf3a4c0f26db. The runner accepts the verified routine excerpt (not full ROM), imports the previous published nominal test and prints observations rather than asserting a universal B contract.

## Disposition

Three of 12 startup callees still have partial nominal instruction-level evidence; no new callee qualified. Source/binary mismatch isolated but not corrected. No fresh complete ROM read or hash, DNS test, full stock startup, IRQ, physical retention, timing or hardware tests. No changes to core, firmware, ASM, FLASH, calibration values, XDF, generator, CI or hardware. S01 OPEN.
