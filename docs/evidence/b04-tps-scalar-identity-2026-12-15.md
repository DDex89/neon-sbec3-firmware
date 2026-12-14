# B04 D/E/F/G — TPS calibration data reconciliation

Evidence ID B04-TPS-SCALAR-IDENTITY-20261215. Group 04. Input revision 702005c6388a76c83a465367bacb108851cc9016. Data-only comparison, not execution or modification of firmware.

All five supplied 262144-byte original FLASH images rehashed locally using Python hashlib and matched the published ROM inventory 5/5. Read six existing documented TPS-related calibration bytes per image; no new inferred calibration addresses or modification. Sources: docs/catalogue/05269833AH.md (1e811fc52fe7a20ffefdaadd0aff949b5c6b61a1), docs/catalogue/05269833AI.md (36ed4c9b8d48e6ed35ebe5925061856b94dc20ea), docs/catalogue/05293190AC.md (2fe789b594689b195294d2adb7e88cc700932bfc), docs/catalogue/05032017AA.md (2f98798e6384a784272f30ea187ab381b632b77e). AJ compared at the AI candidate layout only; no independently retrieved AJ catalogue. The six observed AJ bytes match AI at those locations.

| Existing catalogue parameter | AH | AI | AJ candidate | F | G |
|---|---:|---:|---:|---:|---:|
| ThrottleCloseConfirm | 1 | 1 | 1 | 1 | 1 |
| ThrottleClosedResetMargin | 3 | 3 | 3 | 3 | 3 |
| ThrottleClosedDefault | 92 | 92 | 92 | 92 | 92 |
| ThrottleFilterInit | 8 | 8 | 8 | 8 | 14 |
| ThrottleClosedMargin | 2 | 2 | 2 | 2 | 2 |
| ThrottleClosedMarginHyst | 1 | 1 | 1 | 1 | 1 |

All 24 named-catalogue values agree with original bytes; six AJ candidate bytes separately read. AH-to-peer equality 23/24; one expected difference in G filter initialization, consistent with its existing catalogue. No evidence of a defect. Preserve this distinction rather than treating every calibration as identical. Caller equivalence, units, transient filter response, natural startup reachability and historical AH TPS 65792-case execution remain unverified by this comparison. No new CPU16 executions.

Additionally, independently rehashed all five previously documented thermistor and auxiliary pressure curves in all five ROMs; their raw table identity and SHA-256 values agree with the two preceding curve-identity reports. No additional coverage credit.

## Original FLASH archival

Prepared a local owner-only archive B04_ORIGINAL_FLASH_PRIVATE_20261215.zip (519496 bytes, SHA-256 c71798b574603cfa572f4e6b5ec52e1804c8a2e4a7e49cea32682d68aeed47c7) containing five unmodified original files with canonical names, SHA256SUMS.txt and README.txt. ZIP CRC and all five internal byte hashes verified. No EEPROM included. This archive is not published. The public stock repository excludes distribution of original ROMs. Checked available repositories; proposed separate private archive repository not present, and the current connector does not expose repository creation or direct local-file upload. Container direct Git access failed DNS. No other existing private repository selected without explicit placement authorization.

Documentary registration candidate for group 01. Full lifecycle and shared model dependencies unchanged. No firmware, calibration, common CPU model, CI, main, or other group modifications.
