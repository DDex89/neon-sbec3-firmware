# MAIN-46 — MAIN-42 dual-core nominal regression replay

2026-12-05. Actual offline Python execution using the owner's library archives and five separate FLASH uploads. Both ZIP CRC checks passed. All 12 local canonical ROM SHA-256 identities match their corresponding archived manifest entries; 05293013AC duplicate halves were checked equal before temporary normalization. No input files or private ROMs published. Eleven ROMs are exercised by the original MAIN-42 runner; G is excluded from this runner.

Original runner SHA-256 9fe4f603b7b691966434fac1cfebad34e5e9c5bed8ed8f73625e5f81d18f9bbb matches MAIN-42. Local baseline core normalized Git blob 6d3b53e241085d4f686af59a06cb5a3c05315d37. Candidate reconstructed in a separate local copy from the published comparison, exact Git blob 4c23b87f4f9ed409f62b1309eb7bd9e23971dfb9 matching candidate revision 30a6844c3262c8f557e838baf381efae16e42d95. Both runs printed matching decoder, frame and ISA blobs 9da4a5068bda97cd35f7b0f7556c166edeee2085, 2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7, 7cc7427ae08bd042e4ec007aab8f3458257d5742 respectively.

| Core | ROMs | Pairs | Calls | Mismatches |
|---|---:|---:|---:|---:|
| Baseline | 11 | 6336 | 12672 | 0 |
| Candidate | 11 | 6336 | 12672 | 0 |
| Total replay | | 12672 | 25344 | 0 |

All eleven per-ROM results are identical across cores, including maximum instruction counts and selected output trace prefix 8aa3aeeb62176c3d. Baseline stdout SHA-256 d432f21ec92eecb8726066ab71035ce65a25e2c199c71d067bd58890115da7e2 exactly matches published MAIN-42. Candidate stdout SHA-256 11d0114fc3258c609b78583c971949ed958009d66eec34c3c73191ceb81148bd. Diff excluding four identity header lines is empty. No instruction-level division instrumentation or intermediate CCR comparison performed. This establishes nominal acquisition/rising-history composition regression equivalence for the original matrix, not autonomous scheduling, fault or hardware qualification.

Concurrent Family G named-table lookup extension f7ba729dd17d5bbd91edf8cd774571082d50007c reports 1859 comparisons per core, PASS, separate evidence; it does not restore the missing original simtest scenarios or MAIN-41/43 coverage.

MAIN-42 candidate replay PASS. Historical MAIN unique-coverage accounting remains 200576; the 25344 replay calls are separate. MAIN-39/40/41/43 replay status unchanged. MAIN-45 and MAIN-46 remain OPEN; B03/B04/S01 OPEN. No repository emulator merge or modification, no ASM/FLASH/calibration/XDF/CI/hardware changes.
