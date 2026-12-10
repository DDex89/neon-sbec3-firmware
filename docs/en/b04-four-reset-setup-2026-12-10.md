# B04 four-ROM Reset setup — 2026-12-10

Evidence ID B04-FOUR-RESET-SETUP-20261210. Stock baseline 443f7d9afa8c28fd87615e26b569e6d2b9f24ce8, group baseline 6f423235dc8b54ebbae300eac968cf5c2d854b18. Original 256 KiB ROMs verified against manifest; Python 3.13.5, three pinned CPU16 blobs checked.

| ROM | SHA-256 | Passed | Instructions | Stop |
|---|---|---:|---:|---|
| 05269833AI | 37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd | 128 | 30400 | D2F6 |
| 05269834AJ | 936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3 | 128 | 30656 | D2F6 |
| 05293190AC | f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea | 128 | 30400 | D2F6 |
| 05032017AA | 0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4 | 128 | 30656 | D300 |
| Total | | 512 | 122112 | |

Continuous D0EE to the call of QspiDeviceInit; 111 ordered flat-register byte writes per case (56832 total), four RSR reads per case (2048 total). 16 upper RSR masks x two supplied markers x two PACTL input states x two paired initial counter patterns and lower RSR nibbles. Ordered expected writes, flags, stack, IPL7 and unchanged FLASH checked. No QSPI device transfer, EEPROM, IRQ execution or actual First Main. Synthetic starting state, not a continuation of earlier retained-RAM histories.

Reset counter code: exact 72-byte identity, SHA-256 6a52cbceda040b1f9c3eee7a9b2804ad32d9e3be70ab710e23e5c976918bf54f, AH D26C:D2B4, AI/AJ/F D1B8:D200, G D1C2:D20A (exclusive end). Reuse prior AH 4160 counter tests without new coverage credit; 512 new setup compositions are not exhaustive counter matrices per ROM. Earlier 276 rekey and 96 retained-RAM results reused, not rerun.

| Register | AI | AJ | F | G |
|---|---|---|---|---|
| CSBAR1 | 0400 | 0400 | 0400 | 0400 |
| CSORBT | 6830 | 6830 | 6830 | 6BB0 |
| TCTL2 | 29 | A9 | 29 | A9 |
| TMSK1 | 07 | 87 | 07 | 87 |
| IoIrqEnable | 0803 | 0803 | 0803 | 0003 |

G SystemFlags945/EepromFlags offsets 0947/094C vs 0945/094A on AI/AJ/F. Exact stock options used, no patching. AJ separate bank0 source not available at expected path; exact binary verified. Physical and peripheral timing qualification deferred.

## Execution provenance

Three successive local processes, not one clean aggregate run. First completed AI and AJ (256 cases) then stopped on a mistyped 61-character F digest; corrected against ROM manifest. Second completed F (128 cases) then stopped on the first G fixture assertion because it used AI/F RAM offsets; G offsets independently confirmed in its equates and corrected. Third completed G (128 cases), exit 0. First two exits 1. Previously successful cases not rerun. No target failure inferred from these two fixture errors.

Final consolidated replay runner: [tools/b04_four_setup.py](https://github.com/DDex89/neon-sbec3-firmware/blob/a208faae42fb86126707e0b9b30d00c758d46557/tools/b04_four_setup.py), Git blob 51e6013ab1e2a159957e22cbcb5e025d8c65fd91, SHA-256 d51ec4a2634694a96c89e2f0e7cd98ec5c198c04e4fdc4a37d3bf4ae7ffb0571. Remote readback matches final local version used for G. AI/AJ ran the initial version, F the intermediate version; their checks are unchanged in the final version. Full four-ROM execution of the final version not performed.

Local original artifacts (not yet uploaded):
- initial runner b04_four_setup_initial.py, SHA-256 1f15a6ad9499b6b03664bc0c8bc24374e2b220004775b254564059d29b370b86.
- intermediate runner b04_four_setup_fg.py, SHA-256 2b451c2477c18eaf33c67460badf229b7c3602d7871ada8ae60384295b2afb09.
- B04_FOUR_RESET_SETUP_INITIAL_2026-12-10.log, SHA-256 9a5551e7ad6943b68e1a5f89dccb54476316d8932899450cdfb6a6f1f12b324c.
- B04_FOUR_RESET_SETUP_FG_2026-12-10.log, SHA-256 10d7c1f2f0453b42a477d317d4181e85b4731a6ee91657e3e4f045b1610ad881.
- B04_FOUR_RESET_SETUP_G_2026-12-10.log, SHA-256 c98a5ab4ef96cb1a21d033b3effbd6664c21953e58d83f15402b7ea75ae8c366.

Next: QspiDeviceInit and marker consumption; preserve G offset differences. No firmware/core/calibration/CI/hardware or common registry changes. Group 01 owns central registration; group 05 shared peripheral model. B03/B04/S01 OPEN.
