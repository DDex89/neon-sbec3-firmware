# CAL-SELECTORS-14 — residual lookup paths and special formats

Russian version: [../ru/05269854-calibration-selectors.md](../ru/05269854-calibration-selectors.md).

Source pin: 9590c6a6f9ae8be4aeb7080d328696af2d6d3cc8. Reuse [CAL-SEMANTICS-13](05269854-calibration-semantics.md), the catalogue's exact-ROM OPTION/XDF, BARO, fuel and spark evidence, and the existing [04887051 offset comparison](../diffs/04887051_05269854.md). Register-before check: 107 researchDeltas, S01 OPEN. No repeated native execution claimed.

## Residual conditional table selection

[Path inventory](05269854-calibration-selectors.json), corrected version c9279a082c3e7c26b26fb20e5e13db8536dacd65. Start at each immediate LDX for the 30 residual tables; follow both outcomes of direct conditional branches (including BRSET/BRCLR) and direct jumps until Lookup, another call, return, X overwrite, unresolved destination or bound. All 30 have a syntactic path preserving X to Lookup in both ROMs. 46 such paths per ROM; terminal-class multisets agree for all 30, with no unresolved or bound exits. Examples $1DF4 selects $1DE8 only on the alternative branch; $2081 has two distinct load sites. This closes the missing direct-selector link from the 289+30 regular-header inventory, not complete equivalence of path predicates, feasible execution or output units. First exploratory walker missed BRSET/BRCLR and yielded 17/30; discarded and corrected. No native execution or branch feasibility proof.

## Special format evidence

[Raw table and consumer inventory](05269854-calibration-formats.json), d405c5656fd91da214765ff1fb9f4c4377d9a8fc. Lookup2D normalized source bodies match 151/151 lines in 04887050 and 05269854. Existing 04887051 same-offset full byte-delta report has no changed range in the checked Lookup2D interval $0E400..$0E512 or RawScaleF4 interval $1232A..$12337; this reuses that comparison, not an independently decoded sibling CFG.

- Ten flag $40 tables, only two contain actual zero Y knots: $1A33 and $1E86. Interpolation interprets zero as 256; exact knot/clamped return is still the raw byte (zero). For $1A33, B=0 bypasses MUL, preserving the BARO correction (unity); otherwise B is the fraction. For $1E86, B=0 builds D=$0100, otherwise D=$00BB (BB denotes the returned byte), before EMULS. $0533 and $10EE have no zero stock knot but the consumers skip EMUL for zero. Do not display these using a plain X/256 equation without sentinel qualification.
- Four flag $10 tables: $06A6/$06BA (tip-in indexes), $1E7C/$1E90 (idle step scale). Interior interval returns the left knot; exact knot and clamp use ordinary raw return. Not continuous interpolation.
- 21 flag $20 tables, 15 have at least one negative stock knot; preserve signed output representation, including tables whose current knots are all nonnegative. This is an interpolation/representation check, not a proof that every named physical output unit is correct.
- Eight source-reviewed annotations added to the port dictionary, 12->20 tables, retaining raw for special values and pressure inputs. No published XDF expansion in this pass.

## MAP/BARO scale

Both direct MAP producers in 05269854 (startup and ReadMap) call RawScaleF4, with the same normalized arithmetic as 04887050: multiply ADC by $F4, add $15DC, saturate carry to $FF; retain high byte. Arithmetic model evaluated for all 256 input bytes: min(255,floor((244*ADC+5596)/256)); examples ADC 0->21, 113->129, 244->254, 245->255, 255->255. This is a source model, not native regression; prior shutdown audit already reports ADC113->129. Optional running averaging remains distinct from the scale routine. Startup BARO uses the scaled MAP subject to the existing gate; running BARO update was previously qualified. The target and reference therefore share the digital pressure domain and code scaling. The repository's X/2.428 kPa convention is a reference conversion, not an independent target physical transfer calibration; retain raw until sensor transfer/bench evidence. No additional physical temperature/voltage conversions asserted.

## Next gate

Qualify physical units from sensor conversion/bench evidence, complete remaining signed table semantic review and generate/check the full scratch XDF against the exact ROM. The previously reported 351-element scratch XML is not available in the checked repository view; no fresh xdfcheck/TunerPro result. Existing exact-ROM 37-entry XDF validation retained. No ASM, FLASH, stock calibration value, published XDF, CI, hardware or S01 state changes.
