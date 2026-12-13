# B01-EEPROM-15D02B — held nominal key-cycle recovery intake, 2026-12-13

**12/12 owner-reported directed native PASS; DNS acquisition blocker resolved. Scoped CLOSED for nominal modeled held key-off and continuous warm rekey with an initial directed non-ring request.** Original blocked result retained, not counted as failure of firmware.

Archive: B01_EEPROM_15D02B_20261213_003115_308003.zip, 49574 bytes, SHA-256 ae2eacc1f66ef8659d3aa847dab2c94671dc31c192828fbee5eee8ab7c474cba. Direct local inspection: CRC 12/12; inner manifest hashes 5/5, outer SHA256SUMS 11/11 (overlapping declarations, not 16 distinct files); AST parse 4/4 Python members, two unique runners; exact equality of 12 structured result rows in result.json, full.log and native_execution.log. Launcher status PASS exitcode 0, both repositories acquired and four ROM hashes reported verified. Runner recovered from blocked archive; no code changes. Published runner Git blob 7f1f3a10cfefe72c9522b51e32aebba9ccf3d64d, base 0399924636788fdbb84354defa0fe71b5317e1c9, matched locally recomputed Git blobs. Stock 804af3afbc053940aba680dd3c234df2c558ce55; ReCore 4a426d6b0c7ed3193f4f6c0f95e2f3a85dce7e2b; Python 3.14.4. Source manifest 266+291 paths, SHA-256 62f4ba0ce7193854665ba3f2ef5a0451160d899914aad0f1c5c1ebdff52eefc1, byte-identical to original 15D02A-R1 manifest, not a new independent remote check of all paths. All four reported ROM digests match the original A result.

| Member | SHA-256 |
|---|---|
|result.json|76353a396a7d5b50f63e1345ec22d0c5d8111ae81db57e77afe5b855072d1caf|
|source_manifest.json|62f4ba0ce7193854665ba3f2ef5a0451160d899914aad0f1c5c1ebdff52eefc1|
|full.log|40f81cb3d73b57368cfbcc2629d4309cc5857661fbf75835a9437ee2053ae37a|
|runner.py and run_b01_eeprom_15d02b.py|ffce7af15130f163a0c75bc179fe0a51ee48ae7ccef164cd1f1c671e256414a0|
|base_runner.py and run_b01_eeprom_15d01.py|0a2c9e386bc3667c038ef97fba7d80be4c74a64aeda861ca9770647ac0902cbb|
|manifest.json|eaa087ce831a261a4c6bd9f446567eae8c69ee2b1d91b87ce07cf93a6cb007b6|
|launcher.log|e81350c6fb6644b7e7cf4adde44516d61885004b8bb33a31ac8c071bfbd82201|
|launcher_summary.json|26f9bac53d2ce60a9d2a52a4099ad1ee02b6d0681761e97de2b9a44ae34e27d1|
|native_execution.log|21d1d70083c5616cd4cd85203328b402e564806924dab10c8b021bccd299587e|
|SHA256SUMS.txt|d1fae850d81362cf03e465fd45a5b9c5e289a62fbdd0d0989c91268971505d2d|

| ROM | Reported SHA-256 | Requested / programmed / verified | Hold observations per case |
|---|---|---|---:|
|04887050|4d564f3b3a49b4e3eba838562c7001fe5fa10b82756cf4e57aae0019ed3138ef|PASS/PASS/PASS|244596|
|04887051|5bcb410b08030ba24973e72e352bfb7e1b456b28546cecba8d1de40c32aba8ec|PASS/PASS/PASS|244596|
|05293013AC|e2cd98527a32d0618d0c3f0bc0b637440d3a10e3447f93a51ae2fff49e539f23|PASS/PASS/PASS|342529|
|05293014AC|504d2b0cd16be82dc8590188b55885e74e5107e45736d8d2d40fead4c373b487|PASS/PASS/PASS|342529|

Independent host audit: **876/876 field and consistency predicates PASS**, 96 main snapshots x 5 fields (480), 24 read-init snapshots x 6 fields (144), 21 per-case predicates x 12 (252). Independently reconstructed 512-byte initial and final modeled EEPROM digests match all checked snapshots. All 12 cases: eight shutdown calls, one admission, one ADC poll, four key-wait observations, 64 rekey polls. Hold total 3522750 observations, family-specific as above. 12 modeled programs, 1922 recognized transfers, 196 neutral completions; zero new programs after Reset. The first/second recorded checksums differ by four and second agrees with reset record; checksum arithmetic itself runner-asserted, no full RAM snapshot. All 48 pre-hold snapshots (cold Main, directed request, keyoff request, shutdown admission) match corresponding original 15D02A-R1 snapshots exactly. Final EEPROM hashes and distinct diagnostic report-name sets also match A in all 12 paired comparisons. P1495/P0412 in all cases and P0443/P0743/P1487 additionally in verified-trigger cases; no stored DTC or real electrical conclusion.

At qualified shutdown, Reset entry and subsequent Main, modeled EEPROM and RAM mirror 7BD4 in every case. At warm read-init entry mirror zero, then stock initialization restores it from persistent model bytes. Shutdown admission to reset spans 93568578–130394698 modeled clocks, not measured physical timing. The hold path is genuinely exercised (not the earlier three-poll path).

Series 15 reported directed passes 132 = 16+12+8+72+12+12. Local historical independent ledger 417 unchanged (148+269); reported directed ledger 15202+12=15214, not globally deduplicated; zero reviewer new native runs and zero additive independent credit. Next open: distinct unsuccessful/partial modeled EEPROM programming outcomes in continuous lifecycle, plus deferred producer completion. No repeat of nominal 15D02A/B. Raw ROMs absent in submitted package; no reviewer ROM rehash or physical qualification. No firmware, calibration, core, CI or shared registry changes.

Inspection HEAD 317f325acbcc15e4becdb1738ec5f834a4552c76; main d736d8dd62b519c53f805ddd2c085e38bf3114c9, group 15 ahead/1 behind before publication. Main delta publishes prior reports; merge coordination left to group 01. Original ZIP reviewed locally, not uploaded as binary by this report. Full local audit B01_15D02B_AUDIT_20261213.json accompanies chat. Group 01 may register scoped result.
