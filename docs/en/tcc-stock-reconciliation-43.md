# TCC-43 / MAIN-74 — monitor filter recurrence (2026-12-14)

**SCOPED TRACE ARITHMETIC PASS, 504/504 paired comparisons.** Group07 only. Inspection HEAD cdfc86706eeddabe0f3679594b86546270649e7c; reuse TCC-41/42; no new ECU execution. User reports host DNS resolved; this is not an independent test of network access in the assistant environment.

## Primary input and source
Actual local Python read-only analysis of 07_TCC41_20261213_035033_334092.zip (98562 bytes). SHA-256 independently recomputed 81f758b5e3991466a17913118be0dcff7a2b3c069027b8e61fa26d9ee6bd495c; outer CRC PASS, all 9/9 manifest digests match. trace.csv SHA-256 fdb6432941d9694864d4735991c6b4e0052aed7d56e08b095eac84c916073c4a, 4528 ordered rows. Pair 252 MONITOR_IN/OUT by ordinal. Source c1c27611af370f5a1e6a0342215c2caac6e066d6; pinned bank0 a29905d26d99f79d36cf41ae991b0f764dea5b11 lines18709–18768 (Blend16), bank1 d52ae25c07425b84b3b70d4dba4e6aa60cfc4d26 lines9629 onward (TccMonitor). Owner profile WSL2 Python3.14.4, 05269854 SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38; ROM and dependencies not independently rehashed. No code from archive executed.

## Source and independent arithmetic
Selected monitor calls convert the input bytes to 16-bit values by shifting left eight bits; blend against prior filtered words using separate coefficient operands. The ordinary blend rounding is toward the target, rather than round-to-nearest. For old word W, byte x, coefficient k, delta D=256*x-W, the compared expression is W+sign(D)*ceil(abs(D)*k/256), with zero increment when D=0. This is a selected ordinary trace reference, not full-domain helper qualification or proof of all writers.
Local Python enumerated candidate integer coefficients 0..255 independently for each recorded channel, testing floor, nearest, truncation and target-directed rounding. Target-directed rounding with k=25 is the unique coefficient yielding full agreement for each channel. Coefficient is inferred from observations and source arithmetic; exact calibration byte values were not independently read from ROM. Best nearest results: TPS137/252, ratio200/252, both k25. Target-directed matches TPS252/252 and ratio252/252. TPS directions 170 upward,59 downward,23 equal; ratio91 upward,161 equal. Consecutive monitor return-to-next-entry words agree 251/251 for each channel. No claim of exhaustive instruction-level behavior, independently observed coefficient loads, ratio sensor calibration, or other ROM equivalence.

## Observed settling
TPS word has 8 fractional bits relative to input code in this selected representation. Monitor entry spacing min/median/max 11.999130/23.923278/25.304794 modeled ms (251 intervals). For each stage compare first observed monitor return within one input-code unit (256 word units) and exact target, relative to first monitor entry of that stage.

| Relative TPS | Initial word | Final word | Target | First within 256 (call, model ms) | First exact (call, model ms) |
|---|---:|---:|---:|---|---|
|37|0|9464|9472|35,801.001|not reached|
|42|9464|10752|10752|16,359.195|53,1244.152|
|32|10752|8192|8192|23,526.457|59,1387.792|
|37|8192|9472|9472|16,359.079|53,1244.249|

For the ideal unquantized first-order model alpha=25/256, with fixed median interval, equivalent time constant 232.808 model ms; not actual physical time constant or a guaranteed settling bound. Retain prior generic filter math coverage without recount.

## Disposition
One reused owner trajectory, 504 new retrospective arithmetic comparisons, zero new independent native cases. Selected monitor filter recurrence and representation corroborated; physical, exact coefficient provenance, ratio downward behavior, full helper domain, active baseline learning, retention and changed-baseline TCC integration remain OPEN/DEFERRED. No repetition of the same holding scenario. Next group07 action: reconcile independent ordinary lifecycle evidence availability; request group03 fixture provenance rather than modify its files. FCC V9 original still required for primary reanalysis; DNS resolution on owner host does not establish archive availability. No firmware, calibration, XDF, common emulator, CI, hardware, shared register or other group edits.
