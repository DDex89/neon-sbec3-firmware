# CAL-DISCOVERY-60 — reproducibility and independent rational oracle

2026-12-05. Continued CAL59 nominal signed-format numerical review. Local Python 3.13.5. Retained four CPU16/ISA files rehashed with git hash-object: cpu16.py 9da4a5068bda97cd35f7b0f7556c166edeee2085, cpu16sim.py 6d3b53e241085d4f686af59a06cb5a3c05315d37, cpu16frames.py 2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7, cpu16_isa.json 7cc7427ae08bd042e4ec007aab8f3458257d5742. CAL59 runner blob 6c5b0fbad4bf5592cbe80171d11fcffec9b61234; retained excerpt SHA-256 ffed57c7c833dcc2f7460d89ed9614486e42effbcc93b0710f1cab2a5273c0c0. Exact CAL59 rerun exit 1, cmp exit 0 against retained log, SHA-256 ca7a645c9bade36cbe6a13e4b73c43249a710f991391d41e5b29780efc3918cc.

## Independent mathematical check

Same valid synthetic fixtures and same 8192 inputs per frame class as CAL59. New reference computed as a weighted-endpoint exact Fraction using a separate linear interval search. Compared prior directional truncation oracle with exact rational directional truncation, final-value truncation, nearest integer, floor/ceil envelope and error greater than one. Both shared-interpreter modes yield identical counts.

| Metric | Per mode | Both modes |
|---|---:|---:|
| Cases | 8192 | 16384 |
| Prior oracle equals independent rational directional truncation | 8192 | 16384 |
| Directional truncation mismatch | 4426 | 8852 |
| Final-value truncation mismatch | 4563 | 9126 |
| Nearest integer mismatch | 4552 | 9104 |
| Outside floor/ceil envelope | 4415 | 8830 |
| Absolute difference from exact rational >1 | 3225 | 6450 |
| Exactly integral rational reference | 5016 | 10032 |
| Exactly integral reference mismatch | 1467 | 2934 |

The discrepancy cannot be accounted for by any of the checked rounding conventions. This is not a diagnosis of the underlying interpreter, annotation, or format-contract defect. No production calibration data or malformed inputs used. No new independent input cases; repeated model executions not added to historic unique coverage.

## Annotation cross-check

Fetched current tools/gen_source.py blob 99fc644acf90f072d7495779510bc32b597f6a85 (lines 220–221 and 382–385) and tools/xdf.py blob 8861d97dba4038d4cf9c5688d69c52ae0135c4e8 (lines 205–212). Both consistently identify the reviewed signed-format hypothesis. This corroborates agreement of repository tooling annotations, not an independent physical or OEM format qualification. No source edit.

## Reproduction

Published tools/stock_05269854_lookup_rational_review.py, commit 5ce017775ec062437a04a44a471d72bbbd6044c9, exact local and re-fetched remote blob 0cddf97e89151f35973fb1d8ae1bdeb48b0dc852, SHA-256 1ecc78fdea9acc096a1c2ccf2ef4c4a134d29af28f04a9aaa42e786a9c70d46c. py_compile and portable rerun exit 0; output byte-identical to scratch arithmetic review, SHA-256 f736f87cc7b2413977cf2afb8ebd6a5b210353cc8b43556b383537580d7e01f8. Exit 0 means observation completed, not signed-format PASS. Run python tools/stock_05269854_lookup_rational_review.py /private/verified-excerpt.bin.

## Disposition

CAL59 reproducibility confirmed and rounding-only hypothesis rejected. Signed format OPEN, root cause unresolved. No new full ROM hash, DNS check, full startup, IRQ, timing, physical retention, or hardware test. No firmware, ASM, FLASH, core, XDF, calibration, generator, CI or hardware changes. S01 OPEN.
