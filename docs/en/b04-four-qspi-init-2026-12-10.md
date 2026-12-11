# B04 four-ROM QSPI startup call — 2026-12-10

Evidence ID B04-FOUR-QSPI-INIT-20261210. Group 04. Stock baseline 443f7d9afa8c28fd87615e26b569e6d2b9f24ce8; group baseline 92f3a890921cddb491fc2091e1945b44db7cb79e. Local Python 3.13.5 instruction-model execution. Exact original 262144-byte ROMs, verified SHA-256 against pinned manifest. CPU16 model 6d3b53e241085d4f686af59a06cb5a3c05315d37, decoder 9da4a5068bda97cd35f7b0f7556c166edeee2085 and ISA 7cc7427ae08bd042e4ec007aab8f3458257d5742 verified at execution.

| ROM | SHA-256 | Cases | Steps | Caller slice |
|---|---|---:|---:|---|
| 05269833AI | 37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd | 44 | 12053 | D2F6–D2FA |
| 05269834AJ | 936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3 | 44 | 12053 | D2F6–D2FA |
| 05293190AC | f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea | 44 | 12053 | D2F6–D2FA |
| 05032017AA | 0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4 | 44 | 12053 | D300–D304 |
| Total | | 176 | 48212 | |

Actual local execution exit 0. Per ROM 32 supplied status cases (all low-nibble values, two high-nibble patterns) plus 12 selected completion/timeout controls; 64 modeled transfers, 3454 status polls, seven expected timeout events per ROM. Aggregate 256 transfers, 13816 polls, 28 expected timeout events. Exact caller and subroutine entry verified against binary; G uses its own offsets. Expected ordered transfer descriptors, bounded polling, error flag, unchanged non-stack RAM other than expected error flag, FLASH, stack and IPL7 checked. Synthetic status/receive contents and flat registers only; no actual QSPI bus, hardware timing, asynchronous interrupts or EEPROM persistence. No modification to ROM, common core, hardware, calibration, CI or shared registry. No full Reset trajectory: starts at supplied state immediately before QspiDeviceInit and stops on its normal return to caller. SCI/ADC configuration, marker consumption and complete startup remain OPEN.

Prior AH 268/268 QSPI slice (local report B04_AH_QSPI_INIT_2026-12-09.md), four-ROM 512 setup cases, 96 retained-RAM cases and 276 historical rekey cases reused; no separate reruns. These 176 cases are new selected variant-specific compositions, not exhaustive 256-byte status matrices per variant, not complete startup trajectories.

Source review: AI bank3 blob 29fe9b1f7ec32454fbeefdb1246f93ae70df9073, F 8e0db914deeb5d256dc0da6c6593adc5f485bb3d, G 1c4fb59474310f1df0a456acecb80b0aa0148c67. Equates AI bcdcd15d17282e565c800ff334c6d207d462966a, F fb259ec6b004d28a7f29257724cea95f4378364d, G 29c315e1187350a73b698be22009bad88bf3827e. AJ independently executed from exact binary, not assumed equivalent from source.

## Local evidence, not yet uploaded

- b04_four_qspi/b04_four_qspi.py, SHA-256 b9f3f54d66d2752355ace223742cbfab4f8ce5912a2b2681c736b9a91b88edd5, Git blob c86bbccd616c6a16514fe3908b51d61b192545f7.
- B04_FOUR_QSPI_2026-12-10.log, SHA-256 d6667ac99388653929092b3a9203e950473bd3a17560bf5c3d30d809054c9925, Git blob 03ba575d1c53a2f758d00f07b05c8c1db8f9393b.

Runner with the three exact pinned model files and four private ROM paths (AI AJ F G) reproduces this local test. Only documentary registration in this commit. No ROM published. Group 01 owns common registry; group 05 owns shared peripheral semantics. Next: ordinary post-QSPI SCI/ADC configuration and marker consumption. B03/B04/S01 OPEN; physical DEFERRED.
