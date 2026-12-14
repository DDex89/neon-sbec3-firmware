# TCC-45 / MAIN-74 — exact-image monitor coefficient provenance

2026-12-15. **EXACT ROM IDENTITY PASS; 2/2 selected monitor coefficient bytes match independent historical trace inference.** Group07 only. Inspection base 896143b152ae783c2ade15b585f13734a7ceb1a0. Reopened TCC-44 (blob ad4d7f19d23529e2286efdfdbdfd408107049942).

## Direct binary readback

Fetched DDex89/recore-sbec3 at immutable revision 93e9658ba48077c5a859d703110e9eca15de09ad, references/05269854/original/flash.bin, using the repository file connector in base64 mode. Returned Git blob e61e8c99813e95d2cfb4c8327c58bb2922fd01d0. Decoded complete bytes in the tool JavaScript runtime, not an LFS pointer or a source listing. Length 131072 bytes. Independently computed SHA-256 using a local-in-runtime implementation with standard abc test vector verified (ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad). Computed image digest aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38 matches the owner-reported exact image pin from TCC38/41. No CPU execution or image modification.

Reopened pinned source c1c27611af370f5a1e6a0342215c2caac6e066d6, src/05269854/bank1.asm blob d52ae25c07425b84b3b70d4dba4e6aa60cfc4d26, lines 9629–9650. The two selected coefficient operands feed the separate monitor blends for ratio and TPS respectively. Directly indexed the matching bank-zero ROM bytes: ratio coefficient 25 (0x19), TPS coefficient 25 (0x19). Both equal the unique full-match coefficient reported in TCC43/44. Normalized coefficient 25/256 = 0.09765625; complementary weight 231/256 = 0.90234375. These are dimensionless digital weights, not physical transfer constants.

## Evidence scope

Reuse TCC43/44 historical archive evidence: 314+252 monitor pairs, 1132/1132 retrospective arithmetic comparisons across two channels and two separate profiles. Those counts were not re-executed or recomputed in this cycle. This readback independently establishes selected binary coefficient provenance and consistency with the prior inference for exact image 05269854; it does not observe the runtime coefficient load, certify other ROM variants, qualify a modified calibration, or establish full helper arithmetic over all inputs. Two new binary byte comparisons, zero new native trajectories, zero additive global independent coverage. Underlying historical model dependencies not independently rehashed here.

## Disposition

Close exact-image coefficient provenance for this pair. Keep downward ratio response, full-domain helper qualification, ordinary TPS active learning, changed-baseline causal integration, actual acquisition age and physical qualification OPEN/DEFERRED. Lifecycle dependency and FCC V9 original archive remain unresolved per TCC44 and SENSOR-HANDOFF-01; no new availability claim. Next distinct task: inspect already published Group07 integrated TCC composition trace for existing downward ratio evidence before proposing another observation. Handoff for group01/group11: exact image and this scope only; no receipt claimed. No firmware, calibration, XDF, emulator, CI, hardware, other group or central registry edits.
