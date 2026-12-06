# TCC-16 — owner-supplied 05269854 original FLASH reconciliation

Date: 2026-12-06. Scope: read-only verification of four previously documented nominal TCC calibration records. Preflight: shared register blob 64459c8791024c9bca1db55ee0ee0ede6bcfd207 (339 entries); TCC-10 and TCC-15 identify the missing original-image evidence. This stage prioritizes the newly supplied original over the previously planned TPS review.

## Original identity

Owner supplied original FLASH and EEPROM in the conversation. Local Python read both files. FLASH length 131072 bytes; SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38 matches the registered 05269854 image. EEPROM length 512 bytes; digest computed privately, no reference digest comparison or content interpretation. Neither input changed or published.

## Nominal active record comparison

Used the four previously documented table locations and exact numeric source records from TCC-10. Compared bytes directly, checked header equality against the reference, record length and strictly ascending multi-point axes. No padding or executable analysis added.

| Record | Points | Active bytes | Exact source match | Different bytes vs 04887050 reference |
|---|---:|---:|---:|---:|
| 1 | 5 | 12 | 12/12 | 5 |
| 2 | 1 | 4 | 4/4 | 0 |
| 3 | 5 | 12 | 12/12 | 4 |
| 4 | 1 | 4 | 4/4 | 0 |
| Total | 12 | 32 | 32/32 | 9 |

All four records valid and equal to the previously analyzed 05269854 source. Distinct SOHC ATX table content group independently confirmed. TCC-10 original-image evidence gap CLOSED for this limited table scope. Historical original-only coverage plus this new read: 12 ROMs, 48 records, 136 point pairs, 368 active bytes. The four records previously counted as source-only now have original-image evidence; do not increment mixed totals again. The other eleven images were not reread in this cycle.

## Disposition

CLOSED for 05269854 original identity and exact nominal table-content comparison. Overall TCC qualification OPEN: exact A/B per-table semantics, remaining diagnostic correspondence, cross-family VSS and processed TPS semantics, dynamic qualification. EEPROM functional interpretation not performed. Physical qualification deferred to final stage. No CPU16/HC11 execution or modifications to stock code, calibration, emulator, CI or hardware; no private binary publication.
