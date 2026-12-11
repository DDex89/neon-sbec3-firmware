# B04 four-ROM Reset composition boundary matrix — 2026-12-11

Evidence ID B04-FOUR-COMPOSITION-BOUNDARIES-20261211. Group 04. Documentary/static reconciliation only. Group base bdb9a23c097ef5d67b5ae329f8eaaf662ba12e89; main observed d78d2aadd86b8d3042e30282425c75b705dda7ea. No new CPU16 execution, unique ROM cases, hardware, or timing evidence. Existing successful executions not rerun.

## Pinned ROM identity

All 44 ROM identity rows across the eleven listed reports match these four SHA-256 pins; this is a documentary check of the reports, not a rehash of original ROM bytes in this environment.

| ROM | SHA-256 |
|---|---|
| 05269833AI | 37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd |
| 05269834AJ | 936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3 |
| 05293190AC | f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea |
| 05032017AA | 0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4 |

Ten reports explicitly list all three core pins (30/30 documentary matches). Reset setup states the three pins were checked but does not spell out their values in that report; not counted as three independent matches. All three current main tool blobs match the explicit prior pins: cpu16sim.py 6d3b53e241085d4f686af59a06cb5a3c05315d37, cpu16.py 9da4a5068bda97cd35f7b0f7556c166edeee2085, cpu16_isa.json 7cc7427ae08bd042e4ec007aab8f3458257d5742.

## Evidence and composition limits

Intervals below are start-inclusive/end-exclusive logical PC anchors, not a claim that every byte or every possible path executed. AI/AJ/F shared anchors are taken from exact-ROM reports. G distinct anchors retained. Counts are prior reported outcomes and must not be added as disjoint unique coverage.

| Scope / report | Report Git blob | AI/AJ/F | G | Prior outcomes / continuity |
|---|---|---|---|---|
| reset-retention | 471814318c5abf7d9b2b6c351cbca070d87547bd | isolated | isolated | 96 |
| reset-setup | c5fc1c3cc585984fa1821fa545763407a8e7557c | ends D2F6 | ends D300 | 512 |
| qspi-init | 38f32d7aa7dd3fa31935ef76ab49748f7b6dbcf7 | D2F6–D2FA | D300–D304 | 176 |
| post-qspi | 32831a4c8a7652a2e067abb258ae5b05b493808c | independent SCI and marker slices | independent SCI and marker slices | 320 |
| io-composition | 2d19da339510767ececc7b3a90524e47c1d7b9be | D2FA to warm D538 or cold D458 | D304 to warm D54C or cold D462 | 32 warm, 96 cold-prefix |
| initial-composition | 40430f3d2b12bfff6d460ee834c5767fca0ee2a4 | D08C to warm D538 or cold D458 | D08C to warm D54C or cold D462 | 32 warm, 32 cold-prefix; one CPU/RAM state |
| startup-adc | c4dd1b00600576aed7160cbf10fa7acc4058d92d | D542–D67C | D556–D6B6 | 16 complete, 4 bounded waits; independently seeded |
| startup-temperature | 682e01226986424e221d52fd682f42042d8cf7f4 | D83C–D8D6 | D87A–D914 | 4152 independently seeded |
| aux-temp | 25d76c9852ca6e829da801fef3f582ae95ac8bb7 | D8D6 to call D96E or skip D972 | D914 to call D9AC or skip D9B0 | 2096; 1024 stop before call, 1072 skip |
| tps-baro | c7db406fdf94be38d14d1a473f61f56cea071b59 | D972–D9F6 | D9B0–DA2A | 1280 independently seeded |
| event-init | a82a250d640b5f14b0ea2450c6df4d874fc4584d | AI/AJ D9F6–DA8C; F D9F6–DA92 | DA2A–DAC0 | 4096 independently seeded |

Report filenames are docs/en/b04-four-<scope>-2026-12-10.md through initial ADC and 2026-12-11.md for temperature through event-init.

## Explicit remaining edges before CalcDeadTime

| Gap | AI/AJ/F | G | What remains |
|---|---|---|---|
| E1 | D538–D542 | D54C–D556 | ordinary conditional PCI initialization boundary; no same-instance transition |
| E2 | D67C–D83C | D6B6–D87A | intermediate startup acquisition/output/EEPROM procedures; G extra call and final acquisition remain outside prior ADC slice |
| E3 | D96E–D972 | D9AC–D9B0 | IacResetBaro call-and-return; 1072 prior skip outcomes do not qualify 1024 stopped call cases |

E1 and E3 source anchors checked in AI/F/G bank0 at pinned blobs 11ee87b1dd371da1cf9bb6922b3895cc985c04b7, 0e75dba4e18e598fde263433f114903218c996e6, 09b7d689212daf6cd42c8d53485a6d8fe502b3c0. E1 lines AI 15813–15816, F 16851–16854, G 16319–16322; E3 lines AI 16149–16151, F 17187–17189, G 16666–16668. AJ separate ASM absent; its reported anchors do not independently establish source identity. E2 from published slice boundaries and reported exclusions; individual intervening routine qualification is not established here.

The three numerically adjacent nominal joins temperature→aux, aux-skip→TPS/BARO, and TPS/BARO→event-init are not three proven same-instance joins. Require producer snapshot, consumer entry comparison and continuous execution without fixture replacement. Use prior assertions as regression oracles rather than repeating all isolated matrices. Treat bounded waits as distinct from reaching a terminal checkpoint.

## Next acceptance gate

E1/E3 small scoped gaps first when exact ROMs are available; E2 and cold EEPROM path separately, preserving the exact paired EEPROM requirement. Remaining CalcDeadTime native work uses B04-DEADTIME-STATIC-20261211 (512 mathematical vectors, not ECU runs), then later initialization and continuous warm composition. Group 05 owns common peripheral model; group 01 shared register. No main merge, firmware, calibration, core, CI or hardware changes in this report. B03/B04/S01 OPEN; physical DEFERRED.
