# CPU16-NOMINAL-REFERENCE-ACCOUNTING-09 — documentary JSON validator parity preparation

2026-12-06. Offline documentary JSON validation only. No CPU execution or emulator integration.

Preflight: read ACCOUNTING-08 JavaScript module at commit 8ec4af8f118492a134e111432d637bb9eaddfb4c, blob e8d471bee4406f1d29f86846762422640e2d8556. Targeted search across five related repositories returned no directly matching module.

Python equivalent [validator](https://github.com/DDex89/neon-sbec3-firmware/blob/fca6fbafbdbd7e466cb77fe0e424a99afc66b3e4/tools/cpu16_reference_document_validator.py), blob 7e442a8d4d7b512d4730c0fde7bd813c9b069646, executed locally under Python 3.13.5 against 35 synthetic checks (all passed). Checks included mandatory root and row fields, noncanonical numeric tokens, Boolean count/version rejection, duplicate keys and four Unicode whitespace controls. Local Git blob identity equals published readback. Python explicitly matches the JS trim whitespace set. Python preserves explicit null, rejects duplicate keys before object construction, and maintains safe integer bounds.

Shared [parity runner](https://github.com/DDex89/neon-sbec3-firmware/blob/aeccad7a07ab9ecf04a7d5822c02578217e8955e/tools/cpu16_reference_document_parity.mjs), blob 276f241c3fa357071c19ef15de7a41f8b4700c14, captures the existing 60 JavaScript test inputs, adds five whitespace and two Boolean metadata controls, and submits identical inputs and the original catalogue to both validators. UTF-8 mode explicitly set for Python pipes on Windows. Expected 67 synthetic cases plus one catalogue case, 68 comparisons. This runner was published and read back, not executed end-to-end in this step. Standalone Node invocation and complete parity remain OPEN pending owner replay. Reuse of 60 existing cases is not new unique coverage.

No changes to existing reference catalogue, accounting helper, JavaScript validator, emulator, firmware, calibration, CI or hardware. S01/B03/B04 OPEN.

## Owner shared parity replay — CLOSED within tested scope

2026-12-06. Owner supplied successful local PowerShell transcript following fetch of origin/main (befa928..5aab900). Reported output: `{"status":"PASS","node":"v24.22.1","syntheticCases":67,"catalogueCases":1,"parityCases":68,"accepted":13,"rejected":55,"newUniqueCPUCoverage":0}`; exit code 0. Shared standalone Node/Python parity CLOSED for the 68 exercised inputs. Python version was not printed by this runner. Owner reported success on second attempt due to connectivity problems; cause not independently established. No new CPU execution, timing integration, or physical qualification claimed. No repeat required on unchanged inputs.
