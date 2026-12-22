# IAC07 — division incident evidence and Group05 handoff

2026-12-16. **Observed model halt confirmed; underlying cause OPEN.** Group07, exact historical 05269854 only. This is an offline incident triage, not a proposed calibration, model policy change, or successful native execution.

## Primary evidence

Actual mounted original 07_IAC_REGULATION07_20261215_013759_672101.zip inspected using Python zipfile/csv/json/hashlib. CRC PASS. Independently recomputed:
- Archive SHA-256 673ab37eeccb4620fdf45b50f03e675374fde5ae6c0bfee5f229e2ecdfac1b3a
- trace.csv SHA-256 f1f1836927aa6faf59cc443cd2f359a09aa2297495eb5ce6a21d21c140911996
- full.log SHA-256 246f95a378efd50e715b6e77fb3d8b851c953fb85aa6e506ab31a81159001533

Published original commit 30af14362253f370ffda1c8494b92b17fa3a0fc6, blob d67399eac3d105e1fcc977fbfe75db32d8de3ee8, manifest status PUBLISHED_REMOTE_SHA256_VERIFIED. Owner source c1c27611af370f5a1e6a0342215c2caac6e066d6; ROM digest aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38 per owner log. No fresh underlying ROM rehash. No archived executable run.

Both summary and traceback independently identify one signed division quotient-overflow halt at 0x0A414, decimal 42004. This is not a divide-by-zero report. Source read at the exact historical revision: bank0 blob a29905d26d99f79d36cf41ae991b0f764dea5b11, lines 12563–12835; fixture tools/crank_cam_fixture.py blob 095e72114092887429cb8c0abbbee068cd15514f, lines 625–677. Source location lies within the recorded RPM routine; the fixture's signed divide handler explicitly halts on a quotient outside the signed 16-bit range under its selected strict policy. This establishes what the model reported, not whether its operand provenance, instruction semantics, or the physical ECU would be equivalent. Preserve the halt.

## Last recorded boundary versus completed prefix

Boot clock 271032. Exactly 454 RPM_ROUTINE_IN and 453 MAP_ROUTINE_IN records; 453 completed ordered pairs. The final unmatched RPM entry is seq3444, clock 92575018, 5.501746296882629 model seconds after boot at 16777216 Hz, in stage4. The exception record provides an instruction address but not an exact fault clock, CPU operands, or intervening instruction history. No later boundary or END.

New retrospective comparison of every RPM entry before the last: 12 distinct completed-prefix segment codes. No previous entry has the final segment code8010 or the final joint (segment_rpm, idle_target_candidate, decel_reference_candidate) tuple (8010,7552,0). Exactly one earlier entry matches the last sampled three qualification bytes (state_0669,state_066a,state_0667)=(64,0,2): seq3415, clock91771602, stage3, segment code7652. It has a following MAP entry seq3416 and manager return seq3417; final entry has neither. This comparison does not recover the actual division operands or establish a threshold. Similar sampled qualification bytes do not prove identical internal admission or execution history. Do not infer an operand from a prior boundary or identify a unique cause.

Both the last and earlier selected RPM entries have target=position=150. Original failure verdict and 453 previous valid arithmetic observations retained. The 453 observations are reused, not new independent coverage.

## Requested dependency review

Group05 HEAD 448ea8e963dd65ed59a76e12a1c394bf763497b3. New synthetic device binding report 9652627e509c61267e1b38af37554d65f83556ef concerns toy mapped byte accesses, not this incident. Ask Group05 to identify whether existing qualified model evidence already resolves the exact historical signed-division incident and its operand provenance. If additional evidence is necessary, the minimum diagnostic record is the original instruction identity, actual pre-instruction operand registers, model flags, relevant producer provenance, fault clock, and exact source/ROM identity; record the original outcome without suppressing the halt or changing the execution conditions. Do not classify physical behavior from the historical model. No requested firmware, calibration, admission, or overflow-policy changes.

Group03 current pinned constructor host PASS does not resolve naturally learned TPS or restart state restore; no new lifecycle evidence. Group02 HEAD unchanged since previous review. Existing group07 fixed base retained; no merge/rebase.

Disposition: incident evidence isolated, handoff ready; active IAC regulation remains BLOCKED_DEPENDENCY. No new native run, additive global coverage, firmware, calibration, XDF, common emulator, CI, hardware, central registry or other group branch edits.
