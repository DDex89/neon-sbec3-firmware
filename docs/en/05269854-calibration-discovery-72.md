# CAL-DISCOVERY-72 — deterministic ledger serialization and transfer

2026-12-05. Reconstructed published identity helper locally; git hash-object matched 7eecbe1480421a912086b589f7c0741a6bd0f6b5. Reviewed integrated wrapper e5464ae369b91e234f824cb9a15dcd1e3d37a7c3 and previous integration tests. No firmware execution.

## Local tests

Executed synthetic in-memory identity model with 424 items and 121 seed reservations; 14/14 scratch checks passed, including equality of old/new assignment logic. Item reorder, attribute reorder, LF/CRLF XML parsing, JSON LF/CRLF decode, canonical JSON serialization, retired reservation and reactivation checked. Explicit newline LF and simulated CRLF temporary-file writes confirmed expected bytes. Raw JSON hashes differ by newline convention even when parsed objects agree. Synthetic canonical SHA-256 0def0117bc96fad7a73ee0fd2e254148a369d0594b12d9aceaee3dccf834a04f.

## Narrow fix and durable regression

Changed only NamedTemporaryFile newline argument to explicit LF in research_xdf_identity.py, avoiding platform-dependent JSON serialization. Commit 88b59024773cc64f5014c4308a0b5a772ea34ab5; py_compile passed, exact local and re-fetched remote blob 0d08781df3dfce168b6665c317607b7802fba2cf. Local SHA-256 702b8cea1a1c23a99c254687c3a7a232a555f9ea96dc44c83ebdd3e01079b73e. Ledger schema, ID allocation, seed digest, lock and publication policy unchanged.

Published tools/test_research_xdf_identity_portability.py, commit 5b073deaf19969ade123c65fac114041cc132ea4; exact local/remote blob f04a8139b9c6b3dcb1c4943576f44e1314007ca9. Actual local execution against updated helper: 13/13 PASS, py_compile PASS, same synthetic canonical digest. These 13 tests overlap scratch 14 and are not additive independent coverage. Run python tools/test_research_xdf_identity_portability.py. No ROM or actual seed required. Synthetic in-memory model and newline write primitives only; no seed_ledger or full publish/check integration run.

## Disposition

CAL72 synthetic model and deterministic serialization fix complete. Native Windows execution, actual integrated XDF regeneration and TunerPro remain OPEN; no claim of cross-platform native qualification. Existing CRLF JSON remains readable; do not reinitialize or overwrite a user's existing allocation history solely for line endings. Previous CAL43 helper pin is historical, not the new source identity. Full geometry FAIL and Lookup2D provenance gate unchanged. S01 OPEN. No ASM, FLASH, core, calibration values, XDF content, canonical/research XDF generators, CI configuration, hardware or Master Handoff changes. CI not intentionally invoked.
