# B04 temperature to auxiliary-temperature continuous join

Evidence ID B04-TEMP-AUX-JOIN-20261212. Group 04. Base a1c88e7efffc5bf5ad80385525d206c09526d756; main observed c1c27611af370f5a1e6a0342215c2caac6e066d6. Python 3.13.5 offline instruction model. Exact original ROM SHA-256 and model Git blob pins checked by runner. Prior E2 prefix manifest 11/11 verified. Reused semantic oracles from tools/b04_four_temperature.py (a5e2815979522de8f764cea11e269717be581757) and tools/b04_four_aux_temp.py (12f1efbb6798d8701e24cfcb974b6bf02d4dd935) as read at base; previous isolated matrices not rerun independently. New joined execution overlaps their code intentionally. No EEPROM transaction, hardware, timing or live output.

| ROM | SHA-256 | Start / join / exclusive stop (call or skip) | Cases | Retired |
|---|---|---|---:|---:|
| AI 05269833AI | 37101ef3beed81f736004091597991b0876fd4085f91479fbaec2b69561d66fd | D83C / D8D6 / D96E or D972 | 256 | 56592 |
| AJ 05269834AJ | 936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3 | D83C / D8D6 / D96E or D972 | 256 | 56592 |
| F 05293190AC | f7d154bebd58973b2e57dfca394391320c7d60e7af79af1cd1ad83e829d505ea | D83C / D8D6 / D96E or D972 | 256 | 56592 |
| G 05032017AA | 0b6be604c5220be79236bfa92bbccf1e87c4726a52a09708e733f39fa3e980a4 | D87A / D914 / D9AC or D9B0 | 256 | 62928 |
| Total | | | 1024 | 232704 |

Each ROM: four RAM fill patterns x two synthetic retained markers x four range combinations x eight selected joint boundary vectors. One initial setup and jump per case, no RAM/register replacement at join. Read guard ROM/RAM/one synthetic range byte, write guard RAM only. Cumulative expected non-stack RAM, unchanged FLASH, stack balance, Z and IPL checked at both checkpoints. Upper 32 stack bytes excluded from RAM equality, included in logged RAM digest. Lookup inputs, order and table pointers checked. 1024 same-instance joins, 2048 checkpoints, 4096 lookup calls, 512 stopped before E3 call and 512 skips. Stage instructions 145152 + 87552. Separate log reconciliation confirms unique keys, row digests, case counts, endpoint and instruction sums. No assertion of new independent semantic reference. These are selected local temperature/aux trajectories, not full Reset trajectories.

First attempt exit 1 before any executed PASS case: table validation incorrectly required all adjacent x values strictly increasing; exact AI/AJ/F initialization table contains eight identical (255,255) pairs. Corrected admission only for that exact constant table; interpolation result unchanged and all other tables still require strictly increasing x. Initial script/log retained. Final attempt exit 0. No successful case repeated standalone.

Replay: `sha256sum -c SHA256SUMS.txt`; `python3 verify_temp_join.py TEMP_JOIN.log`; justified new execution `python3 b04_temp_join.py PATH_TO_PRIVATE_ROM_DIRECTORY`. No original images distributed. AH not included. E3 call-and-return, post-read provenance, full Reset -> First Main, B03 and B04 remain OPEN; physical DEFERRED. No firmware, calibration, canonical core, CI, main or shared registry edits. Registration/integration group 01; common model group 05.
