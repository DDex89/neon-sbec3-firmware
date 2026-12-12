# B04 CrankFuel upstream Lookup2D — native acceptance

Evidence ID B04-CRANKFUEL-LOOKUP2D-NATIVE-20261212. Group 04. Owner-run WSL Python 3.14.4, execution base 9b837d127732bc84485944d774fff7e1f9b672ce; main observed 937c6362ac425d3645ef52a50032ea3753c2c68a.

Original upload B04_CRANKFUEL_LOOKUP2D_NATIVE_20261212_043257_572683.zip, 56233 bytes, SHA-256 a7351b600d79e1aa30f02d8631d2826a452330e24e3b6e10103a20461efe57ac. Receiver directly inspected ZIP with Python zipfile/hashlib: CRC 9/9, exact manifest membership and SHA-256 8/8, original source/core Git blob hashes 7/7 matched pinned repository. All nine exact internal files published here. Primary log 225667 bytes, SHA-256 e2eb57aed0f615452ab44f300604ac079379ccdb189452aa33a318c9f5910e1c, Git blob ce1fda1832bef506173fa63da2d44bada4127446. Log reconstructed losslessly for connector transfer from inspected rows and exact run lengths; resulting Git blob identity verified against actual uploaded member. Manifest Git blob 6bed38e1c6ca66b48e35e4865cf0947d381f3611. Original ZIP container retained in conversation, not published as binary.

| ROM | Tables | Unique cases | Retired instructions |
|---|---:|---:|---:|
| AI | 11 | 2816 | 91125 |
| AJ | 11 | 2816 | 91125 |
| F | 11 | 2816 | 91125 |
| G | 11 | 2816 | 93167 |
| Total | 44 | 11264 | 366542 |

Independent receiver parsed all 44 table headers and verified expected addresses/names/table SHA-256 against the literal table definitions in the pinned source; recalculated all 11264 outputs using Python Fraction and signed truncation, exact agreement. No missing or duplicate tuples; all per-ROM and global retirement totals recomputed; EXIT=0. Original runner admitted full ROM hashes and exact source-derived table bytes, including previously provisional AJ: all eleven upstream table contents match AI/AJ/F, eight G tables differ. Original runtime checks for register/RAM/stack/IPL/FLASH/PC guards are reported by pinned runner; no fresh CPU replay by receiver, original ROMs not available here.

PASS within tested eleven distinct stock unsigned upstream Lookup2D tables, all byte input codes. The final coolant factor and the two Lookup3D tables were qualified separately and were not repeated. Combined three CrankFuel dependency/tail matrices: 44032 cases, 3837203 retired instructions; these counts are execution totals, not unique instruction coverage. No new CPU execution in receiving environment. Full producer composition, full original CrankFuel call/return and continuous Late Join remain OPEN; physical DEFERRED. No firmware, calibration, CPU core, CI, main or common registry modifications. Group 01 owns integration. Prior Lookup3D raw archival remains a separate open item.

Verify exact original members with sha256sum -c SHA256SUMS.txt.
