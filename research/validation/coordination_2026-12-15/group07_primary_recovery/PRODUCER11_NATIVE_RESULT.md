# PRODUCER11 — native ADC result read to raw / working MAP and TPS

2026-12-18. **NATIVE_PRODUCER11_SCOPED_PASS; INDEPENDENT_PRODUCER11_PASS.** Exact original 05269854 offline CPU16 model. This is one additional cloud-native execution of the existing ordinary 800 RPM / 8.6 model-second trajectory, not a new unique profile or physical test.

## Reproducible provenance

- Original archive `07_PRODUCER11_20261218_065147_163127.zip`, 357835 bytes, SHA-256 `2f249fed34bd199b88efbce07796c50989c8c10a7f26920dbae00a071696dbcf`, Git blob `aadefb6b97f5746d58144ef3d9fddbba5c533738`. CRC 8/8, complete payload SHA-256 manifest 7/7.
- Stock observer commit 233636f88f2fba9e3355f5e9b006328771c23826, runner blob cddaf6db38c295044f1b027e78876ccee2582eb4, SHA-256 8312908c4629fbae45449025c12750488bdac41bbb7f9479120def00a0068d39.
- Linux CPython 3.12.16. All nine actual dependency files retrieved at historical commit c1c27611af370f5a1e6a0342215c2caac6e066d6, byte-reconstructed locally from GitHub and independently rehashed as Git blobs. Exact 131072-byte ROM retrieved from recore-sbec3 rev 93e9658ba48077c5a859d703110e9eca15de09ad, blob e61e8c99813e95d2cfb4c8327c58bb2922fd01d0; independently rehashed SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38. The local runner uses these pinned bytes, not current main nor a fabricated checkout. All 20/20 selected instructions decoded from original ROM; report contains operand forms and machine bytes.
- Active scenario uses same input codes, exact source pins, strict division halt, old FilterWord and selected consumer observer, plus passive producer observation. ADC read calls delegate once; no artificial acquisition, no state forcing, no source/model modification, no extra bus reads for inspection. Zero CAM errors/division overflows.
- Inherited host tests 23/23 + 10/10 PASS; new producer audit negative tests 7/7 reject altered observations. No host check counted as CPU execution.

## Reproduction against the previous Windows evidence

| Export | Comparison with actual CONSUMER10 original |
|---|---|
| trace.csv (2624 rows) | Exact byte match |
| maptps07_observations.json | Identical after CRLF-to-LF normalization only |
| consumer10_observations.json | Identical after CRLF-to-LF normalization only |

JSON difference is Windows versus Linux text newline representation, not a value mismatch. Inherited 280 filter, 340 coefficient and 5489 consumer observations not recounted. Source, ROM, nine pins, boot clock, schedule, trace event histogram, consumer counts and site counts match prior.

## New positive evidence

6076 selected records, 15/20 selected sites, 14/14 required sites. 1178 actual result reads (720 channel 6, 458 channel 0) include nested fixture query with requested digital code matching returned byte and destination register. All acquisition/complete fields deliberately null. 1898 observed watched-address byte writes, all post-write memory values agree. Independent reviewer matched 24251 before-instruction snapshots to the latest earlier observed write for the five watched addresses; repeated snapshots not independent test cases.

| Direct path | Observations |
|---|---:|
| 04946 -> 0494A: result channel 0 → RAM 033E | 229/229 |
| 10F74 -> 10F78: result channel 6 → raw TPS 031A | 720/720 |
| 11ADC: working TPS 032F equals sampled raw TPS 031A | 720/720 |
| 12412 → 1244C/12450/12452 → 12454/12458 → 1246A: normal MAP path, result channel 0 + previous raw → average → RawScaleF4 → working MAP 032B | 229/229 |

MAP normal path: independently check integer floor((current result byte + RAM 033E)/2), then RawScaleF4 inclusive saturation formula min(255,floor((244 * averaged_code + 5596)/256)), then exact RAM publication. The observed values are **digital codes**, not pressure. No limp substitution (12446 zero visits), no secondary average path (1245E/12460/12464/12466 zero visits). No extrapolation to saturation, fault handling or optional smoothing modes.

| MAP ADC result code | Published working code | Count |
|---:|---:|---:|
|55|74|77|
|77|95|109|
|95|112|43|

| TPS raw code | Working code | Count |
|---:|---:|---:|
|35|35|134|
|40|40|344|
|65|65|242|

Watch census in active episode: 031A at 10F78 (720), 032F at 11ADC (720), 032B at 1246A (229), 033E at 0494A (229), 033F none. Excludes boot, does not claim a full firmware writer census, and does not establish what a physical voltage corresponds to. CONSUMER10 already verified the subsequent relative TPS publication and actual selected MAP/TPS reads and history comparisons.

## Remaining gates / disposition

Selected ADC model read-to-RAM producer, normal MAP scaling and raw-to-working TPS observation now demonstrated in the same combined scenario as the history/filter and consumers. This does not model or identify a conversion acquisition/completion event (#16); no actual electrical sensor or physical time qualification. TPS learned baseline lifecycle remains a Group03 dependency. IAC07 qualified incident provenance remains Group05 dependency (#14); no repeat. Five gear-dependent CONSUMER10 locations and five nonexecuted PRODUCER11 locations remain explicitly not observed. No hardware, firmware, calibration, XDF, shared emulator or CI edits. One cloud-native run, no new unique scenario, zero additive global coverage.

Reproduce read-only audit from this directory:
```sh
python audit_producer11.py originals/07_PRODUCER11_20261218_065147_163127.zip originals/07_CONSUMER10_20261217_215413_897580.zip
```
Runner's `--pinned-local <pinned-files-root> <output-dir>` accepts the nine exact source paths and `05269854.bin`, checks all blob IDs and ROM SHA-256 before execution. Default standalone owner launcher can use the Git source/recovered ROM path; that route was not executed for PRODUCER11. Avoid running just to reproduce the already-admitted trajectory unless needed.
