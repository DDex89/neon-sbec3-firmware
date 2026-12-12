# TCC-PN-01 — owner evidence admission (2026-12-12)

**Scoped NATIVE PN INPUT PASS.** One new owner stationary RESET/MAIN trajectory with logical F8801.5 read overlay, exact-image hot ECT profile, no intermediate RAM seeds. Offline review only.

Source c1c27611af370f5a1e6a0342215c2caac6e066d6; runner revision 0da9ee40415109c581ed4ba839881d5e041eb6f5. Owner WSL Python 3.14.4; nine dependency pins and exact ROM 05269854 SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38 reported PASS. Underlying ROM/dependencies absent from archive; not independently rehashed.

Archive 07_TCC_PN_01_20261212_024701_745779.zip SHA-256 1e5063fb6af1976e2da3c3dcd53eb03b8bb00690e9318a9134d47625593a5ca6; CRC 5/5 PASS.

| Member | Independently calculated SHA-256 |
|---|---|
| summary.json | 0f22055953d7109f30da3fac88561c03a7ed62b5a61f52df266d455547b81059 |
| full.log | bcb4eb0c09ebf746aa41fce1120c209a9389754d9c8af5fe75ce61113975f5a4 |
| trace.csv | a531829b170cc785458e3e87573eaa49e93b4b5f7940667e04272156d611e553 |
| run.py | a6e35509e7b63ae09d99b4451d01c1d27f53041289c8906d17167260825661ee |
| run_07_tcc_main_observation_01.py | 6714997a4edafd6586d2bd9e46989ab678a2ecfcbac060237f5d1c1a43afab7a |

Runner/support blobs a94f9536bfddc508e618a7ce2de84f81aa88fa01 and de790eccdbe5f472991e1d3540c50c1940f8d662 match pins. FINAL equals summary; all 10 criteria PASS per owner. Offline Python 3.13.5 review log 07_TCC_PN_01_REVIEW_20261212.log SHA-256 7660a253bed9ffa2482870914794ee73c1d5e1b5828d55880e6b8e6fb969c1be.

2600 chronological rows; 260/260 switch entry/exit pairs independently reconstructed bitwise from raw input and previous word; 519/519 GearStateUpdate and TccLockupControl entry/exit pairs each. 839 input low reads per owner counters. All 519 TCC outputs show ECT219, speed0, Release, delay0. No cam errors/division overflows, unchanged FLASH per owner. Three selected windows (50/75/50 samples) confirm input, filtered P/N and DriveFlags.5 states 0/1/0. Observed rising input/filter/gear clocks 25599650/26252534/26413960; falling 67547714/68001546/68160402. Input-to-filter 38.915/27.050 modeled ms; input-to-gear 48.537/36.519 modeled ms. No physical debounce timing or connector polarity claim.

One new owner native trajectory, no replay or additive global unique coverage increment. Separate MAP/TPS/VSS/ECT/P/N inputs now qualified in selected native cases, but moving Apply/Hold/Release not yet demonstrated jointly. MAIN phase reset writer provenance OPEN. Physical DEFERRED. No firmware, common emulator, calibration or CI modifications.
