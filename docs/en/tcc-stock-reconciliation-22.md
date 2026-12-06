# TCC-22 — TPS representation annotation provenance
2026-12-06. Owner: Stock SBEC3/main. Technical PARTIAL; documentary exact-name presence only. Preflight central MD 1830cda9a41ec658cd7391b73d5ba5a141cb301c, JSON 5392fb667da95f01a0dbee0a313ca9cce8a6a69e (434 researchDeltas), worklist f0ce1e78fadc0330b23230e7c5a00e6e725524a6, Stock reference index 9a43e2e8fa8afadb45238d34eb0b7e4a99682942, FCC reference index 59ba9ed5aeaf0c926c0118b47a371e0517a9e619.
 
## Scope and evidence
Reuse TCC-15 representative equate inventory (49/56 presence observations), TCC-19/20, FCC TCC-21 and F02. TCC-21 establishes selected FCC relative representation, not SBEC3 equivalence. This pass compares names in port JSON annotations, not equate declarations, implementation, or physical units.

Parsed six exact names in eleven available annotations/ports/<ROM>/ram.json files: ThrottleRaw, ThrottleClosed, ThrottleAboveClosed, Throttle, ThrottleFilterState, ThrottleRelearnCounter. The first five are present exactly once in ten of these files. The sixth is present exactly once in six files (C siblings, D, E siblings, G). 05269854 contains ThrottleRaw exactly once, five other selected names absent. Total 66 presence checks, 57 present and 9 absent. Four sibling pairs have identical entire annotation Git blobs. Seven unique blobs among eleven readable variant files. Do not treat identical sibling annotations as independent evidence. Three of the six names overlap earlier TCC-15 equate inventory; do not sum as new independent coverage.
 
| Variant(s) | Blob | Present of six |
|---|---|---:|
| 04887050 / 04887051 | 40c8750e2be1eec42ee3e59538d1bc1bfa0327b2 | 5 each |
| 05293013AC / 05293014AC | bb8df273afef508e2237ccbb4789cd912dde823a | 5 each |
| 05007038 / 05293148AA | a71e7d67642323ea10f426d8538347ce02ffa0aa | 6 each |
| 05269833AH | 36e512de64e0d56868d092b90db35c67a3d2cb20 | 6 |
| 05269833AI / 05269834AJ | 97b696f2caa3c00f4733a6c50f0ff6ae01c377e6 | 6 each |
| 05032017AA | 15d748ac0ff9bfabd71395728adc40cd45180bfb | 6 |
| 05269854 | 128f5ed0053711ef4667502d00882ae8c6a080f6 | 1 |

05293190AC per-port ram.json returned 404. Root annotations/ram.json blob 167407741fca2c8ede6743ee2e9b83869b31bbfc contains all six names once (six separate root observations); root-to-F applicability not independently established. TCC-15 F equate evidence retained. No missing name inferred to mean missing behavior. 854 raw-name JSON presence narrows its documentary gap but does not contradict prior exact equate absence or identify its processed representation.

## Representation crosswalk boundary
FCC TCC-21 relative TPS is distinct from acquisition and diagnostic representations. SBEC3 bench-io-128k.md blob 44e021e93ae159e3969eaeb00abe3e2425713fb1 documents ThrottleRaw as an acquisition quantity. Other selected SBEC3 labels indicate candidate closed baseline, relative and processed representations; exact correspondence and numeric semantics are not proven by names. Keep F02 diagnostic and B04 measurement evidence separate. No new execution, model tests, ROM readback, addresses, or calibration changes.

TCC-22 PARTIAL: annotation inventory closed for readable files, F port provenance, 854 remaining names, ordinary producer equivalence, learned lifecycle and first use OPEN. Physical deferred; electronic input stages optional. No firmware, XDF, calibration, emulator, CI or hardware changes. 
