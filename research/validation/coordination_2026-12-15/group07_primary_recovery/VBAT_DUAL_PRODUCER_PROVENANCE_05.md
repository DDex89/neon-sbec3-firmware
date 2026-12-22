# GROUP07 — VBAT dual-producer provenance, observed value-changing stores

2026-12-16. **STATIC SOURCE + RETROSPECTIVE CHANGED-STORE ASSOCIATION PASS; PIT-local corrected result OPEN.** Exact 05269854 only. Bench inspection 0e5ae843e36318fc84a68981d8800ce338c2a2a5. Follow-up to VBAT01–04, not a new native test.

## Evidence and observer semantics

Actual original VBAT02 ZIP read in local Python using zipfile, csv, hashlib and statistics. CRC PASS. Archive SHA-256 68edc0e45f8f017d7f3caa087a000da24414047e275a40916e0ce64d2ad85cc8; trace SHA-256 d8046d61dde24fa9173ec9784d20cb9f9f6ef275d303ecb135ac6dc97f7ffb61, 2427 records. Read archived runner.py as text, lines 89–122. The observer records the query in adc_value(channel 3), with trace_pc from the current step; observes changes in a three-field RAM tuple after step; separately records the MAIN publication and actual selected consumer load. Same-value writes are not counted by the state-change observer. No archived code executed, no fresh underlying ROM/dependency rehash.

Reopened exact historical source c1c27611af370f5a1e6a0342215c2caac6e066d6, bank0 blob a29905d26d99f79d36cf41ae991b0f764dea5b11 (5941–5974, 6698–6724, 16225–16226) and bank1 d52ae25c07425b84b3b70d4dba4e6aa60cfc4d26 (1337–1368, 3061–3090). The selected PIT routine and foreground ReadAnalogInputs both store the raw battery byte. The PIT routine additionally computes a distinct local result; BatteryVoltsUpdate publishes the corrected MAIN byte. CalcDeadTime reads that MAIN byte, not the local PIT result. This establishes the source distinction, not a complete dynamic writer census.

## New association checks
VBAT04 previously distinguished the three observed query sites without attributing their dynamic roles. Align the recorded site to the selected source routine, then compare every observed raw-code-changing row against its immediately preceding query (CSV order).

| Source site | Preboot queries | Active queries | Observed raw-code-changing stores |
|---|---:|---:|---:|
| Startup |1|0|1|
| PIT |1|1053|2|
| Foreground ReadAnalogInputs |0|302|1|

All four changed-raw rows follow the corresponding query by 10 model clocks, with query return equal to the new raw byte. Of the three postboot input transitions, two are first reflected at the PIT-associated store and one at the foreground-associated store. This is observed provenance of value-changing writes; it cannot count unchanged writes or establish independent conversion identity.

Partition active queries by consecutive consumer entry observations (first window starts at BOOT). The first window contains one foreground query and no active PIT query. Of the remaining 301 windows, 151 contain three PIT queries and one foreground query, and 150 contain four PIT queries and one foreground query. No query remains after the final entry. Thus all 302 foreground queries associate one-to-one in order with the 302 consumer entries, while PIT has multiple observations per subsequent window. This is sampled temporal association, not a proof of scheduler invariant.

At each consumer entry compare the raw code to the most recent query from each site independently:
| Site | Raw equality | Distinct preceding query records | Query-to-entry clock difference min / median / max |
|---|---:|---:|---|
| Foreground |302/302|302|5824 / 9442 / 22500|
| PIT |301/302|302|786 / 27477 / 56550|

The sole PIT mismatch occurs at the final input transition, consumer entry seq1824. PIT's latest observed query seq1820 belongs to the previous input stage. Foreground query seq1822 returns the new input; changed-raw row seq1823 already shows it. At consumer entry the corrected MAIN byte still has the preceding value. This is consistent with distinct raw producers and the separately observed MAIN publication lag, not an ADC fault or wrong consumer load. Prior VBAT02 302/302 actual corrected-byte load checks and 75/75 neutral MAIN publication checks retained without recounting. A query clock is not the conversion clock.

## Disposition
Selected source role and value-changing-store attribution strengthened. Actual PIT-local corrected result, non-neutral runtime behavior, downstream computed word and physical calibration remain OPEN/DEFERRED. The archive runner records neither the PIT-local result nor the downstream computed word. No basis to infer these from equal neutral codes. No repeat of the same profile merely for counts.

Dependency check: issue #14 remains open, zero comments at inspection; Group05 448ea8e963dd65ed59a76e12a1c394bf763497b3 unchanged. Group03 advanced to 135f60017bb7e878bc299481fb8b4a3baf802ade. Populated-ownership preflight 67d4305d7a7ce55410894a214ea8207ab434c672 reports 29/29 toy host checks, actual current populated test OPEN; no CPU execution or restart-retention result. Group02 unchanged. No native rerun or additive independent coverage; no firmware, calibration, emulator, CI, hardware, XDF, registry or other-group branch changes.
