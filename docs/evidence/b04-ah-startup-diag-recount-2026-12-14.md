# B04 AH — historical startup diagnostics log recount

Evidence ID B04-AH-STARTUP-DIAG-RECOUNT-20261214. Group 04. Input revision e11613a73c43b53e5334abaf0f22a26d6aeb2417. Scope: documentary accounting only, no execution or changes to diagnostic functionality.

Source: owner Library B04_AH_STARTUP_DIAG_2026-12-10.log (reported size 127952 bytes), all 2566 rendered lines inspected. Historical index docs/en/b04-ah-group04-evidence-index-2026-12-10.md reports 67840 cases for B04-AH-STARTUP-DIAG-20261210. Log header reports AH ROM identity and historical CPU model pins, not independently rehashed in this review.

Independent parser distinguishes individual records from grouped counters. First parser recognized individual rows only; second parser explicitly recognized all grouped records. No unparsed PASS rows or duplicate logged keys in the corrected recount.

| Family | Logged PASS records | Reported cases | Summed reported steps |
|---|---:|---:|---:|
| IAC | 1024 | 1024 | 73180 |
| FLEX | 1024 | 1024 | 73728 |
| KNOCK | 256 | 256 | 512 |
| MISFIRE | 256 | 65536 | 327425 |
| Total | 2560 | 67840 | 474845 |

Recount agrees with the original SUBTOTAL and TOTAL on all case and step counts. All 2560 logged keys unique. For MISFIRE, only 256 aggregate groups are individually identifiable in this log; the reported 65536 cases cannot be independently deduplicated at individual-case granularity. KNOCK records cover the disabled configuration only. No explicit EXIT line or exception marker in the retrieved text. Original raw byte hash, runner and per-case assertion semantics not independently verified. No new qualification of diagnostic behavior, continuous startup, physical behavior or lifecycle. Historical counts must not be credited again.

Status: log accounting PASS; raw archive and original runner identity OPEN. Registration candidate for group 01 only. No changes to firmware, shared CPU model, calibration, CI, main, central register or other groups. AH/B03/B04 full lifecycle OPEN. Separate E2.4 model dependency unchanged.
