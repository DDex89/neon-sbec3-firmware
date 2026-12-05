# MAIN-47 — ISA-CLOSURE-02 nominal regression

2026-12-05. Actual local Python 3.13.5 execution of all five retained MAIN-46 nominal replay/replacement runners. Reconstructed the published candidate e62862abf16982df2ed544a7988619ac304eb021 in a separate local copy; git hash-object confirms exact interpreter blob 7d4edc3511a0177bd98369b7634f050c3a9b608f. Common decoder 9da4a5068bda97cd35f7b0f7556c166edeee2085, raw-frame model 2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7, ISA table 7cc7427ae08bd042e4ec007aab8f3458257d5742 match prior pins. Existing 12 canonical ROM copies reused; no fresh independent ROM SHA-256 in this pass. All five processes exited 0.

| Matrix | Calls on ISA-Closure-02 | Local stdout SHA-256 |
|---|---:|---|
| MAIN-39 | 84800 | 1336337919dea67bc4e82510ece89c9f33696230061de3121c00b1348df066ee |
| MAIN-40 | 54720 | dece230e89bc5569726e4a8f912cbdb8785200501139169b51dd1581d3b337c7 |
| MAIN-41 replacement | 5184 | 82f173f2077ed2986c230e0c844280e28b68942215afaedb019409bae1411272 |
| MAIN-42 | 12672 | ce4eaf3195b4235eb7c4ade8da82ec5066fe3f51c737ff538be185bd3e4f881e |
| MAIN-43 replacement | 43200 | 5df16fa55592dae6b630f0c61c47fb75beccdd4ea654f83ed5eef25b7b3442ee |
| Total | 200576 | |

Programmatic comparison against retained division-candidate logs: MAIN-39/40 identical bytes; MAIN-41/42/43 identical lines after excluding the four interpreter identity headers. No mismatches in the selected fixture assertions. Separate 96 wrong-oracle rejections and 48 host guard stops, excluded from routine-call count. MAIN-46 previously documented 401152 calls; with this third core, total replay/replacement executions 601728. This does not increase unique case coverage. MAIN-41/43 remain replacements rather than identical historical matrices. No assertion of full intermediate CCR equivalence, complete ISA or DSP correctness, natural scheduler admission, actual measurement age, timing, persistence or physical qualification. Candidate not merged. No repository source, ROM, calibration, XDF, CI or hardware modifications.

Concurrent CAL56 separately documents 32768 nominal synthetic Lookup2D calls; not added to MAIN counts. ISA-CLOSURE-02 has 827/842 bundled forms with handler paths, including raw-only RTI; 15 forms absent according to its own report. No inference that nominal MAIN regression qualifies those missing forms. MAIN nominal third-core milestone PASS; remaining lifecycle qualification and B03/B04/S01 OPEN.
