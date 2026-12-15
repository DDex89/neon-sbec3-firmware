# B04 — initial composition package recovery audit

Evidence ID B04-INITIAL-COMPOSITION-RECOVERY-AUDIT-20261215. Input 5569088e942757205f1364d1409d5e00f1b0b841. Archival integrity only.

Reopened the original [64-case report](../en/b04-four-initial-composition-2026-12-10.md), blob 40430f3d2b12bfff6d460ee834c5767fca0ee2a4, and [historical recovery manifest](b04-historical-recovery-2026-12-13/RECOVERY_MANIFEST.json), blob 4509aa3e856247025f2ac05769e7fa2daa6b2ae8. The manifest records four recovered historical sources, not closure of the full original initial-composition package.

Independently downloaded the contents of nine published Python sources and checked SHA-256 and recorded Git blob metadata. SHA-256 implementation passed abc self-test. Results 9/9 for each identity check:

| Source | SHA-256 |
|---|---|
| b04_four_setup_initial.py | 1f15a6ad9499b6b03664bc0c8bc24374e2b220004775b254564059d29b370b86 |
| b04_four_setup_fg.py | 2b451c2477c18eaf33c67460badf229b7c3602d7871ada8ae60384295b2afb09 |
| b04_four_temperature_initial.py | 4b07a78d482fbe5e73e098e213b63df3c732ec406275fc965f0e3c6fb9a0d0f9 |
| b04_four_startup_adc_initial.py | 1d74093884da014be326093f01845c4fe663ae04a8b9d2f0cc92bcd551bd96c4 |
| b04_reset_four.py | 87f1097253657c9c8a4e1fc7d71f12e6c10f134b470ef4ab9a9574a088731677 |
| b04_four_setup.py | d51ec4a2634694a96c89e2f0e7cd98ec5c198c04e4fdc4a37d3bf4ae7ffb0571 |
| b04_four_qspi.py | b9f3f54d66d2752355ace223742cbfab4f8ce5912a2b2681c736b9a91b88edd5 |
| b04_four_postqspi.py | 0fc9bfb32c5e9d1792b748c2dc295bc55b611cde9685d62053e444f89434fb93 |
| b04_four_io_composition.py | bab3cae036e8256d3781d71c53b3d81a987df8fd139e5793df76188d658b246b |

First four paths are under the recovery manifest directory; remaining five under tools. This closes the identity check of both historical setup runner versions, supplementing the previous seven-log audit. Original fixture errors are preserved; no execution claimed.

## Exact missing primary artifacts

Python enumerated all 46 regular files at /mnt/data, inspected 37 ZIP containers including 8 nested containers and hashed 206 non-directory archive members (nested search depth capped at 4, per-member size cap 32 MiB; zero errors or size-limit exclusions). Compared each hash to the three report digests. Zero matches. Exact title Library search returned no matches; GitHub default-branch code search returned report/manifest references, not original payloads; commit search located the historical report publication. The search does not cover the owner's Windows filesystem or all possible remote branches.

| Expected file | Expected SHA-256 |
|---|---|
| b04_four_initial_composition.py | ae31fc0dbdfd392e9d103e33a0676e2e42eae3b8fc1702ea42ab77a179da606a |
| B04_FOUR_INITIAL_COMPOSITION_2026-12-10.log | 85c17c6c587aa5491973949b1b6dcba1c084c14c69511ddf35f33842faf2bf57 |
| B04_FOUR_INITIAL_COMPOSITION_REPLAY_2026-12-10.zip | 6d101f400229f193e71c505f9fba641df7c635844d4063d673f5230878cbc3d7 |

The original ZIP is reported to contain nine members and no ROM images. Recovery of that one exact package is preferred to resupplying individual files. Do not substitute another archive or reconstruct the primary log from report totals. The reported 64 historical cases / 507728 steps remain report-only at this point, not newly verified primary executions. Combined with the previous audit: seven canonical log hashes and nine source hashes verified, 16 artifacts (not 16 tests). No new CPU execution or additional coverage. Full lifecycle and peripheral qualification remain OPEN; no firmware, model, calibration, CI, main or shared registry changes.
