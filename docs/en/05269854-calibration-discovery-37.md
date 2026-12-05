# CAL-DISCOVERY-37 — native generated versus curated XDF compatibility

2026-12-05. Native Python ElementTree readback of CAL36 synchronized scratch output (SHA-256 ad4e29470fb3ea59821b4b8630d846c1405b97402608a9c1208caeaba6f6d645); compared with retained repeat file, byte-identical. Locally reverified original stock ROM (131072 bytes, blob e61e8c99813e95d2cfb4c8327c58bb2922fd01d0, SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38), curated XDF (blob 5dcd713b2381518a030f12671e5039688b766122), full geometry manifest (blob a168bbb0b6328da56cfb37b2b141df8383c2dfa5). No new generation in this pass.

## Native compatibility comparison

All 121 curated kind/title pairs exist in generated output (45 tables, 49 constants, 27 flags); 303 additional table nodes, including one separately inventoried condition-list node. All 121 shared items retain exact ordered EMBEDDEDDATA attributes, MATH attributes and category membership by category name (not raw category number); no differences in compared mask nodes. 84 descriptions differ. Four tables differ in display labels, with index sequences unchanged: WotFuel/WotSpark nine labels each are numerically equivalent (formatting only); PartThrottleFuel/PartThrottleSpark each differ numerically in seven of 17 y labels versus curated, and all 17 versus canonical. Display semantics still require review; do not infer physical correctness from storage geometry. No XDF or generator edits.

Only 4/121 curated IDs retain their corresponding item. Of the other 117, 106 old IDs now identify different items and 11 are absent. Both files individually have unique IDs; this is a cross-version compatibility hazard, not an internal duplicate. No automatic migration or remapping performed. Treat scratch output as research only, not drop-in replacement for curated XDF.

## Strict gate scope remains open

Re-executed original native geometry and envelope checkers on synchronized CAL36 output: envelope 424 items, zero errors, exit 0. Geometry 347/347 matched, no missing or errors, one extra, exit 1. Extra node matched the separately inventoried CAL21 condition-list header and declared payload shape (six rows of four bytes, 25-byte structure including header). CAL21 layout blob da5ea92d533dfed58c02ee6e79b4d79b6bff6023 fetched to verify classification. No interpretation of individual condition values, filtering, waiver or admission; strict failure preserved.

## Remaining

Review display-label provenance and stable-ID policy before considering release. Distinguish separately inventoried non-table structures from editable calibration inventory. Physical units, adaptation retention, TunerPro and complete discovery remain OPEN. DNS not retested in this pass; no full checkout. No new generation, ASM, FLASH, stock values, XDF, either generator, CI or hardware changes. S01 OPEN.
