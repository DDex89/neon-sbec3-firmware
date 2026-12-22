# GROUP07-DEPENDENCY-CROSSWALK-01 — exact 05269854, group03/group05 readiness

2026-12-15. **DOCUMENTARY IDENTITY PASS; lifecycle and IAC fault attribution remain OPEN.** Group07 inspection: Stock 4c69df90ea8633547ed569cc3fdbd00758d8c186; Bench b5bee988d0f6e4bf93afe75082d5c1b6b46534c2. Read-only neighbouring refs: Stock group03 9597bbc69d24e79848989ce82f3d1cab879d593c; Bench group05 7dce28235071c8a7ee070bedfdd800c051da24c9. Compared to main at inspection: group03 +56/-0, group05 +84/-1, group07 Stock +40/-0 and Bench +5/-0. No merge or synchronization of another group's branch.

## Selected identity comparison

Read complete, untruncated Git trees at four immutable Stock revisions: A=804af3afbc053940aba680dd3c234df2c558ce55 (group03 historical model), B=c1c27611af370f5a1e6a0342215c2caac6e066d6 (group07 historical observation source), C=9597bbc69d24e79848989ce82f3d1cab879d593c (group03 current), D=4c69df90ea8633547ed569cc3fdbd00758d8c186 (group07 current). Eight selected paths present at all four pins (32 tree entries).

| Path | Common blob or historical A blob | B/C/D |
|---|---|---|
| tools/cpu16.py | 9da4a5068bda97cd35f7b0f7556c166edeee2085 | same |
| tools/cpu16frames.py | 2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7 | same |
| tools/cpu16sim.py | 6d3b53e241085d4f686af59a06cb5a3c05315d37 | same |
| tools/cpu16_isa.json | 7cc7427ae08bd042e4ec007aab8f3458257d5742 | same |
| tools/build.py | 76ca08951e21a5f2e41dad7a9702cff89e97dde3 | same |
| src/05269854/bank0.asm | a29905d26d99f79d36cf41ae991b0f764dea5b11 | same |
| src/05269854/bank1.asm | d52ae25c07425b84b3b70d4dba4e6aa60cfc4d26 | same |
| tools/crank_cam_fixture.py | d7a0543a9dc427ccf768d5a93d2e177f3edce901 | 095e72114092887429cb8c0abbbee068cd15514f |

Seven paths identical across all four pins, eight across B/C/D; A versus B differs only on selected fixture path. These are direct tree metadata comparisons, not fresh byte hashing or complete dependency closure. Group03 ROM-PROFILE-03 report (9c0fecbf80edc124b163cfaf8c933b8f032efcdd) had already identified the historical fixture delta, so do not claim a newly discovered change. The new comparison confirms the selected group07 observation pin and current group03/group07 refs agree. No automatic transfer of historical constructor or retained-state qualification through this delta.

## Group03 dependency

Read individual-profiles/05269854.v1.json (cab0e19bc30bfe9ab477c8f7c7b8f018e8c73f76) and profile provenance (d86fbde070b6b642c5a40cc483120cd175b5f88e). Exact part, image size 131072 and digest aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38 agree with group07 historical identity, independently read back in TCC45; no fresh binary readback in this cycle. Group03 profile is documentary, runnable=false, automaticSelection OPEN, stateRestore OPEN, approvedRetainedStateCompatibility null, ordinaryLifecycleQualification PARTIAL. Constructor report 3b480a614c5fa7b85ed24a0d77aaec1456934390: 27/27 host checks on historical A, zero CPU steps, separate construction from synthetic inputs; populated actual profiles and retained state lifecycle not qualified. Group07 requires no constructor duplication.

Read B02-primary-artifact-links-2026-12-15.json (9f7130c5f715059372dcec6a3cbde1eca75e32e6). Fourteen indexed records, including existing lifecycle, keyoff and warm topics. Topic-level links do not establish the TPS-specific learned-value observation. Keep the group's original historical credit unchanged. No nested archives reopened. Remaining request to group03: qualified ordinary exact-image lifecycle evidence with retained state provenance and observed TPS baseline; evidence must distinguish initial, learned and restored state. A matching image hash and a successful isolated constructor are necessary context, not proof of runtime equivalence or retained-state correctness.

## Group05 dependency

Read fixed handoff b1effc38c4142bbbd501e9f9f88a579ba850ad41: prospective 793 fixed forms, 11 pending batches and coordinator admission pending in that report; 49 nonfixed forms excluded, observed/physical CLT null. Read MMIO primary publication report 5303940cb3a1a6cc6e61f0d9c77cccdd59358722: original requalification publication complete; retrospective 335 documentary checks over 16 existing scenarios, no new CPU execution; live integration remains open. Neither report provides incident-specific diagnosis of IAC-REGULATION07 signed division halt. Group05 tree inspected (2084 entries, untruncated); no dedicated IAC07 report found by selected filename search. This does not rule out relevant work elsewhere. Preserve the original IAC07 BLOCKED_OR_FAIL and prior prefix-only observations; request incident attribution under its pinned environment from the model owner before any further execution. No workaround, suppression of halt, or claim of a firmware defect.

## Handoff

Identity gate for the selected paths: PASS. TPS learning/retention: OPEN; IAC active regulation: OPEN; physical DEFERRED. New documentary cross-group comparison only. No new native cases, no extra coverage credit, no archived executable run. Group01/03/05/11 can use this report, receipt not confirmed. No firmware, calibration, XDF, CI, hardware, other-group or shared registry changes. Bench workflow at inspection pin 8aec420b7bbd648acb9ccb68aa33b65c9f212bad is manual-only; no dispatch. Publication restricted to group07 Bench branch.
