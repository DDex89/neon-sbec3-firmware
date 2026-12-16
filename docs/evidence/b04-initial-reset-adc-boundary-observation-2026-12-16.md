# B04 initial Reset — independent replay and ADC fixture boundary observation

Evidence ID B04-RESET-ADC-BOUNDARY-OBSERVATION-20261216. Group 04. Input 8a3d92dc722b4865846666b510011cbc90114f25. Local Linux CPython 3.13.5, temporary isolated extraction of exact original B04_FOUR_INITIAL_COMPOSITION_REPLAY_2026-12-10(2).zip (25063 bytes, SHA-256 6d101f400229f193e71c505f9fba641df7c635844d4063d673f5230878cbc3d7; CRC 9/9). Four separate owner-supplied 262144-byte ROMs rehashed and matched published AI/AJ/F/G identities. No hardware or EEPROM. Archived code and imports inspected before execution. No source edits to original archive.

## Actual independent replay

Executed unchanged archived main runner with the four exact ROMs. Exit 0, empty stderr. All 75 substantive lines (pins, reused-oracle fingerprints, 64 PASS records, four ROM totals and grand TOTAL) match the historical execution.log. Added the observed exit-code line to replay stdout; resulting complete 22207-byte log is byte-identical to historical original, SHA-256 85c17c6c587aa5491973949b1b6dcba1c084c14c69511ddf35f33842faf2bf57, Git blob 199c186ca740541f1e3dd8d4f0808291f20824dc. Already published in [original recovery directory](b04-initial-composition-original-recovery-2026-12-15/); no duplicate log uploaded. 64/64 repeated cases, 507728 steps, 32 warm and 32 cold prefixes, no new unique coverage.

## New passive endpoint comparison

Replayed the 32 warm cases through the original unchanged case function with a subclass that only retains a reference to the instantiated Bench. No extra CPU step after the original stop; no write to emulated state from observer. All original assertions passed. Repeated 360888 steps, not new coverage. Compared seven selected fields to the independently seeded ADC fixture constructor (exact archived b04_four_startup_adc.py SHA-256 587e6c567d0c7715faf42e9253e99b4dcec85e427fc51476898b866a02b658a5). The selected values are observations of synthetic fixtures, not assertions about physical hardware.

| Field | Matching warm endpoints |
|---|---:|
| Peripheral port selection | 0/32 |
| Peripheral control register | 32/32 |
| Synthesizer register | 32/32 |
| I/O word | 32/32 |
| Reset marker | 32/32 |
| Retained BARO | 0/32 |
| Retained flags (membership in either ADC fixture seed) | 0/32 |

128/224 field comparisons equal; 96 unequal. 0/32 all-seven-field matches. Two distinct full-RAM endpoint digests among the 32 warm histories. ADC fixture start is ten address bytes after the warm stop for each variant; this is an address difference, not ten executed bytes or an instruction count. No intervening execution or state substitution performed. The fixture mismatches demonstrate that independent ADC fixtures cannot be treated as already-continuous Reset trajectories; not a defect finding in stock firmware.

Local full observation JSON: B04_WARM_RESET_ADC_FIXTURE_OBSERVATION_20261216.json, 22067 bytes, SHA-256 f0d6f53e69708edd5d23879d148e52499ad0543f79e18eb47fe40a4ce3fa911d. 32 rows, 32 exact ROM hashes, seven field comparisons per row. This report publishes the aggregate only; JSON not yet remotely published. No new unique CPU trajectory, new device model or full startup claim.

## Shared model dependency

Reviewed group 05 HEAD d7099d8e938b45a3f781cc9eda4cdbd28478ca4f. RESET_MMIO_NATIVE01 report blob 4500e007fd08a81f748ce4ca6aa01a2a1b7119b0: 64 scoped native scenarios, 1361 assertions, synthetic retain/clear policies; excludes live IRQ and multi-transfer physical phase. PARTIAL_LEDGER01 report fd1f9e7397a090520d8d0471ec35e99377083726: 128 scoped cases, 5760 checks, no actual IRQ or hardware timing. These are material progress beyond earlier unit-only event tests but do not establish specific B04 E2.4 peripheral acceptance or equivalence of the stock historical model and group 05 model. Group 04 requires a qualified applicable interface/model identity before asserting that join. Warm Reset-to-ADC continuity OPEN; E2.4–6 OPEN; matched EEPROM and full B03/B04 lifecycle OPEN. No modifications to firmware, calibration, shared model, CI, main or other groups.
