# CAL-DISCOVERY-19 — bounded lookup expansion and computed descriptors

2026-12-05. Source pin a5b2fd112c8242f75d8d08d533f2f52632894d05. Reuse CAL-DISCOVERY-18. Original private FLASH re-fetched at the same blob e61e8c99813e95d2cfb4c8327c58bb2922fd01d0, length 131072; prior independently verified SHA-256 reused, not freshly recomputed in this session.

## Discovery

Two-bank bounded symbolic predecessor scan of 340 JSR Lookup2D/Rev/3D/Norm sites (189 bank0,151 bank1). Compare 14-instruction call-barrier walk with 30-instruction walk allowing only reviewed EepromReadByte crossings. Local source graph, no data fallthrough, per-call 25000 state cap not reached. 36 calls have multiple immediate pointer candidates (20 bank0,16 bank1); seven have none (3/4). Two 403E witnesses reused. Additional four pointers at 107B0 (2210,221C,2234,223C) recovered from the longer speed-control branch chain; alternate known 2228/2244 retained. This is not an exhaustive decoded CFG or new CPU16 execution.

Seven unresolved symbolic sites reviewed individually:
- 08CF0 O2ResetStart: four descriptor pairs at bank0 86CC..86DB, E=0,4,8,12; targets 1224/122C/1286/128E, RAM destinations 0545/0542/0546/0547.
- 09892 O2SwitchState: Y descriptor base 8714 or 878C supplied by O2DownTrim/O2UpTrim. Offsets 20/22 choose four curves 1204/120C/1214/121C. Source branch scope: Y saved/restored on intervening paths, O2FlexOffset no Y/YK write, normal stack and control flow assumed. Condition $0542 nonzero, switch-state bit selects pointer. One-point stock curves all [FF,00]; distinct addresses retained.
- 0A82C Sub_0A802: descriptor A7F2, offsets 0,2,8,10 selected by input/drive gates; targets 1F22/1F18/1F36/1F2C. First two already inventoried, last two new.
- 10ABA and 10ACC SpeedCtlSpeedError: caller X immediate 2266 or 2256, caller frame Y+2 receives 225E or 224E; ClampSigned8 uses D and CCR, no X/XK write. First lookup uses initial X, then LDX Y+2 selects second pointer.
- 1C230 and 1C266 O2SparkTrimCalc: bank1 descriptor 1C16C four words 1A50/1A5E/1A6C/1A7A, index selected by drive state and sign. Both sites share domain. Stock gating and conditional source reachability, not proof of active trim.

[Machine-readable manifest](05269854-calibration-discovery-19.json), commit 99cf093b483e0ecee4280d6ceabf3c956108c44f. Ten exact call addresses independently identified from source neighborhoods and ROM opcode FA00E400. 22 additional distinct 2D table headers and bytes (142 bytes total); all x axes strictly ascending, flags 20/80, no pairwise overlaps or overlap with earlier 319 regular/45 curated spans or 696 candidate scalar spans. Known union 320->342, not total coverage. Identical curves at separate addresses not merged. All recovered axes/outputs remain raw unless independently qualified.

## Remaining pressure candidates (26)

Reuse CAL-SCALARS-16 raw bytes and source contexts. Domain review, not physical kPa qualification.

| Addresses | Digital domain / operation |
|---|---|
| 1474/1475/1481, 12DE/12DF/12E0 | SelectCell3x3 MAP low/high/hysteresis, frame Y+09/0B/0D; saturating +/- hysteresis, actual MAP compared |
| 2955/2969/0F5A/11BC/13B9/3DCB/3DCC | vacuum domain RAM 0324, produced as max(BARO-MAP,0) in ReadMap, bank1 lines 3385–3391; 3DCB/3DCC selected by BARO vs 3DCA |
| 0655/0657 | WOT/part-throttle fuel pressure offsets subtracted via CalcFuelPulse; raw count offset, not absolute pressure |
| 0EBD/0F5E | rise/drop versus RAM 0329 baseline; baseline may be deliberately adjusted, not necessarily previous instantaneous MAP |
| 11B3 | O2 memory selector boundary addition before MAP compare; byte wrap not saturated in shown path |
| 1CCA/1CCF | knock band MAP threshold base and conditional addition; raw counts, byte wrap not saturated |
| 1DBB/1DBC | learned idle MAP bounds on RAM 0031, including BARO-derived initial estimate and Blend16 output |
| 26AC | falling MAP delta only: SBA, BCC to alternate rising threshold 26AE; NEGA then compare 26AC. Do not label as symmetric threshold |
| 244B | MAP baseline delta with signed BPL/NEGA byte operation; full-range modulo ambiguity, not general unsigned absolute difference |
| 3DD9 | pre-RawScaleF4 limp estimate adder, saturated at FF; not the post-scale MAP domain |
| 3D87 | magnitude of RawScaleF4-derived sample minus BARO in cam monitor, not absolute MAP minimum |

Prior 16 plus these 26 = all 42 pressure candidates digitally classified; physical scale/offset or final unit disposition still open. 3DD9 is pre-scale (RawScaleF4 multiplies by F4 and adds 15DC, saturation on carry), so no universal pressure conversion.

## Six RPM word threshold qualifications

SelectCell3x3 (bank0 lines 18823 ff) compares CPD >EngineRpm,Z with low/high words at Y+0E/10 and +/- hysteresis at Y+12; callers EventCellSelect and O2CellSelect3x3 push the respective D,E,Y words before the three MAP parameters. Exact stock raw values from CAL-SCALARS-16; existing rpmw X/8 conversion reused.

| Address | Meaning | Raw | rpm |
|---|---|---:|---:|
| 1470 | Event low | 7424 | 928 |
| 1472 | Event high | 16128 | 2016 |
| 1482 | Event hysteresis | 160 | 20 |
| 12D8 | O2 low | 11200 | 1400 |
| 12DA | O2 high | 14400 | 1800 |
| 12DC | O2 hysteresis | 512 | 64 |

61/194 previously annotated or now source-qualified, 42 raw pressure domains with final unit disposition pending, 91 other residual candidates. 133 remain for final unit disposition. No changes to annotation dictionary or published/research XDF in this pass.

## Isolated generator candidate

[research_caltables_05269854.py](../../tools/research_caltables_05269854.py), commit 5400f1d0486f97f00a60b87f6f8e35c8e3928a3f, derived from stock caltables blob 53709f057d1cecdc724b26df5895f0996af96619. Exact SHA-256 gate, manifest byte and call checks, only explicitly recovered pointer additions; by_call maps sets, resolve_rows withholds inverse-scale labels for ambiguous or multiple represented sources. Unknown inputs deliberately not inferred for restored pointers. This does not prove complete source_of provenance or all inferred INPUT_UNITS. CLI scratch-only output under out/research, no overwrite. No native execution of candidate, xdf.py, xdfcheck.py or TunerPro. Local git ls-remote failed DNS (github.com unavailable); connector read/write worked. Next run exact-ROM generator/checker and compare actual emitted addresses/axes with union342 and curated121, verify negative controls, inspect all residual format and computed-reference gaps, then complete scalar units. No ASM/FLASH/calibration values/published XDF/canonical generator/CI/hardware changes. S01 OPEN.
