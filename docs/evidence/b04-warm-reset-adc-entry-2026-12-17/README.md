# B04 — Warm Reset to ADC entry continuous bridge

Evidence ID B04-WARM-RESET-ADC-ENTRY-20261217. Group 04. Initial branch 3c1f45f4a14fbbfa8d4287019b18fc1a8aeddf5f. Local CPython 3.13.5. Exact original initial-composition archive (SHA-256 6d101f400229f193e71c505f9fba641df7c635844d4063d673f5230878cbc3d7) supplied the unchanged historical CPU model and runner. Original AI/AJ/F/G image hashes rechecked against the runner's manifest; all match. The observer retains the actual CPU instance created by the historical warm case, verifies the original endpoint and continues from its current PC to the existing ADC fixture entry, using the original access guard unchanged. No new peripheral response, no RAM or register reseed, no intermediate forced jump.

| ROM | Same-instance arrivals at ADC entry | Additional completed instructions |
|---|---:|---:|
| 05269833AI | 8/8 | 8 |
| 05269834AJ | 8/8 | 8 |
| 05293190AC | 8/8 | 8 |
| 05032017AA | 8/8 | 352 |
| Total | 32/32 | 376 |

Historical prefix replay: 360888 instructions, no additive credit. All 32 step counts and all 32 RAM SHA-256 values match the prior observation JSON. All 32 preserve original FLASH and stack pointer at the new endpoint. Counter delta 376, 376 completed steps, no exceptions. AI/AJ/F: one step per case, zero changed RAM bytes and zero recorded write events. G: 44 steps per case, seven changed RAM bytes and 15 recorded byte-write events per case; all eight G arrivals complete. These counts describe the offline model, not hardware timing or silicon behavior. Arrival at ADC entry does not mean that ADC acquisition ran or that the previous separately seeded ADC fixture is equivalent.

Primary archive [B04_WARM_RESET_ADC_ENTRY_20261217.zip](B04_WARM_RESET_ADC_ENTRY_20261217.zip), 4227 bytes, SHA-256 2625c42f725b642ef47e785b02ecd89fb70109f4437d947de2bbe2c4856ae8ab, Git blob e72693420d8d40feabca95e4c5c31b4d1f03a22d. Five members, ZIP CRC clean. Original container published at 541ff930789d32b3a4b933ca57f7830d0038275a; remote base64 content exactly matches the transferred original bytes. Member SHA-256 manifest included.

Scope: selected warm synthetic input histories, exact stock images, same-instance continuous arrival at ADC entry only. ADC acquisition from this retained state remains OPEN, as do cold EEPROM-dependent continuation, E2.4–6 and full lifecycle. No firmware, calibration, common model, CI, main or other group modifications. Group 01 registration candidate; no central registry write or direct message delivery claimed.
