# B04 four-ROM initial Reset composition — 2026-12-10

Evidence ID B04-FOUR-INITIAL-COMPOSITION-20261210. Group 04. Stock main baseline 443f7d9afa8c28fd87615e26b569e6d2b9f24ce8, group baseline f4ece3eff6bc3b4dab7f5c093187d685aa161562. Local Python 3.13.5 CPU16 execution with actual original 262144-byte ROMs. Verified exact core Git blobs cpu16sim.py 6d3b53e241085d4f686af59a06cb5a3c05315d37, cpu16.py 9da4a5068bda97cd35f7b0f7556c166edeee2085, cpu16_isa.json 7cc7427ae08bd042e4ec007aab8f3458257d5742.

| ROM | SHA-256 | Warm | Cold prefix | Instructions |
|---|---|---:|---:|---:|
| 05269833AI | 37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd | 8 | 8 | 126928 |
| 05269834AJ | 936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3 | 8 | 8 | 126960 |
| 05293190AC | f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea | 8 | 8 | 126928 |
| 05032017AA | 0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4 | 8 | 8 | 126912 |
| Total | | 32 | 32 | 507728 |

Actual local execution 64/64, EXIT=0. Two initial RAM patterns x two checksum outcomes x four selected synthetic QSPI response/completion histories x four ROMs. Initial PC D08C; one CPU instance and one RAM state throughout. Five natural checkpoints verify checksum/marker publication, expected ordered setup writes and reset counters, QSPI transfer/poll/error expectations, SCI configuration and I/O configuration. At each checkpoint compare RAM except top 32 stack bytes against expected state; at final boundary compare all RAM against expected marker processing of the verified pre-marker snapshot (including actual stack bytes). Final stack balance, IPL7, unchanged original FLASH, and unchanged supplied bus-register values checked. No forced intermediate jumps or substituted subroutines. Warm stop D538 (AI/AJ/F) or D54C (G); cold stop before EepromReadStartup D458 or D462 respectively.

Totals 47360 checksum reads, 256 RSR reads, 256 bus reads, 96 modeled QSPI transfers, 8288 status polls, 32 expected timeout events, 124896 observed byte writes. Warm path clears upper RAM, including the working QSPI error field, after its intermediate value is checked; cold prefix stops before EEPROM. Synthetic RAM seed is not a snapshot from historical Shutdown/Rekey. No actual QSPI/SCI/ADC peripheral timing, IRQ, EEPROM or First Main execution. The 64 new compositions reuse previous 96 retention, 512 setup, 176 QSPI, 320 disjoint post-QSPI, 128 I/O composition and historical 276 rekey histories without separate reruns; do not sum overlapping instruction slices as independent unique coverage.

## Primary evidence (local, not uploaded in this commit)

- b04_four_initial_composition/b04_four_initial_composition.py — SHA-256 ae31fc0dbdfd392e9d103e33a0676e2e42eae3b8fc1702ea42ab77a179da606a, Git blob 5c1edc817b25f0fbe8460e01adccc35b2bc7fa57.
- B04_FOUR_INITIAL_COMPOSITION_2026-12-10.log — 77 lines, SHA-256 85c17c6c587aa5491973949b1b6dcba1c084c14c69511ddf35f33842faf2bf57, Git blob 199c186ca740541f1e3dd8d4f0808291f20824dc.
- B04_FOUR_INITIAL_COMPOSITION_REPLAY_2026-12-10.zip — SHA-256 6d101f400229f193e71c505f9fba641df7c635844d4063d673f5230878cbc3d7; ZIP CRC passed, nine members, no ROMs. Includes runner, exact three core components, prior setup/I/O/QSPI oracle modules and execution log. User supplies four original ROMs locally.

Next: ordinary post-marker startup for AI/AJ/F/G; compare variant-specific state publication and selected ADC stages without relying on AH alone. Keep full shutdown-to-first-main and matched EEPROM as separate open dependencies. Group 01 owns shared registration, group 05 shared peripheral semantics. No core, firmware, calibration, CI, hardware or shared registry changes. B03/B04/S01 OPEN; physical DEFERRED.
