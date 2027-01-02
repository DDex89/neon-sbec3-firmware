# B03 Family C — recovered archive provenance admission

Evidence ID B03-FAMILY-C-ARCHIVE-ADMISSION-20261215. Group 04. Input dd10e42734be50b38af339e882fce726cd1f3362. Documentary and byte-identity audit only.

Reopened the owner's original SBEC3-S01-RING-IRQ-evidence.zip locally. Size 3188299 bytes; SHA-256 3377e7a52cd9e51bcbefa98cac34df98d3c1317bccebc0cd1574cef6ce2b4f54; ZIP CRC clean, 64 unique members. Exact manifest membership (63 payloads plus SHA256SUMS.txt), SHA-256 verification 63/63, no missing or extra payloads. All seven original FLASH hashes rechecked. Both Family C originals match the current published inventory:

| Original | Size | SHA-256 |
|---|---:|---|
| 05007038.bin | 131072 | 82581758ea9cfbe3f45e01e27b425a1569caa99b6170c1f88fd6cdab9694f651 |
| 05293148AA.bin | 131072 | 1c39aaef1f4702d2c4aeb1c35612083495a25a243705c62e99df11ba4ecb3951 |

The archive README explicitly excludes paired EEPROM because none was found. No substitute image admitted. Seven static rerun logs present; no CPU execution receipt asserted. Archive does not contain ah_crank_purge.py; exact-name Library search also returned no match. No archived scripts executed.

## Source revision admission

Computed Git blob SHA-1 after CRLF-to-LF normalization of six Family C source files, four support tools and the ROM inventory. Compared to GitHub file blob metadata at the input revision and the historical source baseline c7f648ae7dab5b01a44a0af689833e384311c6d7 from docs/en/s01-family-c-reset-shutdown.md (blob 5d88c5ecdef49ad4cac63e593ab3759a51c2fd7a).

| Scope | Historical baseline | Current group input |
|---|---:|---:|
| Family C sources | 6/6 | 4/6 |
| Support tools | 4/4 | 4/4 |
| ROM inventory | 1/1 | 1/1 |
| Total | 11/11 | 9/11 |

The only two mismatches at the current input are source bank0 files:

| File | Archive normalized blob and historical baseline | Current blob |
|---|---|---|
| src/05007038/bank0.asm | d169b26557a54632d84a84f7689c40bef04fb5d3 | 9f891de94d0274ce6e78847e1414ecd3db3097fb |
| src/05293148AA/bank0.asm | 1551f43f9ed45fc4fb17e5424f746ef68197d409 | d89bf506b32c0af86a3f2a4f92edfaadc545dab5 |

The two current blob IDs also match stock main a12746d82580438387eb2fbb419f24ff79db10bb and the AH historical report's 443f7d9afa8c28fd87615e26b569e6d2b9f24ce8. This is a source-revision difference, not a changed original ROM or evidence of incorrect code. Nature of the source changes has not been classified. Historical archive matches the checked C source/support subset of the earlier baseline; do not treat historical static logs as current revision validation. Preserve old evidence and reconcile source deltas before assigning new coverage. The archive's support tools omit cpu16sim.py; this is not a complete native-execution package.

## Status

Recovered archive manifest and Family C original FLASH admission PASS. Historical source provenance PASS for checked 11-file subset. Current-source reconciliation PARTIAL (two changed files). No new native tests, no replay credit, no source changes. Existing Family C selected reset/shutdown evidence retained; natural producer/fault composition, full shutdown, paired EEPROM and physical qualification remain open (physical DEFERRED). Group 01 registration candidate. Original archive and ROMs remain private/local pending archival placement. No firmware, common model, CI, main, shared register or other group modifications.
