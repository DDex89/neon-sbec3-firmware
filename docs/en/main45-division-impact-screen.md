# MAIN-45 — division dependency screening

2026-12-05. Read-only source examination pinned to b21e7ead08f035d7426d07335b111d5d7d701872. This is a new lexical dependency screen, not an emulator run or full control-flow proof. It follows the documented CPU16-DIVISION-REFERENCE-01 findings and the MAIN-45 interim evidence review.

## Cross-family routine screen

Nine bank0 source files were fetched. For each of the two named routines, the scan starts at the exact entry label and ends at the next named routine heading. Comments and standalone labels were excluded. Counted instruction lines, direct call mnemonics and IDIV/FDIV/EDIV/EDIVS sites.

| Source | FilterWord instruction lines | FilterWord division sites | Lookup2D instruction lines | Lookup2D division sites |
|---|---:|---:|---:|---:|
| 04887050 | 16 | 0 | 128 | 3 |
| 05293013AC | 16 | 0 | 128 | 3 |
| 05269854 | 16 | 0 | 128 | 3 |
| 05007038 | 16 | 0 | 128 | 3 |
| 05293148AA | 16 | 0 | 128 | 3 |
| 05269833AH | 16 | 0 | 130 | 3 |
| 05269833AI | 16 | 0 | 130 | 3 |
| 05293190AC | 16 | 0 | 130 | 3 |
| 05032017AA | 16 | 0 | 130 | 3 |

All nine extracted FilterWord and Lookup2D bodies have one RTS and zero direct JSR/BSR/LBSR sites. The 27 lexical division sites in Lookup2D are IDIV, not 27 executed events. FilterWord has no division in the examined bodies; MAIN-37 establishes cross-family normalized identity and MAIN-39/40 reports exact-ROM isolated tests. This screen does not qualify the other instructions or exclude emulator issues outside the four named division instructions.

## Selected composition dependencies

For representative C1 (05007038) and G (05032017AA), additionally screened MapTpsFilters, ReadMap and named raw-scaling helpers. MapTpsFilters contains respectively four/five direct Lookup2D call sites and five FilterWord call sites each; no division directly in its own body. ReadMap contains no direct division; its selected callees include a fallback helper and raw-scaling helper(s). The raw-scaling helper bodies have no direct calls or division; fallback and any other transitive transfers are not qualified by this screen. C1 correction helpers each call Lookup2D. These are static dependencies, not proof that every test reached a division or exhibited the documented flag issue.

## Evidence disposition

- MAIN-39/40 isolated FilterWord: 131,328 historical calls across 12 images; no identified dependency on the four division operations in the nine screened source bodies. Retain historical evidence with this scoped exclusion, not global CPU16 qualification.
- MAIN-39 Family C correction: 8,192 historical calls; division-dependent helper present. Review against corrected baseline and instruction-level traces before upgrading the claim.
- MAIN-41/42 selected acquisition/rising-filter composition: 17,856 historical calls across all 12 images. No direct division in representative C1/G acquisition bodies; full transitive and actual-path exclusion not yet established.
- MAIN-43 selected nominal temperature-dependent composition: 43,200 historical calls. Lookup2D is a direct dependency in both representative filter bodies. A future replacement runner should distinguish selected interpolation coverage from pure history updates and have a new evidence identity. Original runner recovery is not blocking the other work.

These four disjoint historical categories sum to 200,576. No fresh CPU16 calls or newly passed assertions are claimed here. The division finding does not prove an actual discrepancy in any previous ROM scenario; the affected instruction conditions and actual paths must be established independently. No firmware/ASM/FLASH/XDF/calibration/emulator/CI/hardware changes. MAIN-45 and B03/B04/S01 OPEN.
