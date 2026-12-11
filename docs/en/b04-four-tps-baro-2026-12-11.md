# B04 four-ROM startup charge target, TPS and BARO — 2026-12-11

Evidence ID B04-FOUR-TPS-BARO-20261211. Group 04. Main reviewed ff8f9b5327ed5ec8ecf6418742921032935b0592; group starting commit 9ce6962154c2805321fc6560e9cab18d6ce4de5c. Actual local Python 3.13.5 instruction-model execution with exact original 262144-byte ROMs. Verified core blobs cpu16sim.py 6d3b53e241085d4f686af59a06cb5a3c05315d37, cpu16.py 9da4a5068bda97cd35f7b0f7556c166edeee2085 and cpu16_isa.json 7cc7427ae08bd042e4ec007aab8f3458257d5742.

| ROM | SHA-256 | Cases | Instructions |
|---|---|---:|---:|
| 05269833AI | 37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd | 320 | 27575 |
| 05269834AJ | 936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3 | 320 | 27575 |
| 05293190AC | f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea | 320 | 27575 |
| 05032017AA | 0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4 | 320 | 26295 |
| Total | | 1280 | 109020 |

One actual local process EXIT=0, no failed cases or reruns. Each ROM: 256 paired temperature/TPS/closed/BARO cases covering every battery temperature byte, plus 64 paired boundary combinations (eight TPS raw x eight closed seed values). Not full Cartesian coverage of all four inputs. Actual caller executes ChargeTargetCalc and original Lookup2D once per case; 1280 each. Independently calculated interpolation, selected starting publications, full RAM outside top 32 stack bytes, unchanged FLASH, stack balance and IPL7 checked. Address guard permits ROM/RAM reads and RAM writes only. Starts D972 and stops D9F6 for AI/AJ/F; G D9B0–DA2A. Supplied state after IacResetBaro call-or-skip boundary; that routine not executed here. No complete startup trajectory.

Exact charge curve points all four: (110,239),(128,233),(143,228),(158,223),(171,218). Stock offset AI/AJ/F 4, G 0, max offset 7, floor 211; observed stock output ranges 214..235 vs 218..239. Initial PurgeStartRamp 5 vs 128, period-count 1250 all four. Digital codes, not physical voltage, pressure or actuator behavior. TPS result checks agree on selected cases: 44 total old-byte wrap cases, 48 admitted raw-byte wrap cases, 860 positive-above-closed outcomes. No alteration of ROM or calibration. All four have 160 supplied low BARO cases; AI/AJ/F change 160 each, G changes none on this slice. AI/AJ/F selected tail bytes 650c7880b40075f06a0c. G exact binary reaches DA2A immediately after TPS publication; targeted bank0 source re-read at lines 16705 onward confirms DA2A is the next event-layout gate, not a BARO check. An inconsistent initial broad source excerpt was resolved by targeted re-read; no actual source/binary mismatch claimed. No conclusion about other G BARO producers.

Bank0 blobs AI 11ee87b1dd371da1cf9bb6922b3895cc985c04b7, F 0e75dba4e18e598fde263433f114903218c996e6, G 09b7d689212daf6cd42c8d53485a6d8fe502b3c0. Bank2 AI 9b699e53e3c8c1a55ca521d9674bff7bfeb7d6d3, F ed73be48b05a050e275c65a268cad0921046d3e1, G 214d9156b12e4bf49ecfe1a6cd75982e1622c85a. AJ exact binary executed independently. Prior AH 65792 TPS/charge cases and four-ROM 2096 auxiliary-temperature cases reused without separate reruns; no global unique coverage aggregate. No hardware, EEPROM, interrupt, timing, firmware/core/calibration/CI or common registry changes.

## Primary evidence (local, not uploaded in this commit)

- b04_four_tps_baro/b04_four_tps_baro.py SHA-256 70af9ee7db7f5327624c431a9a1fb5113704cb40f253e08893786e1208e2ae0f; Git blob 9fdd60fb669e137279bc3c329dd62a8edebf48ef.
- B04_FOUR_TPS_BARO_2026-12-11.log SHA-256 889ca2212c59273c31450e17a65073572d0f6300a20fc6818eac0e45195e1a5c; Git blob 9185bce541bfbdfa1209f341861063e5c9d1a3c2; 1298 lines; EXIT=0.
- AI/AJ/F outcome digest (same selected tuple ordering): a0979f1203575bf6ca99f9dae8abde9e440c926952bd533e981f223fc9eb633a. G: 179faaea72e9f9941ec3d7c8393c40932ed9ef4fa13455d78eaccb748cabd01f.

Replay: python b04_four_tps_baro.py PATH_AI PATH_AJ PATH_F PATH_G, with the three exact core files alongside runner. No ROMs published. Next ordinary event initialization and remaining startup procedures; qualify IacResetBaro separately, and do not conflate independent slices with a continuous Reset. Group 01 owns central registry; group 05 shared peripheral model. B03/B04/S01 OPEN; physical DEFERRED.
