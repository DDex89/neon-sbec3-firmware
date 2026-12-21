# CPU16-G05-IRQ-ARBITRATION-CONTRACT-01-20261212 — CONTRACT UNIT PASS / REVIEWED

Owner archive: 05_CPU16_IRQ_ARBITRATION_CONTRACT_20261212_065822_546612581.zip (1985 bytes), SHA-256 ec119f3c9b85b625dd10b7a4cef6cc881426b4d0faa1eb6f49e9f3837c417016. ZIP CRC PASS, 3/3 listed SHA-256 PASS, exit code 0. Runner and three dependency checks recorded OK in launcher; Python 3.14.4.

Primary evidence: [unit.json](owner_native/unit.json), [launcher.log](owner_native/launcher.log), [exitcode.txt](owner_native/exitcode.txt), [SHA256SUMS.txt](owner_native/SHA256SUMS.txt). All four text files published and read back; each Git blob SHA-1 matches independently computed original archive member blob ID. Evidence commit 84b86742fe2b63899792810e6ff1f2d7bd1a3c1e. Original ZIP remains owner attachment. Unit JSON SHA-256 306794813e1e4223f9e099928465026e817b68c98841d389762c8ec1ab16db67.

| Category | Expected | Observed |
|---|---:|---:|
| Priority matrix | 1152 | 1152 |
| Read-only checks | 1152 | 1152 |
| Commit, duplicate, closed (each) | 897 | 897 |
| Empty | 255 | 255 |
| Context matrix | 64 | 64 |
| Blocked commit | 62 | 62 |
| Targeted controls | 19 | 19 |
| Total | 5395 | 5395 |

Independent offline review: all 27 category counts exactly equal launcher JSON; count sum 5395. Independent enumeration of 64 masks x 9 IP contexts x 2 IRQ7 states yields 897 eligible and 255 empty cases. Reported source pins match prepared README and runner constants. Runner blob 224920ceb5c1b8a3565272848614ac69b86a6b5c; execution logged SHA-256 verification. No reviewer rerun.

Prior DNS-blocked attempt remains historical; subsequent owner execution succeeded. Scope is serialized host priority selection on trusted, synchronized recognition histories; not actual CPU retirement integration, IRQ entry, IACK, same-level IARB, vector choice, hardware wake, LPSTOP or physical timing. CPU16RM IRQ7 profile only; derivative discrepancy documented in README remains open. New CPU executions and ISA forms zero; nominal/observed/physical CLT null. No aggregate increment. Group 05 branch publication; main not changed by this review. Coordinator admission pending.

Next: IRQ arbitration integration with actual CPU retirement, fault-latched boundaries, reset epoch separation and mock acceptance; preserve no-entry and no-wake scope.
