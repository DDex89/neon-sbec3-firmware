# AH Startup NV — exact historical report recovery

Evidence ID B04-AH-STARTUP-NV-REPORT-RECOVERY-20261215. Group 04. Source: owner Library B04_AH_STARTUP_NV_2026-12-10.md. Raw materialization unavailable. Reconstructed UTF-8 text with LF and a single final newline; 4042 bytes, matching Library metadata. SHA-256 2380b65eb80426892c6128da526c02e28fe21ad12a821f3078259af72a60e4e1 exactly matches the independently recorded report digest in docs/en/b04-ah-group04-evidence-index-2026-12-10.md. SHA implementation tested against standard abc vector. Other newline variants did not match. Original report published unchanged at db387c786d078fa64b91fdd0128f778aeb7cf231, blob 42b1c82ab88a6d86ddc5ac69f84650d4d5106f9a; exact text verified after fetch.

| Historical report category | Cases | Reported steps |
|---|---:|---:|
| Already initialized | 512 | 1024 |
| Ordered synthetic RAM history | 12288 | 1191936 |
| Flat synthetic RAM history | 2048 | 167936 |
| Total | 14848 | 1360896 |

Independent parsing and sum of report rows agree with its total. Historical exit 0 is a report claim, not a newly verified process receipt. Primary log was not located by exact-name Library search; runner name was located but runner hash and execution are not independently verified here. No primary log recount, new CPU execution, EEPROM operation, or lifecycle credit. Report identity and publication CLOSED; underlying log/runner archival OPEN. Existing isolation and synthetic-data limitations retained. No changes outside group 04 evidence.

## Primary log recovery CLOSED

Evidence ID B04-AH-STARTUP-NV-LOG-RECOVERY-20261215. Owner supplied B04_AH_STARTUP_NV_2026-12-10(2).log. Original raw bytes read locally, 845206 bytes, SHA-256 39c23f18a225f3f1be30f209d184a3d382f112a2e6cf2c6aa118c3d209b6cf1f exactly matches the historical report. Git blob bab6d6bb8735b21b591b2edb70a876744a5c6ad1. Published under original filename [B04_AH_STARTUP_NV_2026-12-10.log](B04_AH_STARTUP_NV_2026-12-10.log) at 80c8de986d474c455ee0b7e8e8600752e0634809. Connector reconstructed all 14853 text records with the final LF and matched the independently computed raw Git blob before adding the file; only that file was added and its remote blob and branch update verified.

Independent Python parser inspected all 14853 lines: 4 header records, 14848 PASS records, 1 TOTAL record; zero unparsed PASS rows, zero exact duplicate PASS lines. Recomputed category counts and step sums match the historical report and log TOTAL: 512/1024, 12288/1191936, 2048/167936; total 14848 cases, 1360896 steps. No explicit EXIT line in the log; exit 0 remains the historical report's assertion. Distinct printed records do not independently establish uniqueness of every full input state. Original runner verification remains OPEN. No replay or new coverage credit. This supersedes earlier statements that the primary log is unavailable. Full lifecycle and peripheral qualification statuses unchanged; no other group, firmware, common model, CI or main modifications.

## Historical runner recovery CLOSED

Evidence ID B04-AH-STARTUP-NV-RUNNER-RECOVERY-20261215. Retrieved all 58 rendered lines of owner Library ah_startup_nv.py; UTF-8 with LF and one final newline yields 3143 bytes and SHA-256 d4d56817bd5849bd159a39c0043cd06315918f3ad519f5cbc46af84f1bdc6326, exactly matching the original report's independent historical digest. Standard SHA-256 abc test vector passed. Other newline variants did not match. Archived unchanged as [ah_startup_nv.py](ah_startup_nv.py) at 8f3c9669619b9701a8a114211a6032c57ea87532, blob ed88f5eacd786d2226d595f616721a290fa40ba1; exact text verified by fetch. Runner inspected but not executed or changed. The archived script is a synthetic RAM-only test, not a hardware procedure.

Rechecked the supplied raw primary log independently in Python: 845206 bytes, matching SHA-256 39c23f18a225f3f1be30f209d184a3d382f112a2e6cf2c6aa118c3d209b6cf1f, 14848 PASS lines and 14848 distinct printed records, zero unparsed rows; group counts and sums exactly match the preceding report and log. Historical evidence package report/log/runner identity and remote archival now CLOSED (3/3). New CPU executions 0. This supersedes earlier runner-identity OPEN statements, not the limits of historical coverage. Original AH ROM is absent from the current mounted input set; no new native replay or complete lifecycle qualification is asserted. Group 01 owns registration. No firmware, common CPU model, CI, main, or other group changes.
