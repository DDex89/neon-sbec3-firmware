# CAL-DISCOVERY-34 — exact canonical XDF native validation despite DNS outage

2026-12-05. Local environment actually probed: Python 3.13.5, Node v22.16.0, git 2.47.3. /mnt/data empty. getent ahosts github.com and api.github.com returned no address. git ls-remote https://github.com/DDex89/neon-sbec3-firmware.git HEAD exit 128, Could not resolve host: github.com. GitHub connector remains accessible.

## Native exact-file recovery and validation

Canonical published xdf/05269854.xdf fetched via GitHub connector as base64, losslessly compressed for text transfer, then reconstructed locally. Exact 22059-byte length and Git blob SHA 0ef7d849e58220534e1a12b098b00951192a890a verified with Python hashlib and git hash-object. Local SHA-256 95009d634b8a7d3b9b480c3eaf80d45f25aebcd32f473e9c25d60d08b0d1043b.

Recovered four published Python sources locally; git hash-object matched exact recorded blobs:
- research_xdf_envelope_05269854.py 3e233397ef9c3d1f2652df020b4da4ec05f8e03a
- test_research_xdf_envelope_05269854.py 805a3ec86f4f9496eb417fb40b2d92e673045a87
- research_xdf_geometry_05269854.py 096f9e76026db4a57f832fd2ef5040971c2ced4d
- test_research_xdf_geometry_05269854.py a2c4229a7861d3f60569f1d13919104ee1cfa9b6

Python py_compile passed for all four. Original test scripts executed: envelope 13/13 PASS, geometry 19/19 PASS. These are repeat runs, not 32 additional unique cases.

Exact published envelope checker executed natively over the actual recovered canonical XDF: exit 0, pass true, items 37, categories 4, categoryReferences 37, errors []. This closes the canonical actual-file envelope run only.

## Native canonical table subset geometry

Six corresponding rows extracted from pinned CAL24 geometry manifest blob a168bbb0b6328da56cfb37b2b141df8383c2dfa5 via connector. Transcribed subset into a local independent Python driver, using exact committed expected/observed geometry helper functions and ElementTree over the actual canonical XDF. Six of six expected table addresses matched, 966 embedded cell addresses compared, no geometry/indexcount/label-index errors. This is a subset driver, not the full 347/45-table CLI gate; the complete manifest was not transferred or independently hashed locally.

## Remaining blockers

Local original ROM and complete checkout unavailable. No native full research generator, full generated XDF, native xdfcheck, or TunerPro run. Actual curated XDF native check not performed. No new ROM hash, adaptation lifecycle or physical test. Known inventory 583 spans unchanged. No ASM, FLASH, stock calibration values, XDF, either generator, CI or hardware changes. S01 OPEN.
