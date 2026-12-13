# ROM-PROFILE-03 — pinned identity catalogue acceptance

2026-12-13. Group 03 inspection HEAD 16e7e1e461672872e23bf2ffefcbec71cf9d3918; Stock main a12746d82580438387eb2fbb419f24ff79db10bb. Follow-up to the identity subgate and documentary evidence crosswalk. This closes the known unverified-input-catalogue limitation of the standalone host helper, not runtime profile selection.

Canonical catalogue: roms/README.md at 16e7e1e461672872e23bf2ffefcbec71cf9d3918, Git blob 15e1b33b1b4506e1db919eae96b637aac0ca9807, 3283 bytes, SHA-256 30ca2d3e9936c29f12548b09faac7913f4aa3a30d4b61da20d22c5b50228cc6b. Remote raw base64 payload independently decoded and SHA-256 recomputed; local byte copy matches Git blob and SHA-256. No independent signature or origin attestation claimed.

Updated tools/qualification/group03_rom_identity.py at 95f90015c0695a6418e0544a9e09cd5bd801e210. Tested source SHA-256 4730f3f05d519c6c9b587792e9bff838efafd8013f326883a82728926b10a879; Git blob 52204a618fe99a58eac28bbbc247331afe6c9b63, independently read back from the published commit and matches local tested source. CLI now verifies exact catalogue bytes against fixed SHA-256 before parsing or opening image input; result carries catalogue commit/digest when catalogue accepted. No new ROM inventory, no family fallback.

## Executed host checks

- Python compilation PASS.
- Existing 13 synthetic identity/parser checks: 13/13 PASS (regression, not new coverage).
- Four additional catalogue checks: pinned catalogue accepted and all five group 03 entries parsed, first-byte mutation blocked, appended newline blocked, CRLF conversion blocked. Combined self-test 17/17 PASS.
- Three separate CLI negative controls PASS with exit 2: unknown synthetic image with accepted catalogue; altered catalogue plus nonexistent image (catalogue rejected first); accepted catalogue plus missing image. Total distinct host check outcomes in this cycle 20/20; four new catalogue checks and three CLI checks, no new native executions.
- A line-ending change is intentionally rejected. Obtain the exact pinned catalogue from the Git object, not a potentially CRLF-converted working-tree copy. Any change to the full catalogue, including unrelated entries, requires deliberate pin review before use. This is a conservative owner-scope choice, not a change to the common catalogue.

Real ROM file verification, actual automatic model selection and retained-state session isolation still OPEN. Evidence crosswalk is documentary only. 15C05 natural producer fixture qualification remains OPEN. Historical independent 417, directed 15238, series 15 156 unchanged; eight 15C04 consistency suffix results still pending Group 01 acceptance. No modifications to main, shared registry, firmware, calibration, core or other groups.
