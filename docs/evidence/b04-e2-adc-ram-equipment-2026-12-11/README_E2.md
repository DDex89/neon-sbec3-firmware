# B04 E2 isolated nominal acquisition, RAM and equipment tests

Evidence ID: B04-E2-ADC-RAM-EQUIPMENT-20261211. Main/group baseline 63ba990f49e9b4ff2ab442194bfa5e9a4e478bea. Python 3.13.5; original AI/AJ/F/G 256 KiB ROMs identified by the exact SHA-256 pins in both runners. The three core blobs are pinned and checked in each execution.

| Slice | AI/AJ/F start–exclusive stop | G start–exclusive stop | Expected outcomes | Instructions |
|---|---|---|---:|---:|
| final ADC | D6A6–D6D2 | D6E4–D710 | 4096 complete + 16 bounded waits | 64864 |
| RAM | D758–D7D8 | D796–D816 | 4096 | 146656 |
| equipment | D7D8–D814 | D816–D852 | 4096 | 106496 |

Three actual processes EXIT=0, 12304 unique row keys, 318016 retired instructions, no failures or repeats. ADC: every raw byte at four seeds per ROM, four paired synthetic poll delays (0/1/3/7 unsuccessful polls), plus 16 held controls with 16 polls. The ADC shadow model checks command, completion-before-result, ordered I/O reads and writes, full non-stack RAM and FLASH. No physical ADC timing or output claim. The other two slices admit ROM/RAM only, compare full RAM outside the upper 32 stack bytes, check stack balance/IPL7 and unchanged FLASH. RAM matrix pairs every byte with a bijective flag seed (not full Cartesian); equipment pairs every first flag byte with a second byte at each seed. Exact original option bytes used, including the F-specific conditional gate; no modified calibration or real vehicle configuration inferred. Equipment native call and return verified before EEPROM. AJ is executed from the original binary. AI/F/G source bank0 blobs 11ee87b1dd371da1cf9bb6922b3895cc985c04b7 / 0e75dba4e18e598fde263433f114903218c996e6 / 09b7d689212daf6cd42c8d53485a6d8fe502b3c0 reviewed.

## Reproduction
Verify SHA256SUMS_E2.txt, then provide the four exact original private ROM paths to each runner. No ROM included.

```sh
python3 b04_e2_adc_equipment.py adc PATH_AI PATH_AJ PATH_F PATH_G
python3 b04_e2_adc_equipment.py equipment PATH_AI PATH_AJ PATH_F PATH_G
python3 b04_e2_ram.py PATH_AI PATH_AJ PATH_F PATH_G
```

Only replay when technically justified. These are separate independently seeded slices, not continuous Reset. E2 remains OPEN: G-specific preceding call, optional acquisition gate (stock skip in these four ROMs, not executed here), intervening peripheral sequence and EEPROM-dependent portion remain unqualified here. E1/E3/CalcDeadTime prior outcomes reused without rerun. B03/B04/S01 OPEN; physical DEFERRED. No firmware, calibration, core, CI, or common registry changes. Group 01 owns integration and registration.
