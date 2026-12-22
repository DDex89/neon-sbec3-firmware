# VBAT06 — owner native output observation and independent intake

2026-12-16. **NATIVE_VBAT_PIT_OUTPUT_OBSERVATION_PASS; independent recorded-output comparison 1355/1355.** Group07, exact ROM 05269854, offline model only. Bench inspection 56f4eadfa6bfce2ed148a7c60f7284f3f158ea65; Stock runner publication b31388ac47e4e124f3f9b1886337948ca2493075.

## Original evidence
07_VBAT06_20261216_085052_929619.zip, 65542 bytes, SHA-256 41cc2b878b4e4625f12249dc2bb0fb690394110463501e9a358324df1e9f0a82, Git blob 56fc9cb410fc9d97e16eb81201ace87c933a090b. Actual mounted archive independently read with Python zipfile/csv/json/hashlib/ast. Six CRC members PASS; complete five-member SHA256SUMS coverage, 5/5 matches. Runner AST parse PASS; runner SHA-256 f00fea2d0639316313b36ad12bb19fef48b78af33b3c7efed4131b25a2fbdb74, Git blob fc5810a6d00ae1eefdd4f8c719b47e49bb0082a5 matches published Stock runner. Observation JSON SHA-256 8b1ff4b28cc61ce575c7a70cbd6c38fe9d0024b77850219e2c91b27c999c4b2c. Original source c1c27611af370f5a1e6a0342215c2caac6e066d6, nine dependency pins and ROM SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38 reported PASS in owner log. Underlying ROM/dependency bytes not included, no fresh independent rehash. Owner Windows 10 Python 3.14.3, ordinary Git fetch succeeded. No archived executable run by reviewer. The archived original log contains a local temporary path, preserved unchanged within the private evidence repository; not reproduced here.

## Actual output observations
Independently recomputed all recorded output comparisons from raw operands and observed registers/RAM rather than trusting the recorded match flag.
| Path | Completed captures | Comparisons |
|---|---:|---:|
| PIT local correction, coefficient 0 |3|3/3|
| PIT local correction, coefficient 8 |1050|1050/1050|
| CalcDeadTime shift/store representation |302|302/302|

PIT output reference for observed k=0 or 8: min(255,floor((raw*(248+k)+128)/256)). Both result accumulator and exchanged register high byte agree. All 1053 raw operand captures match the corresponding active PIT ADC query by code, clock and stage. All 1053 capture records ordered; 1052/1052 consecutive capture windows nonoverlap. All 302 deadtime captures ordered, 301/301 consecutive nonoverlap. All 302 corrected-load captures match the separate CONSUMER_READ observation by code and clock. All 302 store words match the observed lookup byte times eight, both pre-store register and recorded RAM word. No incomplete PIT or deadtime captures. This checks representation and actual selected store, not independent interpolation/table correctness.

PIT coefficient 0 observed three times after BOOT (entry clocks 296394, 353744, 411084): raw224 -> local217; first MAIN coefficient change to8 recorded clock451798, first MAIN publication451864. First subsequent PIT capture entry468434 has coefficient8, raw224 -> local224. Boot clock271032. This establishes actual non-neutral **startup** PIT behavior at one raw code and one coefficient, not sustained non-neutral MAIN correction or arbitrary calibration reachability.
| Stage | Raw | Coefficient | Local output | PIT captures |
|---|---:|---:|---:|---:|
|0|224|0|217|3|
|0|224|8|224|260|
|1|200|8|200|264|
|2|232|8|232|263|
|3|224|8|224|263|

| Corrected load | Observed lookup byte | Stored word | Captures |
|---:|---:|---:|---:|
|224|21|168|150|
|200|26|208|76|
|232|20|160|76|

Nine loads still show previous-stage code after input changes (2/3/4), consistent with historical publication lag, not a new mismatch. No physical time or voltage conversion inferred.

## Repeat and scope accounting
2427 CSV rows, ordered clocks, exact histogram equals summary. trace.csv SHA-256 d8046d61dde24fa9173ec9784d20cb9f9f6ef275d303ecb135ac6dc97f7ffb61, byte-identical to the original VBAT02 trace reopened from local archive. Thus old query/publication/load observations are corroborated but must not be recounted as new scenarios. The new observation JSON is the added evidence. Summary reports run_ok true, zero CAM errors, zero divide overflow, one actual owner native execution; earlier PASS log print has newNativeExecutions=0 before final SUMMARY updates it to1. Preserve final summary accounting; no separate new run implied. No reviewer native execution. New unique scenario definitions zero; additive global coverage zero.

Close selected PIT-local output observation and selected CalcDeadTime shift/store output observation. Non-neutral startup PIT scoped PASS; sustained non-neutral MAIN, lookup table independent arithmetic, acquisition identity/clock, physical voltage and retention remain OPEN/DEFERRED. The previous nine-archive recovery manifest and 26/26 audit remain historical fixed-scope artifacts; this new original is a separate evidence addition, not silently included in those totals. No firmware, calibration, XDF, emulator core, CI, hardware, shared registry or other-group branch changes.
