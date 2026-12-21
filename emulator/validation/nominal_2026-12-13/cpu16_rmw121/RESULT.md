# CPU16-NOMINAL-RMW121-NATIVE-20261213 — NATIVE PASS / COORDINATOR ADMISSION PENDING

## Selection and pins

The latest coordinator admission remains 582/793 (482428 synthetic instructions, 3339616 reference-derived nominal CLT). Reconciled remaining-plan blob 7055d137b50dbdea9d1aa18796d2de09ba20a9bf with fixed reference blob 5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14 and historical Q03 manifest blob dfb1f2b1a01f29cd3231cdb39c0b884fa076e6d5. All 121 selected identities agree on mnemonic, mode, length, fixed CLT and historical expected count 256; disjoint from the 582 admitted identities. Exact selection blob a34606f75818e292b56a06163f74fa0b4844e613, commit b435a09534acb97628483ada8dc2c53d1da11e17; local staged selection matched the published Git blob.

## Native execution

Executed locally in Python 3.13.5, exit 0. All seven pinned firmware tool blobs matched exact bytes before running, four core files recovered from the previous original BERR CPU archive. Reused historical Q03 fixture with original oracle and result/full modeled CCR/PC assertions, selecting only 121 of 141 original targets, changing only two cardinality assertions in memory (141 to 121, 36096 to 30976). CPU.step instrumentation counts only returned calls; actual 121/121 per-form histogram and per-core counts match, 128 completions on each CPU variant per form. No other targets executed. Independent documentary reconciliation of JSON/log, full selection domain, per-form counts and reference-derived CLT completed locally without re-executing the CPU.

| Metric | New batch | Prospective combined |
| --- | ---: | ---: |
| Fixed forms | 121 | 703/793 (88.65%) |
| Completed synthetic instructions | 30976 | 513404 |
| Reference-derived nominal CLT | 235008 | 3574624 |

99 forms at 8 CLT, 19 at 6 CLT, three at 4 CLT. 90 fixed forms remain after admission. This batch is new nominal evidence, not new unique semantic ISA coverage (historical semantic evidence is separate). Observed and physical CLT null; no ROM execution, bus timing, hardware or core changes.

## Publication

Runner 2416baeaeaa422a8f8d77f1b7d69500544615efd, blob db5ca16a85793b67e6104c72835fd773ee4af38a, SHA256 ba11072965ce6180f8c848fcd50c186e8c1a9855abf4f403cb7d7490da05dc60. Exact original selection, runner, report/rmw121.json (17954 bytes, SHA256 d40c2b8b29429ae7c041a834f411b80668767139123b78e44776632807017498), report/launcher.log (5719 bytes, SHA256 65aeae0d32a6733b72259f0b4aa7678b26dc2ec47196186a35b60ebedfc46505), exit code and full manifest published and read back. Evidence revision a7a7400a747546817d1f269e8ab21d9b5fc3376a. Seven exact core/fixture inputs already pinned in firmware afa7bdb4043e2b3341a329a5c1bcca48dba3304e tools directory; no duplicate copies required. Original local archive 05_CPU16_RMW121_NATIVE_20261213.zip (32412 bytes, SHA256 2104d719dc34c30ca7612552c334422bb1be4d74a64707e7c47f9e314ebc2316), CRC PASS; original ZIP wrapper retained locally, not yet uploaded. All original member data preserved or pinned; reconstruct staging and verify SHA256SUMS.txt. Coordinator admission separate; no edits to main, shared registry, or firmware. Next: disjoint 22-form register transfer group after refreshing registry, not a rerun of RMW.
