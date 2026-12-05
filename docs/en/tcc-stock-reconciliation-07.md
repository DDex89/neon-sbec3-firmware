# TCC-07 — stock table content comparison

Date: 2026-12-05. Scope: read-only nominal calibration comparison, no firmware execution or edits. Predecessor: TCC-06 (ebd7d32e6a091f88887868f3365d4091b1f514e8).

## Evidence and method

Five owner-supplied original ROM files recovered from the owner's file library; all five whole-image SHA-256 digests independently recomputed and matched the published roms/README.md manifest. Catalogue blobs match TCC-06 pins. The published 2D format (docs/en/calibration.md, blob 98ad38ad6fc4a1f1779467d064f047869ff2d1be) defines a count, flag, and ordered x/y pairs. For each named table the declared count and complete record length were verified against the original image; multi-point axes were checked for strict ascending order. Compare complete active table records, excluding unused slot padding. No original binaries published.

| ROM | Family | SHA-256 match | Tables checked | Main scalar match vs D | Monitor scalar match vs D | Exact table match vs D |
|---|---|---|---:|---:|---:|---:|
| 05007038 | C | PASS | 4 | 9/10 | 6/10 | 2/4 |
| 05269833AH | D | PASS | 4 | 10/10 | 10/10 | 4/4 |
| 05269833AI | E | PASS | 4 | 10/10 | 10/10 | 4/4 |
| 05293190AC | F | PASS | 4 | 10/10 | 10/10 | 4/4 |
| 05032017AA | G | PASS | 4 | 0/10 | 0/10 | 0/4 |

## Table content

| Table | C vs D | E vs D | F vs D | G vs D |
|---|---|---|---|---|
| Hold maximum | axis and values differ | identical | identical | different |
| Hold minimum | identical | identical | identical | values differ |
| Apply maximum | axis and values differ | identical | identical | different |
| Apply minimum | identical | identical | identical | values differ |

20/20 table records, 52 point pairs, 144 active record bytes, 20/20 declared geometry and unsigned-format checks PASS. D/E/F share all four active table records; C shares the two minimum records only. G is distinct. Physical unit conversions and application are not inferred from these raw values.

## Scalar reconciliation

100 catalogue scalar entries (50 previously compared control entries and 50 additional monitor entries). Corrected earlier informal C/D monitor tally from 5/10 to 6/10 using automatic named value comparison. The four differing monitor entries are TccRatioStableBand, TccThrottleMin, TccRatioDropMin, and TccTestDelay. This is a catalogue comparison, not new independent scalar binary validation or monitor execution.

## Disposition

CLOSED for the five-ROM, twenty-table content comparison and catalogue scalar reconciliation only. A/B second diagnostic identity, additional ROM variants, factory applicability, physical units and full dynamic/physical qualification remain OPEN. No new CPU16/HC11 execution, no source/FLASH/calibration/XDF/CI/hardware changes. Existing evidence counts not incremented.
