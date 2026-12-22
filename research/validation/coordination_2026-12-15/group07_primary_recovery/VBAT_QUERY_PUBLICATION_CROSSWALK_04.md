# GROUP07 — VBAT-04, query-site and publication visibility crosswalk

2026-12-15. **RETROSPECTIVE PUBLICATION ASSOCIATION PASS; exact acquisition identity and PIT-local corrected value remain OPEN.** Exact SBEC3 05269854 only. Bench inspection 8f71418dec79331e5464fdc2df9798f34eee4e00. Reuse VBAT02 (9697a2130dae55d9ffafc3c53160993d351e6b83), VBAT03 (730e3ad315c5a6257922d6690781bffd55eeb3c8) and restored archive publication manifest.

## Primary evidence
Read actual attached 07_VBAT02_20261213_235124_904013.zip with Python zipfile/csv/hashlib, CRC PASS, SHA-256 68edc0e45f8f017d7f3caa087a000da24414047e275a40916e0ce64d2ad85cc8, trace.csv d8046d61dde24fa9173ec9784d20cb9f9f6ef275d303ecb135ac6dc97f7ffb61, 2427 records. No archived code executed. Historical image 05269854 SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38, source c1c27611af370f5a1e6a0342215c2caac6e066d6; no fresh ROM/dependency rehash.

## Separate recorded query sites
Group ADC_RESULT_QUERY rows by recorded site. Labels A/B/C below are local documentary aliases, not functional identity assignments. For each of the 75 VBAT_UPDATE_IN records, select the most recent preceding query independently at each site. Compare its returned value with the observed raw byte at the update entry.

| Site | Preboot | Active | Raw matches at update entry | Distinct selected query records | Query-to-entry min/median/max model ms |
|---|---:|---:|---:|---:|---|
| A |1|1053|75/75|75|0.187159 / 0.339627 / 3.122926|
| B |0|302|75/75|75|1.551270 / 2.879620 / 3.611565|
| C |1|0|37/75|1|24.761438 / 1796.532154 / 3567.007422|

Totals 1357 queries, 1355 active. Both active sites produce equal-code temporal associations for every selected entry. Thus matching the raw byte alone cannot discriminate the relevant producer; the sole startup query at C is not a recurring update source observation. No attribution of C mismatches to a runtime fault. Every query lacks acquisition ID and clock. This is a temporal snapshot association, not proof of a measured conversion or independent sensor-sample age.

## Corrected publication visibility
For each selected CONSUMER_READ and TCC_CONTROL_IN, choose most recent strictly earlier MAIN_PUBLICATION, or BOOT if no publication has occurred. Check recorded corrected byte, and for CONSUMER_READ additionally the actual observed load. 302/302 actual loads and 301/301 TCC entry values match selected snapshots. All 75 MAIN publications and BOOT are referenced by each kind of observation, with no sequence/clock ordering discrepancy. Two observations of each kind reference BOOT; remaining 300 actual loads and 299 TCC entries reference MAIN publications.

| Observation | Count after first MAIN publication | Latest-publication age min/median/max model ms |
|---|---:|---|
| Actual selected load |300|8.925200 / 27.833462 / 58.787227|
| TCC entry snapshot |299|11.164784 / 24.720907 / 60.424805|

Age is calculated at 16777216 model clocks/s; not conversion age. Nine observations of each kind still show previous requested code after the three stage changes (2,3,4), consistent with recorded publication lag. TCC entry equality is not an actual TCC instruction load. VBAT02 already qualified the 302 selected loads against the contemporaneous corrected byte; new work compares earlier publication snapshots, partitions queries and adds TCC temporal visibility, not new independent native coverage. Non-neutral runtime correction, separate PIT-local result and downstream calculated output remain OPEN. Do not substitute equal-value query matching for producer identity.

## Disposition
Original remote publication recheck at inspection HEAD: 0/9 original paths found; manifest exists. Local archive availability sufficient for retrospective analysis. No change to pending binary publication. No new native run, additive global coverage, firmware, calibration, XDF, common emulator, CI, hardware, other-group or registry changes. Group01/11 handoff documentary, receipt not confirmed.
