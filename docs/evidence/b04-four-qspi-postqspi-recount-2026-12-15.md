# B04 — four-ROM QSPI and post-QSPI historical log reconciliation

Evidence ID B04-FOUR-QSPI-POSTQSPI-RECOUNT-20261215. Group 04. Input 70cb50bcee91868d90b3384cf62d15a9e63198be. Documentary review of historical offline model logs only.

Retrieved all rendered lines of two owner Library files: B04_FOUR_QSPI_2026-12-10.log (186 lines, reported size 16907 bytes) and B04_FOUR_POSTQSPI_2026-12-10.log (330 lines, reported size 21768 bytes). Both headers identify Python 3.13.5 and the same three historical CPU model pins as the [initial composition report](../en/b04-four-initial-composition-2026-12-10.md). Historical header assertions only; no model execution in this pass. No raw-byte digest independently verified.

Independent JavaScript parser accepted every PASS row, grouped by ROM and recorded outcome, summed reported counts and checked printed key uniqueness. No duplicate keys and no unparsed PASS records in either log. Both end in explicit EXIT=0.

| Historical fixture category | Cases | Reported steps |
|---|---:|---:|
| QSPI | 176 | 48212 |
| Post-QSPI SCI | 64 | 512 |
| Post-QSPI cold prefix | 192 | 2880 |
| Post-QSPI warm | 64 | 429248 |
| Arithmetic sum only | 496 | 480852 |

Per-ROM QSPI totals are identical: 44 cases, 12053 steps, 64 modeled transfers, 3454 polls and 7 timeout observations. Across four ROMs: 256 transfers, 13816 polls, 28 expected timeout observations. Post-QSPI per-ROM totals are identical: 16 SCI, 48 cold and 16 warm cases; respectively 128, 720 and 107312 steps. Reported writes across all ROMs: SCI 448, cold 1728, warm 214336, total 216512. All category and per-ROM sums agree with the displayed historical TOTAL records. The recorded timeouts and cold-prefix outcomes are selected fixture observations, not unexpected failures or complete starts.

The two logs support the prior 176 QSPI and 320 disjoint post-QSPI case counts cited in the [I/O composition report](../en/b04-four-io-composition-2026-12-10.md). Do not add these 496 historical slices to the later 128 I/O or 64 initial compositions as unique full trajectories. No new execution, native coverage, EEPROM qualification or physical timing evidence. Original report paths attempted for the two separate logs were not found; byte-identical log archival not claimed. Published recount only. Full initial-composition primary archive and E2.4–6 remain open. Group 01 registration candidate; no firmware, calibration, common model, CI, main, registry or other group changes.
