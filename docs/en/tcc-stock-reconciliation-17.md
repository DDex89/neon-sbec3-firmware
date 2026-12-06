# TCC-17 — owner archive provenance and evidence reconciliation

Date: 2026-12-06. Scope: read-only archive inventory, original-image identity, and documentary evidence reuse. Preflight shared register blob 1105204a61fa6024af52f433b227a4e0411a697c (343 research deltas); TCC-16 present. Physical validation deferred to final stage.

## Archive

Owner-supplied p05269854-audit.rar, 66181576 bytes, SHA-256 2b46824dd38d06713a9809a6e76440e32fcbbfb55a2e40cb42bada4773a2c2ea. Parsed member inventory: 2578 entries (1983 files and 595 directories). ReCore 784 files, SBEC3 640, ECU-Test-Bench 549, ten top-level files. Includes Git metadata, source, reports and saved build products. Selected records read via libarchive without executing archive contents or extracting repository trees.

## Original and saved build identities

Separately uploaded owner FLASH and EEPROM read again; sizes 131072 and 512 bytes. Four selected archive members read and hashed directly.

| Archive member | Size | Digest comparison against separate owner upload |
|---|---:|---|
| recore/references/05269854/original/flash.bin | 131072 | identical SHA-256 |
| recore/references/05269854/original/eeprom.bin | 512 | identical SHA-256 |
| recore/build/05269854.bin | 131072 | identical FLASH SHA-256 |
| sbec3/build/05269854.bin | 131072 | identical FLASH SHA-256 |

FLASH SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38. EEPROM equality verified privately; no contents or digest published. This confirms identity of saved outputs, not a new reproducible build. Independently repeated the four previously documented nominal TCC active-record checks on the separately supplied FLASH: 4/4 structure valid, 32/32 bytes match TCC-10 source. TCC-16 coverage unchanged (12 originals, 48 records, 136 point pairs, 368 bytes); do not count repeat checks as new coverage.

## Reuse and freshness

Archived central JSON registry contains 168 research deltas; current GitHub preflight contains 343. The archive is an older evidence snapshot, not a replacement for the current registry; the difference in counts does not prove which individual entries are missing or superseded. Archived SBEC3 catalogue (73218 bytes) and ADC/CCD report (3445 bytes) were read; the latter addresses fuel-level acquisition, not a complete TPS calibration. Archived ReCore preflight document (30153 bytes) was read; the same relative path returned 404 on the current default branch. Retain archived document as a candidate historical evidence source, not a newly verified runtime result. No archived executable, Git hook or script was run. Only selected members were read; archive-wide CRC integrity and current branch equivalence not established.

## Disposition

CLOSED for archive inventory and selected original/saved-build identity checks. TPS processed-position semantics and cross-family VSS equivalence remain OPEN; no new dynamic or physical qualification. Reuse archive reports only after comparison with current evidence; never overwrite current repository or register from the older snapshot. No private images published; no firmware, emulator, calibration, XDF, CI, hardware or profile changes.
