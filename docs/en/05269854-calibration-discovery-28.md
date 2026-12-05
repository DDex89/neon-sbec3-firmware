# CAL-DISCOVERY-28 — stock ROM identity and read-only selector qualification

2026-12-05. CAL27 document and reference commits confirmed. Local /mnt/data contains no checkout, and getent ahosts for github.com, api.github.com and raw.githubusercontent.com returned no address. Python 3.13.5 present. Connector access works.

## Exact ROM retrieval restored

Historical ReCore revision 93e9658ba48077c5a859d703110e9eca15de09ad, path references/05269854/original/flash.bin, retrieved through fetch_file encoding base64. Git blob e61e8c99813e95d2cfb4c8327c58bb2922fd01d0, decoded length 131072 bytes. Independently recomputed JavaScript SHA-256 (abc known-answer test PASS): aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38, exact prior digest match. This resolves CAL27's binary retrieval blocker for read-only connector inspection, not local checkout or native generation.

## Candidate qualification

Range 1F0E..1F15: seven selector threshold bytes and one adjacent hysteresis byte, all zero in the exact stock ROM. All seven thresholds identical, not strictly ascending or descending. Source bank0 lines 12965–13008 re-read at source pin 6a128c3eb135f90bfbaf6e77cb61612e8c0db0f5, blob a29905d26d99f79d36cf41ae991b0f764dea5b11. Seven comparisons maximum, eight-cell index domain. An isolated arithmetic model for the zero-valued stock data enumerated all 256 possible raw input bytes by 256 possible previous index bytes (65536 cases), zero out-of-domain indexes, at most seven threshold reads, three distinct model output indexes. This is a source-level model under normal arithmetic/control flow, not CPU16 replay, actual reachable states or evidence that the multi-zone mode operates on the stock ECU. CAL27 previously checked zero overlap against 582 existing spans.

Classify as a third read-only direct-index-related structure (eight bytes), bringing this separate inventory to three structures/27 bytes. Ordinary/special table count 347, scalar count 194, condition lists 39 unchanged. No editable XDF admission; physical meaning, persistence, complete indirect readers and actual feature operation remain open.

## Validation status

CAL27 records 19/19 exact committed synthetic regression results; not independently rerun in this pass. CAL26 existing curated XDF 45/45 static geometry evidence remains unchanged. Original ROM retrieved and hashed in connector runtime only; local full native generation, native actual XDF check, TunerPro, CPU16 and hardware not executed.

Next: remaining read-only nonstandard calibration inventory and adaptation provenance, reproduce full generator and check in an accessible native environment. No ASM, FLASH, calibration values, XDF, either generator, CI or hardware changes. S01 OPEN.
