# CAL-DISCOVERY-30 — curated XDF metadata and category convention

2026-12-05. CAL29 four document/register commits found in SBEC3 and ECU Test Bench. Consolidated inventory blob 079e995f1dd3e1271e00c34cacda2f7a54a5b714 retained, 583 spans/8175 bytes. No new inventory admission.

## Independent published XML readback

Existing curated XDF blob 5dcd713b2381518a030f12671e5039688b766122 retrieved. Bounded JavaScript stack tokenizer checked the actual text, not a general-purpose XML parser. Root XDFFORMAT version 1.60, zero unbalanced nodes, 45 table nodes, 49 constant nodes, 27 flag nodes, 121 unique item IDs, no blank/duplicate titles, 135 table axis nodes. Header base offset zero and binary region 131072 bytes. Flags counted, not independently requalified here.

Initial direct category index comparison yielded nine apparent missing references. Canonical tools/xdf.py blob 8861d97dba4038d4cf9c5688d69c52ae0135c4e8, lines 71–86, explicitly uses zero-based CATEGORY headers and one-based CATEGORYMEM category values. Recomputed according to this generator convention: 14 categories, 121 references, zero invalid references. No XDF or generator change required for this issue. TunerPro compatibility not independently tested.

Against prior curated check evidence blob 828aed0ff8279911a9a0bafbd573850b9a6416f6, independent lexical comparison of numerical node metadata matched all 94 table/constant titles and 139 embedded components by cell count, equation string and signed flag. Zero discrepancies. Does not re-establish physical units, evaluated numeric values, or all flag semantics. Existing actual curated XDF only, not full generated XDF.

## Open lifecycle questions

CAL26 source evidence for initialization and later adaptive read/update remains the current baseline. Search of existing idle-adaptation documentation and Sub_0A626 references did not establish a new persistence or restoration proof for the two arrays. Do not infer EEPROM retention or reset behavior from initialization alone. Lifecycle remains open; no additional source qualification asserted.

## Limits

No fresh ROM read/hash, DNS probe, native Python regression, actual native generation, TunerPro, CPU16 or bench run in this pass. No ASM, FLASH, stock calibration, XDF, either generator, CI or hardware changes. S01 OPEN. Next: separate confirmed initialization/runtime evidence from reset/persistence hypotheses and qualify with appropriate read-only evidence; full native XDF check remains outstanding.
