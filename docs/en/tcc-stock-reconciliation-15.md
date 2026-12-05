# TCC-15 — cross-family nominal VSS/TPS vocabulary

Date: 2026-12-06. Scope: documentary inventory reconciliation only. Preflight: TCC-14 and shared register blob 6ce23a596ec7fb08281809f3bdd68ccbc6cac923, 334 research deltas, no TCC-15 found. Physical qualification remains deferred to final stage.

## Table input domain

Automatically read the seven catalogue blobs pinned in TCC-12 (one representative for each A–G family). All four TCC table entries per catalogue, including the previously identified unnamed A/B tables, declare VehicleSpeed as input: 28/28. This confirms common annotated domain, not producer or physical-scale equivalence. No exact per-table semantic assignment for A/B inferred.

## FCC/SBEC3 scale correspondence

FCC docs/en/engine_control.md blob aed17eb319546ce80c6ebeb7f6fa975654810947 documents 16-bit VehicleSpeed in 1/64 mph, VehicleSpeedScaled in 0.5 mph and diagnostic conversion by 206/256. This independently corroborates the nominal scale discussed in TCC-13. Under the explicit nominal half-mph assumption, the prior 05269854 MAIN-73 fine-scale model (working word divided by 32, rounded and saturated) implies 1/64 mph per underlying working-word count. The coefficient agrees with the previously documented diagnostic conversion. This is a conditional mathematical correspondence, not a new stock execution or proof of identical producers. MAIN-73 current blob f7a313de6ac4be7438915ac03c88489042fe2eeb. Do not generalize the physical units to other ROMs without evidence.

## Common symbol inventory

Automatically checked seven exact symbol names in eight available equate inventories: VehicleSpeedRaw, VehicleSpeed, VehicleSpeedCoarse, ThrottleRaw, ThrottleAboveClosed, Throttle, TpsFilterCoef. All seven names present in each representative A–G: 49/49. All seven absent by exact name in 05269854. The latter is an annotation gap, not evidence of absent functionality. No address mapping, renaming or implementation equivalence inferred.

| ROM | Blob | Present |
|---|---|---:|
| 04887050 | cedff41fb8b96f4d65f51382d6d3362b3626e269 | 7/7 |
| 05293013AC | eb48e2530ff17ebb127b374e372753e246b85844 | 7/7 |
| 05007038 | 7f1364e94af9483a641deb814444868e4202753b | 7/7 |
| 05269833AH | 7389f834bbf63b06df78cdb2f01e7e0091a12698 | 7/7 |
| 05269833AI | bcdcd15d17282e565c800ff334c6d207d462966a | 7/7 |
| 05293190AC | fb259ec6b004d28a7f29257724cea95f4378364d | 7/7 |
| 05032017AA | 29c315e1187350a73b698be22009bad88bf3827e | 7/7 |
| 05269854 | e510d3e87bda0bd149d810dd883fd147888086f1 | 0/7 |

The 05269854 original remains unavailable as a directly readable file at the checked ReCore path. The historical blob reference noted in MAIN-73 returned a binary decoding error, not a successful original read. Do not increment original-ROM coverage.

## Disposition

CLOSED for representative catalogue input-domain and exact-name inventory comparison (28 table metadata checks, 56 symbol-presence checks, 49 present). Overall TCC-15 PARTIAL: cross-family producer equivalence and exact scaling, processed TPS semantics, original 854 direct verification, remaining A/B semantics and dynamic qualification OPEN. Physical verification deferred until final stage. No new processor execution or original-image read. No executable, calibration, emulator, XDF, CI, hardware or profile edits; historical numerical and runtime counts unchanged.
