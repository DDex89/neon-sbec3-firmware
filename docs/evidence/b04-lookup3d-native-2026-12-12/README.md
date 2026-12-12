# B04 Lookup3D stock unsigned tables — native evidence acceptance

Evidence ID B04-LOOKUP3D-NATIVE-20261212. Group 04. Owner-run WSL Python 3.14.4; pinned base a1cad44f12ec3ac89297ba5e5043bf8c998142f4; main observed c1c27611af370f5a1e6a0342215c2caac6e066d6. Two original uploaded ZIPs independently inspected with Python zipfile, hashlib and separate rational arithmetic recount. Both 69284 bytes, CRC 9/9 and manifest SHA-256 8/8. All nine members byte-identical between ZIPs; container hashes differ, 36 bytes differ, member DOS timestamps differ. Credit one matrix only; no claim of two independently proven executions.

| Uploaded ZIP | SHA-256 |
|---|---|
| B04_LOOKUP3D_NATIVE_20261212_035345_619076.zip (canonical) | 82a4cc4e64086629f0ae3989a3c912e248d15b0d91c699ecd378bd59c7810a12 |
| B04_LOOKUP3D_NATIVE_20261212_035909_996377.zip (duplicate content) | cdf5917058dee09f9a49b10ba66d3ba495f19bf04ff59d2f83ac78a31fda75bb |

Primary LOOKUP3D.log SHA-256 fe129dfb560dd1eec9fef8039f64a33c811146165acd8fdc7f6e7bbb2fbebe75; Git blob SHA-1 4b88fea0a6bbeb727d1ca8a7452bcf3a6755ab85; 383301 bytes. All seven source/core blobs independently compared against the pinned GitHub revision and matched. SOURCE_SHA256SUMS.txt below is exact original manifest. Original archive and primary log remain in the conversation attachments at this acceptance commit; publication of raw canonical ZIP/log into this directory is a separate archival step (not yet performed). Seven unchanged source/core blobs are already in Git at the pinned base and are referenced rather than copied.

| ROM | Unique expected rows | Retired instructions |
|---|---:|---:|
| AI | 4096 | 622287 |
| AJ | 4096 | 622287 |
| F | 4096 | 622287 |
| G | 4096 | 624776 |
| Total | 16384 | 2491637 |

Exact grid 4 ROMs x 2 tables x 8 row positions (0,1,31,32,63,127,128,255) x 256 column codes; all unique. Independent rational reference for the repeated-row stock tables reproduced every logged output byte, zero discrepancies; retired instruction sums independently recomputed. Original execution reports ORACLE_SELFTEST PASS and EXIT=0. RAM/register/stack/FLASH/guard claims are from the pinned runner and owner-run log, not a fresh replay by receiver. Original ROM bytes not available to receiver.

All four reported original Lookup3D/Lookup3DNorm/shared tail/Interpolate8 region hashes (0C214–0C36A exclusive) equal dea1b11775e7e75eda62cd99620cdb5504820858c55a79da413d869a2b3a52fc. This is byte identity from the local ROM hashes, not qualification of every entry or mode.

| Stock table | AI/AJ/F SHA-256 | G SHA-256 |
|---|---|---|
| Base | 46f85f4007f7b3445ba194294374297e4fb5b3a3a849997bdc3ee420ed3c9ebb | a022fc049e17d854650ffa4690a7da1ada7b920ff0d6d3a1bbf3fee0a9d0cf53 |
| Ethanol | d037a34beff0d0e25f22ef1b664ba964b5c352922cbea4a2f92e6f81c3b029ba | 726fc6f6a4bd23d15782edce534dcd8efdadf8d70761df4e993717e64680411a |

Lookup3D stock CrankFuel unsigned dependency PASS within tested matrix. Both stock tables have repeated rows; general varying-row interpolation, signed tables, malformed/zero dimensions, Lookup3DNorm entry, timing and physical output remain outside this claim. No fresh CPU execution at acceptance. CrankFuel full semantic/native qualification and joined execution remain OPEN. B03/B04/S01 OPEN; physical DEFERRED. Group 01 owns shared registry/integration. No firmware, calibration, core, CI, main or common registry changes. Next: independent CrankFuel nominal offline arithmetic contract, then native qualification and composition, preserving original controller behavior.

## Archival completion (2026-12-12)
Reopened both original attachments; independently verified CRC 9/9 and manifest SHA-256 8/8 in each and exact equality of all nine members. Published all nine original member contents using the corresponding Git blob identities, including primary LOOKUP3D.log (383301 bytes) and exact SHA256SUMS.txt. Log transferred by lossless reconstruction from inspected row/step runs and stock table arithmetic; initial transfer count check detected seven missing retirement increments and rejected the attempt before publication. Corrected boundary inclusion and matched the original uploaded log Git blob SHA-1 exactly. Manifest transfer mismatch also rejected, and the preexisting SOURCE_SHA256SUMS.txt blob verified identical to actual member reused. Original ZIP containers remain in conversation, not published as binaries. Primary member archival CLOSED; binary-container publication not performed. Prior historical text above describes the earlier acceptance state. No replay and no incremental native credit. Continuous CrankFuel join report not yet received. Main advanced three commits independently, changes concern B01 qualification only; no merge performed in this group. Group 01 owns integration. Verify the nine members with sha256sum -c SHA256SUMS.txt.
