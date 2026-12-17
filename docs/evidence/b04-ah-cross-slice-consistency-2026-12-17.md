# B04 AH — cross-slice consistency of historical startup observations

Evidence ID B04-AH-CROSS-SLICE-CONSISTENCY-20261217. Group 04, input f2ca39a3772eac46507cd882caded9f427aeca78. New executed JavaScript documentary analysis of the three complete published [rendered log copies](b04-ah-rendered-log-recovery-2026-12-17/README.md). Not a new CPU execution, raw-log authentication or independently derived firmware oracle. The candidate relations were inferred from the log schema and observed values, then evaluated exhaustively over the published rows. An initial exploratory assumption of identical ECT/VBAT pairing for every seed was rejected; actual per-seed pair schedules used below.

## Results

| Check | Pass / evaluated |
|---|---:|
| ECT-to-coolant output equality across four seeds, grouped by ECT | 256/256 |
| VBAT-to-deadtime output equality across four seeds, grouped by VBAT | 256/256 |
| Per-seed paired sample schedule | 1024/1024 |
| Timer flag schedule and recorded write/step counts | 1024/1024 |
| Pre-main wait boundary equations | 24/24 |
| TCNT polling/endpoint/step equations | 80/80 |
| SLOCK polling/watchdog/endpoint/step equations | 32/32 |
| Final composition entry and NV value | 48/48 |
| Isolated-to-composed TCNT/SLOCK step difference, profile 1 to 2 | 16/16 |
| Same comparison, profile 2 to 3 | 16/16 |
| Final composition wait endpoints and NV | 8/8 |
| Total (overlapping documentary comparisons) | 2784/2784 |

Unique fixture keys equal the row count for every inspected subset (1024 pre-main, 1024 timer, 24 pre-main waits, 80 TCNT, 32 SLOCK, 56 final). Battery-based regrouping of the same pre-main rows also yields 1024 unique keys. For each seed index i=0..3 (00/55/AA/FF), ECT enumerates all bytes and VBAT=(ECT*(2*i+1)+67*i) mod 256. This gives marginal full-byte coverage, not a 256x256 Cartesian grid. Timer second flag byte=(73*first+seed) mod 256; every selected record reports 10 writes and 11 steps.

For the selected pre-main wait, successful delays d<=5000 yield polls=d, remaining=5001-d, steps=12+3*d; the two expiration settings (5001 and None) report 5000 polls, remaining 0, 15014 steps. TCNT successful fixtures report d polls and 2*d+1 steps, timeout control 32 polls/64 steps. SLOCK successful fixtures report d polls, d-1 watchdog calls and 1+k*(d-1) steps, bounded wait 16 polls, 16 calls, 16*k steps; k=42 for clock 00 and 69 for 40. These are observed arithmetic relationships, not hardware timing or guaranteed behavior outside the sample.

## Cross-slice incremental consistency

The final composition has three successful combined delay profiles per seed and NV variant (TCNT/SLOCK: 1/1, 2/2, 17/8). All 48 recorded entry rows have the expected selected NV value by variant (0064, 9C3F, 9C40, repeated seed byte). For each of 16 seed/variant groups, compare the difference in reported composed steps between profiles with the sum of corresponding isolated TCNT and SLOCK step differences, choosing clock class from seed bit 6. All 32 comparisons agree.

| Seed | Profile 1->2 | Profile 2->3 |
|---|---:|---:|
| 00, AA | 44 | 282 |
| 55, FF | 71 | 444 |

This supports incremental accounting consistency between the historical slices. Multiple input fields change between profiles; equality does not identify causality or prove full state continuity. It does not establish an absolute cycle model, physical timing, or independent execution of Main. Four TCNT waits and four SLOCK waits retain their distinct stop classifications. Final entry 48/48 refers to historical checkpoint arrivals, not executed First Main.

## Remaining gates

Group 05 latest observed HEAD 9592870ef296d07c985f8f60faf1d6e79ed0fcf9; comparison against 0262ef4d471056922ae2cbb7f320495cc5fda417 showed two new commits in coordinator IARB material. Changed-path review only, no newly demonstrated ADC/QSPI contract; do not claim exhaustive dependency qualification. Local Git CLI cannot resolve github.com in this environment; connector read/write works. Title-based Project/Library search for AH runner and paired EEPROM did not identify the needed original payloads; no conclusion about Windows directories or nested archives not accessible here. Original AH runners/raw identities and paired EEPROM OPEN. Warm ADC complete 0/32, E2.4 0/16, full lifecycle OPEN. No new native coverage or firmware/calibration/model/CI/main writes. Group 01 registration candidate.
