# Group 03 — ROM-PROFILE-07 constructor gate PASS

2026-12-18; tested implementation commit `992661799a316010ee966be2a9d29dff6819dea0`.
This supersedes the earlier PARTIAL decision without changing or deleting its historical evidence.

Ten saved 128 KiB user ROM inputs were recovered from Library and hashed locally. Every copy matched its expected full SHA-256. The final execution used one exact saved user image for each of the five profiles; no assembly fallback was needed. Separately, the mixed run (three reconstructed + two saved sibling images) also passed. Do not add the corroborating runs as independent native coverage.

| Profile | Constructor checks | Result | Unresolved ADC destinations |
|---|---:|---|---:|
| 04887050 | 34/34 | PASS | 5 |
| 04887051 | 32/32 | PASS | 5 |
| 05293013AC | 34/34 | PASS | 5 |
| 05293014AC | 32/32 | PASS | 5 |
| 05269854 | 34/34 | PASS | 8 |

Shared gates: 16/16 (including exact full sibling identities, exact individual fault attributes, patched parents rejected, source/catalogue tampering rejected, cross-ROM isolation). Total **182/182** top-level checks, plus nested legacy probe 27/27 (already counted as one shared gate).
Each exact ROM has its own 208-row FaultTable byte sequence and verified table SHA-256. All constructor CPU step counts remain zero.

- Final all-owner-input result: [GROUP03_PROFILE_LOADER_20261218_065033_026711Z.zip](originals/GROUP03_PROFILE_LOADER_20261218_065033_026711Z.zip)
- Corroborating mixed-input result: [GROUP03_PROFILE_LOADER_20261218_065005_656871Z.zip](originals/GROUP03_PROFILE_LOADER_20261218_065005_656871Z.zip)
- [ROM-PROFILE-07-explicit-loader-full-qualification-2026-12-18.json](ROM-PROFILE-07-explicit-loader-full-qualification-2026-12-18.json)

**Decision:** explicit profile constructor gate PASS for five exact inputs. Runtime-qualified profiles: 0; new native executions: 0; historical native coverage unchanged at 417. No reset/IRQ/main-loop or physical tests were run by this stage. No claim about ambiguous ADC consumer semantics or 854's sparse symbol coverage. Original user binaries were not included in Git because the existing project excludes raw ROMs; evidence receipts are stored without FLASH bytes.

Next: separately bound and document reset-to-MainLoop candidate execution for all exact identities, with stock comparison where supported; don't use constructor success as a runtime acceptance claim.
