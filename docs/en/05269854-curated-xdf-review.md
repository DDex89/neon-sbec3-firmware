# CAL-XDF-17 — curated research XDF and exact-ROM readback

Russian version: [../ru/05269854-curated-xdf-review.md](../ru/05269854-curated-xdf-review.md).

Source pin b9fb95a7ac2667ec7b91d28ca6c5cfbe3ef177c3; initial register 146 entries, S01 OPEN. Six project heads checked; prior CAL-SCALARS-16 admission inventory reused. Exact ROM is the same previously SHA-256-verified ReCore blob e61e8c99813e95d2cfb4c8327c58bb2922fd01d0 at 93e9658ba48077c5a859d703110e9eca15de09ad, 131072 bytes, SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38. Annotation blob ea56a326628d9e155341c434a9171307f70fd275 matches the admission record. No repeat CPU16 replay.

## Research candidate

[Separate curated XDF](../research/05269854-curated-candidate.xdf), commit b58a1155de08af10a5258e2c888e625f511f3490. Constructed from published XML plus the exact-ROM curated inventory using the existing generator's XML conventions, not by running tools/xdf.py. 121 nodes = 45 tables + 49 constants + 27 option flags, 84 additions (39 tables and 45 constants) compared with published 37. Preserved all original 37 IDs and 33 nodes structurally unchanged; only the display y axes of WotFuel, WotSpark, PartThrottleFuel, PartThrottleSpark replaced. Both MAP row-axis groups now use stock-derived raw counts from $0483/$048F, rather than mixing kPa and raw. Labels are approximate inverse scale positions, not editable independent pressure axes and not live-linked to scale-table edits. Regenerate after editing scale curves. Existing stock payload addresses, axis/value formulae and signedness of the original nodes unchanged.

## Independent readback

[Machine-readable check](05269854-curated-xdf-check.json), commit 848b24b1907a1764fec285a16e4c89a820dc2160. Re-fetched candidate from GitHub, parsed XML structure with a limited independent stack parser, verified exact ordered cell addresses, element widths, counts, stride, signedness and equations against ROM table headers and annotations, evaluated stored values and checked plausible unit ranges, original IDs and unchanged-node comparison, category references and 27 flag addresses/masks/descriptions. Inverse MAP labels checked against forward piecewise-linear scale (within 1.01 position counts); not native Lookup2D rounding replay. 121 unique IDs and titles, 1306 non-flag data bytes, no duplicated data cells or overlaps with option bytes; 27 flags (18 stock set). Zero errors and zero warnings in this limited independent check. This is not execution of stock tools/xdfcheck.py, not a full-coverage check, not a standards-complete XML validator or TunerPro compatibility claim. No new ROM/bench/CPU16 execution.

## Stock generator gaps

Inspection of tools/caltables.py shows its backward walker stops at JSR/RTS/RTI and is limited to 14 instructions. Calibration in tools/gen_source.py only uses ordinary table annotations to decorate discovered tables; it does not automatically force a table from the tables dictionary. This explains a likely discovery gap for $403E (X loaded before EepromReadByte, consumed after return), and means adding metadata alone cannot guarantee that the stock generator emits that curve. No generator patch or untested manual override made. A follow-up should compare generated item spans with the curated inventory, add a ROM-scoped explicit layout mechanism or narrowly validated call-preservation rule, and run the native generator and checker against the exact ROM. Also audit inferred INPUT_UNITS on unqualified raw axes; reference names are not sufficient proof of physical scale. The existing checker checks table span and z dimensions but does not independently enforce every exact expected axis address or stride; retain the stricter curated readback as complementary evidence.

## Residual queue (unchanged from CAL-SCALARS-16)

139 unit candidates: 42 pressure, 23 rpm32, 33 rpmw, 28 temperature, 8 battery voltage, 2 raw, 2 spark, 1 signed spark. No new scalar metadata promoted in this XDF pass; annotation pin retained. Prioritize direct raw pressure comparisons separately from differential/raw ADC offsets, then derived RPM/temperature lanes. Broad scratch 351-element output previously reported is not regenerated here; its exact coverage and differences remain open.

Published xdf/05269854.xdf, source ASM, original FLASH, calibration values, generator code and CI unchanged. Research candidate is not approved for flashing. Next: native generation / xdfcheck, TunerPro opening, exact $403E discovery and remaining scalar/axis qualification. S01 OPEN.
