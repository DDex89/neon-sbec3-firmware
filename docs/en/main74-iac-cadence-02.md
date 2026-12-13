# MAIN-74 / IAC-CADENCE-02 — nominal nine-tick driver cadence correction (2026-12-13)

**STATIC PASS: ordinary driver reload is nine, not eight. Published native medians corroborate corrected nominal period. Actual event-level cadence and physical qualification remain OPEN.** Group07 only.

Inspection HEAD 01cb011d17f2ed8f0bcdfc04bc9c51f87de5c7a1. Target 05269854; bank0 Git blob a29905d26d99f79d36cf41ae991b0f764dea5b11. Independently fetched the same bank0 at both original owner-reported trace source revisions befa928fa621d714e148296d176f3d2fbc0958fe and a5be9643e32ec3e4576a9dd696b70aa7f29bca80 and at inspection HEAD. All three identical blobs contain the same ordinary PIT counter sequence, lines 5828–5834: decrement, skip on positive result, reload literal 9, invoke IacStepperDrive. Thus an uninterrupted sequence starting with the ordinary reload reaches the next invocation after nine eligible decrements. The earlier assumption of eight was a documentary reference error, not evidence of an extra emulator tick or firmware defect. The selected source at 04887050 bank0 blob 4b588fa332115c59ed2ec72bea10d6ed20ff3084, lines 7902–7908, independently corroborates the same ordinary reload structure; no new B01 qualification or cross-family timing claim.

The ordinary PIT handler also has an earlier conditional path that can skip the counter block. Therefore the nine-eligible-tick contract does not guarantee every ninth hardware interrupt, wall-clock latency, every invocation during startup, or physical motor displacement. A lexical scan of the two selected 05269854 source banks found the direct named numeric counter operand at the decrement/reload only; this is not an exhaustive alias or overlapping-write census. No executable changes.

## Corrected nominal arithmetic

Reuse the documented nominal PIT interval 0.8544921875 ms and foreground reference 14 PIT ticks. Compare the two previous published native trace summaries in main73-adaptation-admission-cadence.md (blob 06c5d3a1c0cda2afee61ebbe0ea8035a1d6fba57).

|Quantity|Superseded reference|Corrected reference|
|---|---:|---:|
|Driver opportunities (eligible PIT ticks)|8|9|
|Driver interval (modeled ms)|6.8359375|7.6904296875|
|Driver opportunity frequency (Hz)|146.285714|130.031746|
|Foreground interval (modeled ms)|11.962890625|11.962890625|
|Joint ideal period (ticks)|56|126|
|Joint ideal period (modeled ms)|47.8515625|107.666015625|
|Foreground intervals in joint period|4|9|
|Driver opportunities in joint period|7|14|

Both published nominal/dynamic native medians 7.690430 ms agree with the corrected reference at their published precision (difference 0.0000003125 ms, about 0.0000041%). Their reported range 7.007957..8.375645 ms remains distinct from the ideal and requires event-level explanation. Prior reported manager medians 11.963725 and 11.963367 ms remain consistent with the separate 14-tick nominal reference. No new physical timing measurement.

For the corrected ideal schedule, enumerated the nine possible driver phase offsets over 126 ticks, with nine half-open 14-tick foreground intervals per offset. Each offset yields 14 driver opportunities, five intervals with two and four with one. This is 81 modeled interval counts plus nine total-count checks, not native cases; no assumption about ordering of coincident events. Earlier 8/14 schedule composition remains valid only as abstract arithmetic and is superseded as a stock 05269854 reference. Do not recount previous model or native trajectories.

## Evidence boundary and remaining gate

Previous owner archives MAIN74_IAC_20261207_010202.zip (registered SHA-256 f9207e4dac3a509360deaaee34d8dd40f853bdf05f6347ec163f118c3e251319) and MAIN74_DYNAMIC_20261207_014805.zip (registered SHA-256 0f32c30cb597c5eca0da9c74163563ba5322a679e4268232d010585deeb1c70c) were not reopened here; they are described as owner-held in the existing report. Native medians reused from that report; no fresh ROM read, CPU execution, or independent timing trace. Registered ROM 05269854 SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38 reused, not independently rehashed.

This report supersedes the eight-tick nominal reference in MAIN-74-IAC-NOMINAL-SCHEDULE-COMPOSITION-20261206 and the claimed +12.5% discrepancy in MAIN-74-IAC-CADENCE-OBSERVATION-CROSSCHECK-20261207. It does not erase the original trace evidence. Next distinct task: correlate ordinary PIT events, driver entries, manager entries and digital command observations on a common model clock; reuse original trace if available, otherwise a short passive offline observation. Do not rerun the two earlier long trajectories solely to reproduce their medians. Distinguish timing of digital commands from physical movement. MAIN-74 IAC nominal reference corrected; event-level and output/regulation qualification OPEN; physical DEFERRED. Group01 owns shared registry; no other group, firmware, emulator, calibration, CI or hardware changes.
