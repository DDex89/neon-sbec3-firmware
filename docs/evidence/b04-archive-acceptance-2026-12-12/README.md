# Group 04 — independent acceptance of four B04 archives (2026-12-12)

Evidence baseline: `6cd3bb8996eb2ee3943c20682267a23f41532e84`; main observed `c1c27611af370f5a1e6a0342215c2caac6e066d6`; group ahead 4, behind 0 before this note. Read exact pinned GitHub binary blobs, not previous summaries. Independent in-memory ZIP decoding (central directory, stored/DEFLATE members, length and CRC32), SHA-256 (self-tested with standard abc vector), and CRC32 (123456789 test vector). Every non-manifest archive member covered by its internal manifest; no duplicate archive member names or extra uncovered members. Separately parsed published primary logs at same pinned ref. No native CPU replay, no private image rehash, no hardware tests.

| Evidence ID | ZIP bytes | ZIP SHA-256 | CRC | Manifest SHA-256 |
|---|---:|---|---:|---:|
| B04-E2-QSPI-TIMEOUT-20261212 | 21032 | 681aaa4794f03b3aa28b27efe3d8f20175bf47f61ae964b50ccba229d352b01d | 8/8 | 7/7 |
| B04-E2-CONTINUOUS-PREFIX-20261212 | 67506 | 97a6c44a09b61de2d6b06be79a09d401b156a46fa053fe0d325b35793d658cc4 | 12/12 | 11/11 |
| B04-TEMP-AUX-JOIN-20261212 | 80204 | 776aa3a2a4f749547924f2ad4fff391bac59da130974373cb6336a206d63846f | 11/11 | 10/10 |
| B04-LATE-JOIN-20261212 | 220919 | 1f4c0916b355f4666bde7fac41e7526e329ee2427fcad24300f5a13df5c43ae6 | 9/9 | 8/8 |
| Total | | | 40/40 | 36/36 |

## Independent primary-log recount

| Primary log | Unique PASS rows | Retired instructions | Final exit |
|---|---:|---:|---:|
| E2_QSPI_TIMEOUT.log | 224/224 | 376472 | 0 |
| E2_CONTINUOUS_PREFIX.log | 256/256 | 227236 | 0 |
| TEMP_JOIN.log | 1024/1024 | 232704 | 0 |
| LATE_JOIN.log | 1024/1024 | 474408 | 0 |

QSPI: 81728 polls, 192 timeout calls, 256 successful calls, 128 final-poll successes, 80 new fault latches, recalculated directly from rows. Prefix: six stage sums 7076/4032/42304/158080/9088/6656; 960 ADC and 2752 QSPI polls. Temperature: 512 call gates and 512 skips; stage sums 145152/87552. Late join: 512 E3 call paths and 512 skips; all final PCs match ROM-specific boundaries, zero-E3 rows preserve the duplicate checkpoint digest; six stage sums 145152/87552/40864/76696/54384/69760. Case keys unique within each log; expected per-ROM row counts confirmed. Archive integrity and log arithmetic PASS. The retained unsuccessful initial temperature attempt is historical evidence, not a new PASS or a hidden retry.

These are overlapping slice/composition executions: do not aggregate into unique full Reset trajectories. No independent semantic oracle or fresh CPU execution established by this check. No physical timing, matched EEPROM transaction, AH qualification or full Reset-to-First-Main claim. B03/B04/S01 remain OPEN; physical DEFERRED.

Group 01 handoff: four evidence IDs ready for integrity-status registration and integration review; no main, shared registry, canonical core, firmware, calibration or CI changes in this note. Next group 04 technical item according to LATE_JOIN README: characterize next startup routine after CalcDeadTime return and qualify the remaining composition boundaries. Earlier EEPROM-dependent join remains OPEN and must retain its separate provenance limitation.
