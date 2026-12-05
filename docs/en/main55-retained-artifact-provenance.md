# MAIN-55 — retained artifact provenance review

2026-12-05. Priorities adjusted after CAL63–66, which report an unresolved mismatch between the historical isolated Lookup2D excerpt and the independently verified original ROM. This pass rechecks retained MAIN evidence without executing firmware or the CPU16 interpreter.

## Actual local checks

| Item | Result |
|---|---:|
| ZIP archive CRC checks | 2/2 PASS |
| Complete ROM SHA-256 and source-byte comparisons | 12/12 PASS |
| Total verified ROM bytes | 2228224 |
| Runner SHA-256 and Git blob identities | 5/5 PASS |
| Local normalized Git blobs across five core revisions (four files each) | 20/20 PASS |
| Retained stdout SHA-256 comparisons to published MAIN reports | 26/26 PASS |
| Current published runner blobs independently fetched at 734bed1a9ef62b5b59b076c9919fb38bdbca01a5 | 5/5 PASS |

Local archives: neon-sbec3-firmware-main.zip and SBEC3-S01-RING-IRQ-evidence.zip. Checked ZIP CRCs and the 12-image SHA-256/size manifest in archived roms/README.md. Seven local images are byte-identical to the archived original images; five to separate owner-provided uploads, including 05293013AC whose original double-length dump was verified to consist of equal halves before comparing the canonical image. 05269854 full image SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38. No private binaries published.

The five retained MAIN-39/40/41/42/43 runners match previously recorded SHA-256 values and current published Git blob identities: 87a79e7493ff52d5bd92050acac6bc163054be9a, 4b8aef2077e4ce9b9ec1319cb4a9897e942f8dbc, 1cc0f17212df71a1372c656ae2991f595cbddc7d, 68636e5d6fd6c343027411e8d4ba10f1216e7a51, 52d2e01c0c6f36a531dba071c380e9a49a5d7f5d respectively. All 20 normalized component blobs match the pins in MAIN46/47/49/52. All 26 retained report-log hashes checked against the published pins: ten baseline/division-candidate matrix logs, five each for CLOSURE-02/04/05 and one additional MAIN-40 replay. Counts reconcile as 5 x 200576 + 54720 = 1057600. No fresh executions, no new coverage.

## Evidence boundary

This establishes current retained artifact identity and consistency with recorded hashes; it is not independent proof of every historical execution's actual inputs or of correct instruction semantics. CAL63–64 separately identify an unresolved excerpt provenance mismatch and CAL65–66 qualify independent mathematical reference models only. MAIN whole-image provenance checks do not resolve that excerpt discrepancy. Do not silently substitute hashes, claim signed-format qualification, or infer that CAL56 unsigned stock correspondence is established. Keep the two evidence populations distinct. Actual observation cadence, RAM ownership, adaptation lifecycle and physical persistence remain open; the current pass has not qualified any new helper. No emulator run, hardware test, DNS probe, or changes to firmware, ASM, FLASH, XDF, calibration, core, CI or hardware. B03/B04/S01 OPEN.
