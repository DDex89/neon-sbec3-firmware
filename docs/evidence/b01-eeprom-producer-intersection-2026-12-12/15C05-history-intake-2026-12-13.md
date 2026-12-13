# B01-15C05 historical evidence collection intake

Date 2026-12-13; Group 03 only. Inspection HEAD ec63bf2a01ede11a655660b83eae05f49d95ea9d.

Owner supplied B01_15C05_HISTORY_20261213_034039_150933.zip (7154 bytes, SHA-256 3a1c49d76fce698e4df9d3d1345f19a66f9d4d9a8fd1a224be20b82cc1507919). Direct local review: CRC 4/4, declared SHA-256 3/3, selected source member lengths and CRCs 2/2, four structured log rows equal JSON cases, JSON declared log SHA-256 matches. The collector reports reaching its 30000-file limit (30001 counted); search incomplete. COMBINED-06 and SRI-07 not found in this collection, not proven absent.

## WARM-MAIN-08A

Inventory reports original B01_WARM_MAIN_08A_NATIVE_20261211_082116_497828.zip, SHA-256 2ac2f2a99f3372b433ec711158c272b49c12413c9d9f965d345aeef6e1c886c1. Only its log and JSON copied, original archive and runner absent in supplied collection; original ZIP SHA-256 not independently recalculated. Result JSON SHA-256 cca254394e0dd53b8be1195f2aa7f3f994f6f3cc74beae262e641b7a6cd9cac1; log aacf9b8533a9fab68c8fcdc6a3b2ab49f1ef22f051ab66d2d5759316e738e753. Reported runner SHA-256 9d03c84f7721d01fe0185f0ed58cf60b2352eaca2b2cd041fe6ebc0e70571d7b; not independently verified against executed bytes. Stock pin 804af3afbc053940aba680dd3c234df2c558ce55; independently computed canonical digest of 122 reported path/blob pairs b5efc25ecb7a5edd4ddcbc695c43578df5c1e3095236e20bf371476d33d40975 matches historical 10A intake. Not a fresh remote verification of all 122 files. Owner Python 3.14.4 / WSL2 Linux 6.18.58.1.

| ROM | Early | Held |
|---|---|---|
|04887051|PASS|PASS|
|05293014AC|PASS|PASS|

All four report first warm MainLoop entry, cold/warm markers 4AB6/4AB5, SRI zero at Reset and Main, checksum pair difference four, and 64 rekey polls. These are historical reported states, not fresh execution or full checksum recomputation. No complete warm foreground pass or physical EEPROM persistence assertion in these cases. No competing transaction, deferral or natural completion evidence. No new ROM rehash. Retain as earlier lifecycle control only; no new historical or directed coverage credit.

## Remaining work

15C05 natural scheduling remains OPEN. The missing primary originals COMBINED-06 and SRI-07 require targeted collection. WARM-MAIN-08A full original available at owner-reported Desktop/Repo path but not part of this upload. No need to replay successful controls simply for archival recovery. No firmware, calibration, core, CI, other group or common register edits. Existing 417 independent histories and 15238 registered directed B01 unchanged; eight 15C04 suffix results pending separate registration. This report is documentary only.
