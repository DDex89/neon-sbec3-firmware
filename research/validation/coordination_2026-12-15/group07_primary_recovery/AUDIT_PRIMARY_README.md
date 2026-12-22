# GROUP07 — reproducible primary archive audit, 2026-12-16

**ARCHIVE_AUDIT_PASS; regression checks 14/14 PASS.** Offline evidence audit only. Inspection group07 Bench 243af36548a898a260ecbda9ccba89f383ba271f; Stock group07 4c69df90ea8633547ed569cc3fdbd00758d8c186. No new native runs or functional coverage.

## Run
From the repository root on the group07 branch, with Python 3.9+:
```
python validation/coordination_2026-12-15/group07_primary_recovery/audit_primary.py
```
Uses the published PUBLICATION_MANIFEST.json and its nine repository-relative original paths by default. Outputs JSON; integrity failures produce nonzero exit. Alternative flat folder: add `--archive-dir PATH`; numbered download duplicates are accepted only when their SHA-256 matches. No network, third-party packages, archive extraction, archived executable invocation, or changes to original files.

To rerun the regression checks with a folder containing the nine original ZIPs:
```
python validation/coordination_2026-12-15/group07_primary_recovery/test_primary.py --archive-dir PATH
```
Regression tests mutate only disposable copies inside a temporary directory.

## Actual execution
Local Python 3 environment; nine mounted original attachments; manifest fields (paths, sizes, SHA-256, Git blob identities, historical aggregate checks) copied from the connector-read manifest into a local JSON test input. Both flat-folder and recreated repository-layout modes exercised; no live local Git checkout (DNS resolution of github.com failed). All nine hashes, CRCs, declared inner manifest member hashes, nested member identity and CSV event histograms/clock order checked. The FCC archive is integrity-checked; trace/ADC/monitor counts below refer to the eight SBEC3 CSVs only. The OBS01 archive lacks an inner checksum manifest and retains outer archive hash and CRC checks. No new ROM/dependency qualification.

| Metric | Result |
|---|---:|
| Archives | 9 |
| Bytes | 742226 |
| Outer CRC members | 82 |
| Member manifest checks | 70 |
| Nested member identities | 28 |
| SBEC3 trace rows | 20772 |
| ADC queries / acquisition identity / acquisition clock | 1807 / 0 / 0 |
| TCC monitor pairs | 809 |
| Ratio up / down / hold | 273 / 0 / 536 |
| Regression checks | 14/14 |

Seven negative tests reject truncated archive, same-size modified archive, absent archive, wrong Git blob identity, duplicate archive entry, path outside repository root, and inconsistent aggregate. The audit preserves both original BLOCKED_OR_FAIL owner verdicts rather than substituting a functional PASS. Recreated repository-layout mode and flat-folder mode return identical results. All actual executed outputs published in audit_result.json and audit_tests.json; script and test source published byte-identically.

## Disposition
Archive availability and verification are complete. Existing OBSERVABILITY_GAPS_01.json remains applicable; no new independent native credit. Group03 HEAD 41076aa1abf737339d49bcb5e78d49bd5d54b8df and group05 HEAD 695cd15631ad7a252e3e1252c38cada8da057434 unchanged at inspection. No new dependency qualification. Bench main b68a5eec27c1502da015d8f129cda9d704bdd664; fixed group07 base retained. No firmware, calibration, XDF, emulator, CI, hardware or other group/registry changes. This utility does not resolve missing acquisition identity, PIT observation, downward ratio, TPS lifecycle or active IAC regulation.
