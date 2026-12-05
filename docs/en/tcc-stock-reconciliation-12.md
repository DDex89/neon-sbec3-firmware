# TCC-12 — consolidated stock TCC evidence and coverage

Date: 2026-12-06. Scope: documentary evidence reconciliation, no execution or original-image reread. Predecessor TCC-11. Preflight: JSON register blob 4faa3ccb3354bc5c188e2dc4db3716ed2a400a55; SBEC3 index blob a0f910cd4e2291b2fa0e8f3a2a0320f1276a8f93.

## Evidence chain

Fetched all eleven TCC-01–11 reports both at current default branch and at the evidence commit in the register; all 11/11 pinned blobs match the corresponding current reports. No earlier report or historical register entry was overwritten.

| Report | Evidence commit | Scope reused |
|---|---|---|
| [01](tcc-stock-reconciliation-01.md) | 72659aa7480d1fb8ed0d30b3cfb62a6a3c11be8a | FCC and initial SBEC3 source structure |
| [02](tcc-stock-reconciliation-02.md) | 9cb41050762bfd7127c0cbd1e3f42fcd9c6d1e54 | A source operands and distinct 854 calibration |
| [03](tcc-stock-reconciliation-03.md) | 56269a5f98c404dda8daaaea1dc98ac817759c74 | C and 256-KiB source comparison |
| [04](tcc-stock-reconciliation-04.md) | 379504f8ca270ea23499992ad7053719a956c252 | B structural identification |
| [05](tcc-stock-reconciliation-05.md) | 8fdfb6c547911eb86147c225133450a6e9c5e076 | operand and calibration reconciliation |
| [06](tcc-stock-reconciliation-06.md) | ebd7d32e6a091f88887868f3365d4091b1f514e8 | catalogue scope and diagnostic annotation |
| [07](tcc-stock-reconciliation-07.md) | 65196435653a442a92480cc5412e236dfc7c088e | initial five-ROM table comparison |
| [08](tcc-stock-reconciliation-08.md) | 3f0f8376b88170716f58cce0f206f75d8c9904d6 | C/E sibling table comparison |
| [09](tcc-stock-reconciliation-09.md) | 73feae9fe140bb2a8a9e2426717a802e08be6a79 | A/B table inventory and reported original-image totals |
| [10](tcc-stock-reconciliation-10.md) | a70fba7cead525c2a0aee80309befbd85bfc8178 | 854 source table comparison |
| [11](tcc-stock-reconciliation-11.md) | b69e54c4714a378d2e7bb2f0da8face9160466fe | command-state annotation |

## Deduplicated coverage

Recomputed aggregate arithmetic from reported group sizes and geometry, without counting repeated observations as new original-image checks.

| SBEC3 content group | ROMs | Records | Point pairs | Active bytes | Evidence class |
|---|---:|---:|---:|---:|---|
| Common A/B/D/E/F | 8 | 32 | 96 | 256 | prior reported original-ROM |
| C | 2 | 8 | 24 | 64 | prior reported original-ROM |
| G | 1 | 4 | 4 | 16 | prior reported original-ROM |
| 05269854 | 1 | 4 | 12 | 32 | pinned source |
| Total | 12 | 48 | 136 | 368 | mixed |
| Original-image subtotal | 11 | 44 | 124 | 336 | prior reported original-ROM |

Active bytes = 2 per record + 2 per point. Do not label the mixed total as an independently verified original-ROM result.

Fresh automatic parsing of seven catalogues counts unique (ROM, named scalar) records: A 8, B 8, C 20, D 20, E 20, F 20, G 20 = 116. 50 nominal-control records and 66 diagnostic-monitor records. Of the 40 common monitor observations in TCC-09, 24 overlap TCC-07 C/D/G; only 16 are additional catalogue records. This is an inventory count, not new runtime validation. Catalogue blobs match TCC-06/09 pins.

## Functional model and remaining gaps

Use separate structural and calibration classifications. FCC four source bases share the previously reported normalized 95-instruction module. SBEC3 A/B, C and D/E/F/G selected spans have 86/91/90 instructions and 2/4/4 lookup sites respectively; these are not whole-firmware equivalence results. Generic apply/hold terminology is documented in calibration.md; exact per-table semantic assignment for A/B remains open, not inferred solely from order or equality. Family C command container differs from the other representative families. Keep applicability, permission, command, physical response and diagnostic observation separate.

The existing 05269854 option-xrefs.md (blob 485c91985e44c57d5128c977f76dadc003d45036) already identifies the stock TCC control and monitor routines. This resolves the documentation-navigation distinction: the missing names in the 854 equate inventory do not establish a missing routine. Exact command-state annotation, table semantics and direct original-image reread still require evidence. images.md documents owner-read SOHC 3-speed ATX applicability for 854 and unknown application for G. Do not infer G application from calibration structure.

Historical 1,040 monitor caller cases and five enable controls are cited by TCC-01/03; they are reused only and not added to any new case total. Existing edited R&D evidence is not stock 854 evidence.

## Disposition

CLOSED for evidence-chain and deduplicated inventory reconciliation. Overall stock TCC qualification remains OPEN. Direct 854 image identity/table verification; exact A/B table semantics; remaining diagnostic correspondence; physical scaling and G application; stock dynamic/physical qualification remain open. Preserve earlier evidence and avoid duplicate tests. No new processor execution or original-image reads; no firmware, ASM, FLASH, XDF, calibration, emulator, CI or hardware changes.
