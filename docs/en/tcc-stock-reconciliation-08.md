# TCC-08 — extended nominal calibration comparison and application evidence

Date: 2026-12-05. Predecessor: [TCC-07](tcc-stock-reconciliation-07.md), 65196435653a442a92480cc5412e236dfc7c088e. Scope: read-only table comparison and documented vehicle applicability.

## Input identity

Recovered five original files from the owner's file library and recomputed all five SHA-256 digests against roms/README.md. The archived 05293063AC(1).bin consists of two identical 131072-byte halves; the normalized first half matches the manifest for 05293148AA. The AJ file matches the manifest for 05269834AJ. AH, AI and 05007038 were reread as comparison references, not counted as new coverage.

Named table locations taken from annotations/ports/05293148AA/tables.json (blob 023fe2948f896090c0321d364e2c4b8c3ceb045a) and annotations/ports/05269834AJ/tables.json (blob 7460e92189d2f0fd1b77a30f454495c5e80fc81b). Format from docs/en/calibration.md. Local read-only Python comparison checked count, record length and strict axis order; all five input digests matched. Both new ROMs have counts 5/1/5/1 and unsigned flags in all four records. Complete active records compared, excluding unused slot padding.

| New ROM | Family | Application evidence | Exact records vs C (05007038) | Exact records vs D (AH) | Exact records vs E (AI) |
|---|---|---|---|---|---|
| 05293148AA | C | 1998–99 PL Neon SOHC manual, FCA service listing | 4/4 | 2/4 | 2/4 |
| 05269834AJ | E | 1998 FJ automatic, FCA service listing | 2/4 | 4/4 | 4/4 |

The comparison against C for AJ and against AI for 148AA follows transitivity of the observed exact active-record equality. The two minimum records are shared across C and D/E in the observed scope. Eight additional records (24 point pairs, 64 active record bytes), all structurally valid. Five source files read in this cycle, two additional unique ROMs. Cumulative reported TCC-07 plus TCC-08: seven ROMs, 28 records, 76 point pairs, 208 active bytes. TCC-07 historical F/G evidence was not independently rerun in this cycle.

## Applicability

Application evidence source: docs/en/images.md blob 17ea4aa6d69527735631888d7da01d93036ba8af and docs/en/emissions-calibrations.md blob 6b3afc3578f3d60bc0a3397458f6d6a3efc74f0d. The latter identifies FCA service report printed page 308 for AI/AJ, and p.314 for 148AA. P5007038 is documented as a DOHC manual application in the Mopar catalog. This is repository-documented external evidence, not a new independent review of the original OEM PDF. Table equality across AI/AJ does not establish controller interchangeability, enablement, or actual engagement; neither engine nor transmission application can be derived solely from these four records. The five remaining A/B ROM variants have no exact match for the four named tables in the reviewed per-ROM annotation inventories; absence of annotation is not absence of functionality.

## Disposition

CLOSED for eight additional named table records and documentary application reconciliation of C and E pairs. A/B mapping, G application, additional scalar values, physical units and dynamic/physical qualification remain OPEN. No new CPU16/HC11 execution, no firmware, calibration, XDF, CI or hardware changes; no private binaries published.
