# ROM-PROFILE-03 — selected dependency identity and portability gate
Date 2026-12-12; group 03. Documentary scope only. Stock historical pin 804af3afbc053940aba680dd3c234df2c558ce55; inspection pin 2f0578146d6f91f075963cb9b270cc9abdadba2a; ReCore 15C01 runtime pin 4a426d6b0c7ed3193f4f6c0f95e2f3a85dce7e2b. Historical 122-path map read from original 10A result.json inside recovered package. Full 164-commit compare returns only 300 files; absence from that list is not evidence of identity. Individual paths fetched at fixed pins instead.

| Path (tools/) | Historical blob | Current blob | Disposition |
|---|---|---|---|
| cpu16.py | 9da4a5068bda97cd35f7b0f7556c166edeee2085 | same | byte identity |
| cpu16frames.py | 2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7 | same | byte identity |
| cpu16sim.py | 6d3b53e241085d4f686af59a06cb5a3c05315d37 | same | byte identity |
| cpu16_isa.json | 7cc7427ae08bd042e4ec007aab8f3458257d5742 | same | byte identity |
| build.py | 76ca08951e21a5f2e41dad7a9702cff89e97dde3 | same | byte identity |
| crank_cam_fixture.py | d7a0543a9dc427ccf768d5a93d2e177f3edce901 | 095e72114092887429cb8c0abbbee068cd15514f | opt-in exact 854 relay input profile and thermistor fallback; constructor call changed; runtime regression not established |
| stock_05269854_eeprom_boundary_audit.py | eae6bd6a9ec94e74c279b3c664772478a99ad7a7 | same | byte identity |
| stock_05269854_eeprom_producer_audit.py | 856ed5e6a09fabc0e16931c43a79e1631d0716b9 | 611f7c031db7596654c21b8d24326e59281175c2 | CAM-CLEAR-19 extension and prior program-count-relative assertion; reuse published CAM-CLEAR-19 |
| stock_05269854_eeprom_fault_audit.py | 0b77bbf8880e78e8bdadb3408edae72268119a2c | same | byte identity |
| stock_05269854_shutdown_audit.py | c84dd67f8c62a0b49096c6689bd377d2f385e2b8 | d6a001b3896f1f1db82e4ed54aa66bf071fd8f12 | exact LF/CRLF profile acceptance |
| stock_05269854_watchdog_audit.py | f07ffd6ba4360b64a2351b75dce5cdee4cf5678e | ec93814476bccc0e1f46d4a908e1f5cdbc328ad9 | corresponding membership check, not autonomous watchdog implementation |
| stock_05269854_sri_audit.py | 22fbdbfbc1c2857397b1f04ba2fc3f948e03a6e7 | same | byte identity |
| stock_05269854_trim_store_audit.py | dda9c1b158cb78d48303f587774021e199de00a2 | same | byte identity |

13 tool paths individually verified: 9 unchanged, 4 changed and inspected via source comparison. Four CPU/ISA blobs fetched independently at ReCore 15C01 pin match historical/current Stock exactly (4/4). This resolves the selected core identity subgate, not equivalence of the different runtime fixtures, peripheral adapters, calibration, caller histories or full 122-path closure.

## Profile portability
third_party/ecu-test-bench/NEON_420A_CANDIDATE_01.json Git blob 47399df4e92b60eaaba2f3d7fe7594f48b8c7c9c unchanged at both Stock pins. Retrieved UTF-8 text, recomputed exact SHA-256 for LF and converted CRLF using a SHA-256 implementation checked against the standard abc vector. LF 2983 bytes: 86fc21fc7cf67406366552f23c18ba0fdd943200b98f192d51243c883f4012c5. CRLF 3113 bytes: fdb95a64bf9d476a5570b9234d0b7c9447ea5c4f5f608e997985487537f8556d. Both match published allowlist and parsed JSON is identical. Documentary/hash gate PASS; no Python fixture execution. Four changed tool files must not be silently treated as exact old runner versions.

## Disposition
Selected dependency audit CLOSED, full ROM-PROFILE-03 and B01/B02 OPEN. No blanket requalification or new execution credit. 15C01 nominal 16/16 is reused; parallel 15C02 directed mismatch/busy/timeout matrix is already prepared per owner work history, result not yet published at inspection pin. Do not prepare an overlapping runner here. 15D remains open. Next independent gate: assess opt-in fixture compatibility for group 03 ordinary lifecycle paths only if a changed dependency is actually used; avoid repeating unchanged CPU or previously qualified CAM-CLEAR-19. No physical claim, no shared registry edits, no firmware, calibration, emulator or CI changes. Group 01 receives this identity/portability delta with zero additive credit.

## Concurrent result, post-publication check
15C02-intake.md appeared during this review (blob 0511b957d34cdd016f3849e831f9e8bf8bac9e99). Owner reports 12/12 directed PASS, 108 stage rows, 864 comparisons, 24 modeled programs, four report calls, fresh synthetic recovery requests only. Same ReCore pin; no automatic retry or natural admission claim. Reuse the new result; original ZIP not reopened in this pass. Directed task ledger 15110 reported, independent histories 417 unchanged. Remaining 15D restart/rekey and naturally admitted producer intersections. No rerun of 15C02 required.
