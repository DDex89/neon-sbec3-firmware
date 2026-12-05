# MAIN-49 — ISA-CLOSURE-04 nominal regression

2026-12-05. Actual local offline Python execution of the five retained MAIN-46/47 nominal runners on a separately reconstructed ISA-CLOSURE-04 candidate. DNS probe `getent hosts github.com` returned no address; `git ls-remote` failed to resolve github.com, exit 128. Connector available. Existing ISA-CLOSURE-02 local copy updated with the published comparison to candidate f5ff180e2908ed7ecbba3e084b48ec5f24def8e3. Exact local core Git blob 2e7424c9cb766cd9333f76c53e867a03e84d201d and SHA-256 79b05f9fd05d7acd998f95c25fd307ac2270c67ab3ee9c91563d2ec1d3c2071a match published candidate. Common decoder, frame model and ISA Git blobs 9da4a5068bda97cd35f7b0f7556c166edeee2085, 2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7, 7cc7427ae08bd042e4ec007aab8f3458257d5742 match prior pins. Retained 12 canonical ROM copies reused; no fresh full ROM hash this pass.

| Matrix | Calls | Stdout SHA-256 |
|---|---:|---|
| MAIN-39 | 84800 | 1336337919dea67bc4e82510ece89c9f33696230061de3121c00b1348df066ee |
| MAIN-40 | 54720 | dece230e89bc5569726e4a8f912cbdb8785200501139169b51dd1581d3b337c7 |
| MAIN-41 replacement | 5184 | 0ef609c71e5f0a7891262fb9539aa9481b97b682f2dced36d5774a881a81a583 |
| MAIN-42 | 12672 | e511f513ec93bce0f8ef4d7459a286b3626e626afe3fce66d24312a14367b7ba |
| MAIN-43 replacement | 43200 | b32f3ba5a2187ee91f15990af46372c0e9b167446bcc7ea74c219133b6353255 |
| Total | 200576 | |

Five serial processes completed with exit 0. Programmatic comparison with ISA-CLOSURE-02 logs: MAIN-39/40 byte-identical; MAIN-41/42/43 identical after exclusion of four interpreter identity lines. No assertion discrepancy. Including MAIN-46/47, cumulative replay/replacement executions 802304 across four core revisions; no additive unique-case claim. MAIN-41/43 are replacement matrices, not historical exact identity. This result does not establish complete DSP semantics, full intermediate CCR equivalence, natural scheduling, actual measurement age, EEPROM retention or physical validation. The candidate's separate report 704ea3b6faeddc89655ade870cf766061e62f7c5 records 834/842 bundled handler paths, including raw-only RTI; remaining eight forms and semantic uncertainties are not resolved by this MAIN regression. Candidate remains unmerged. MAIN-48 observation reference remains synthetic. No changes to stock ASM, ROM, calibration, XDF, repository core, CI or hardware. B03/B04/S01 OPEN.
