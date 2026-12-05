# CAL-DISCOVERY-65 — independent nominal interpolation reference

2026-12-05. Arithmetic-only continuation after CAL64 provenance gate. Executed an independent JavaScript numerical sweep, no firmware excerpt, ECU interpreter, hardware or production calibration data involved.

Domain: signed endpoint difference d=-255..255; positive axis span s=1..255; integer progress p=0..s. Canonical signed start a=-128 for d>=0, otherwise a=127; b=a+d. This exhausts the difference/span/progress domain, not every translated endpoint pair. Translation by an integer k preserves directional interpolation because the delta is invariant and floor/ceil commute with integer translation.

Directional reference y=a+trunc(d*p/s). Independent weighted numerator n=a*(s-p)+b*p, compared with floor(n/s) for d>=0 and ceil(n/s) otherwise. All numerators and products are exactly representable integers in JavaScript Number. The largest denominator is 255, so nonintegral quotients are sufficiently separated from integer boundaries for the comparisons performed.

| Metric | Result |
|---|---:|
| Difference/span/progress tuples | 16809345 |
| Exact integral references | 635841 |
| Nonintegral references | 16173504 |
| Directional versus weighted reference mismatch | 0 |
| Offset-binary +128 reference mismatch | 0 |
| Output bounds violations | 0 |
| Monotonicity violations | 0 |
| Endpoint violations | 0 |
| Error >= one unit | 0 |
| Reverse traversal property violations | 0 |

Reverse traversal property: abs(reverse_result-forward_result) is zero for integral rational values and one otherwise. This is the expected directional-truncation property, not exact reversal invariance. Checked the +128 translation with a separately evaluated weighted numerator. A mathematical reference is now qualified for this defined synthetic contract; this does not establish that the OEM routine implements that contract.

No new stock execution, new unique ECU input coverage or proof of CPU16 semantics. Historical CAL56–62 numeric evidence remains provenance-limited per CAL63–64. Lookup2D Unsigned requires revalidation; signed format/root cause and S01 remain OPEN. No ASM, FLASH, core, calibration, XDF, generators, published runners, CI or hardware changes.
