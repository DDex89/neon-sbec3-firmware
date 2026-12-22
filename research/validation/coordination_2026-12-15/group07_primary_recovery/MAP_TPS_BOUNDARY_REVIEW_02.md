# GROUP07 — MAP/TPS boundary review of two incomplete verdicts

2026-12-15. Exact 05269854, offline recorded observations only. Bench inspection cc0519514ff59ec7f3ac145be3122b57e3060c1f; Stock group07 4c69df90ea8633547ed569cc3fdbd00758d8c186. **945/945 selected paired boundary tuples match; original non-PASS verdicts preserved.** No new CPU execution or additional independent global coverage.

## Primary data

Originals now published in Bench commit 30af14362253f370ffda1c8494b92b17fa3a0fc6; PUBLICATION_MANIFEST.json at cc0519514ff59ec7f3ac145be3122b57e3060c1f reports PUBLISHED_REMOTE_SHA256_VERIFIED, all nine expected blobs present in the untruncated current tree. Earlier reports stating originals are owner-held or publication pending are superseded on availability only. Local Python zipfile/csv/hashlib read of two mounted originals: CRC pass, archive and trace SHA-256 recalculated and match the prior intake.

| Archive | Archive SHA-256 | Trace SHA-256 | Rows |
|---|---|---|---:|
| 07_IAC_REGULATION07_20261215_013759_672101.zip | 673ab37eeccb4620fdf45b50f03e675374fde5ae6c0bfee5f229e2ecdfac1b3a | f1f1836927aa6faf59cc443cd2f359a09aa2297495eb5ce6a21d21c140911996 |3445|
| 07_TCC_MAIN_OBS_01_20261212_015202_357348.zip | 9dfb509b18dd9157aa3231b9084166e9602318c21ddfc52afedec03867bb1954 | 145b23cf0984de73492bf540281f42b5fba1db70bd04d4dc9249df065c0c9e5e |1461|

No archive executable run. Historical source/image identity retained from prior intake; no fresh underlying ROM/dependency rehash. Prior source reports: MAIN74-MAP-TPS-CROSSWALK-01 blob 2175082d4128a98e165cc8b2839d8c298d0970a0; IAC07 intake 8e6f7df9f51bee73c7429db7559d5073dfc9efb6; TCC MAIN OBS review 1398d4857c54ca582aa9a3cb4fa52201af9518a7.

## Selected boundary observations

Pair MANAGER_IN/OUT and CONTROL_IN/OUT by ordinal in each independent trace. Five-field tuple: map, raw_tps, working_tps, baseline, relative_tps. All completed pairs have strictly ordered clocks. The 460 IAC returns precede the next observed entry, including the unmatched final entry; all 484 consecutive TCC returns precede the next entry.

| Profile | Entries | Returns | Equal tuples | Relative arithmetic at all entries and returns |
|---|---:|---:|---:|---:|
| IAC07 |461|460|460/460|921/921|
| TCC MAIN OBS01 |485|485|485/485|970/970|
| Total |946|945|945/945|1891/1891|

IAC07 has constant selected MAP/TPS tuple across all 461 manager entries (requested MAP77, observed95; requested/raw/working TPS40, baseline3, relative37). No MAP/TPS change observed through the interrupted prefix, not evidence of active regulation. TCC OBS01 reproduces the previously documented three stage distributions and two changes in each processed MAP and working TPS across entry snapshots. Three transitional MAP snapshots already reported; do not credit again. Relative arithmetic uses max(0,working-baseline), already established, not novel arithmetic qualification.

This explicitly extends the five-field boundary comparison to two previously non-PASS owner trajectories. Combined with the 1640 previously reported pairs in MAP-TPS-CROSSWALK-01, the descriptive sum is 2585/2585 joint tuple comparisons across five separate historical trajectories. Not independent native cases, not a claim that intermediate writes are absent. Do not equate input codes to physical pressure or angle.

IAC07 original model halt and TCC OBS01 original phase-continuity assertion failure remain unchanged. Actual consumer load, acquisition identity, primary fractional filter state and observed temperature-dependent coefficient relation remain open.

## Dependency delta

Group03 HEAD 41076aa1abf737339d49bcb5e78d49bd5d54b8df (five commits after previously inspected 7e3d70e64efa03a11ba4f3f1885934d410349c55). Historical inventory closure b3919fd73c8d73d1a0567a350c3a68dafee3369a: 122/122 reviewed, 114 identical, 8 changed (6 portability-only text, 2 substantive open). Substantive review 5dcc2c9ac1aa2dbbc4fb2797ead989d7e121eb9a does not transfer runtime qualification. Current constructor preflight 2aa70f0108f930596c06895f4128973ade6416f8: 27/27 toy host checks, zero CPU steps, actual constructor remains open. No naturally learned TPS retention result established by these reports.

Group05 HEAD 695cd15631ad7a252e3e1252c38cada8da057434 (one commit after eb7e2a6c0ec2250544b49836e35a451136599396). Epoch transition RESULT 2b6ef894acad54df82dcd81dd1b88fe55d1613ba reports 1722 synthetic assertions, zero CPU/device executions. No incident-specific IAC07 diagnosis in this report. Neither dependency is closed. No changes to other groups.

## Disposition

Primary publication blocker CLOSED. Preserve actual observed incomplete verdicts; do not repeat unchanged profiles or derive missing observations from calculations. Remaining gates require actual additional observation or owner dependency qualification. Zero new native execution and zero additive global independent coverage. No firmware, calibration, XDF, emulator, CI, hardware or registry changes.
