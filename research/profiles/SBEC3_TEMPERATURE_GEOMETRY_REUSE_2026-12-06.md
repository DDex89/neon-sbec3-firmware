# SBEC3 / FCC — temperature table geometry reuse reconciliation
2026-12-06. Read-only catalogue metadata scope. JSON register preflight 395 researchDeltas, blob a31eb54f8a5ad9369a8ee790ba47a7b8df76527b; Markdown register blob 1d2703915bae94164288c0eede7d0465902191c6. Reuse existing FCC F02 thermistor identity, B04 thermal reports and CAL-82/85. No existing arithmetic or runtime tests repeated.

## Additional catalogue observations
Stock default-branch catalogue records directly inspected:
| Representative | Catalogue blob | Cold geometry | Hot geometry |
|---|---|---|---|
| 04887050 (A) | 106a820d475e06020e5e89ce50fa949ceb21a342 | 7 points, 16 bytes | 4 points, 10 bytes |
| 05293013AC (B) | 4c9d3cc7393e9d9ae5293b8741ca4a4ea6b69dd0 | 7 points, 16 bytes | 4 points, 10 bytes |
| 05007038 (C) | 98c9d849f21d6a14ae6b925569e6129736dd4d78 | 7 points, 16 bytes | 4 points, 10 bytes |
| 05269833AH (D) | d6fb6743d729282fc0e12c23ddebadc308c5ad5e | 7 points, 16 bytes | 4 points, 10 bytes |

Eight selected catalogue observations agree with the E/F/G reference geometry. D additionally lists CoolantSlowInit -18 deg C (110 raw), CoolantSlowOffset 0 raw; these are catalogue values, not proof of active startup behavior. Do not assume missing corresponding A/B/C names mean zero or absent behavior.

## Existing evidence reused
Stock shutdown-256k-audit.md blob b4889900d77fc2ec2b7b0f810b25ed791bff7003 records AI/AJ/F/G original-image comparisons with both thermistor records identical, conditional slow coolant init AI/AJ/F -18 deg C vs G +36 deg C, offset zero; no new readback here. Stock CAL-85 crosswalk blob f9841bbe98862cc98fa828782fc2b0eff58e1539 retains prior CAL-82 geometry PASS for 05269854 cold/hot records, 16/10 bytes; semantic status explicitly not assessed by crosswalk. FCC F02 thermistor identity blob fcb2acaf6bb04e1e758702599240f9cefdcb2b60 records 51 selected source tables across 17 variants, three distinct payloads; its cold/hot point counts agree with the SBEC3 catalogue geometry but storage formats differ (27/15 vs 16/10 bytes). Same point count is not payload or processing equivalence.

## Disposition
Geometry metadata compatible across A-G representatives, with AJ original-image and 05269854 prior geometry evidence reused within their recorded scope. Eight additional catalogue observations, zero new native/model/physical cases. Do not count previously registered results again. Full cross-family payload and physical transfer equivalence remain OPEN. F02/S01 OPEN; physical deferred. No changes to executable components, firmware, calibrations, XDF, CI or hardware.
