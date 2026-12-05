# CAL-DISCOVERY-53 — restored isolated CPU16 nominal execution

2026-12-05. CAL52 source model superseded only for the two bounded arithmetic routines tested here. Fresh local environment lacked prior scratch files; local git ls-remote failed with DNS resolution error, exit 128. Recovered four Python/ISA files from the user's neon-sbec3-firmware-main.zip library archive. Independently computed Git blob hashes of extracted bytes and compared with current repository tree 677d33c86d48f3a773311c1df0c67abc17ff338d:
- tools/cpu16.py 9da4a5068bda97cd35f7b0f7556c166edeee2085
- tools/cpu16_isa.json 7cc7427ae08bd042e4ec007aab8f3458257d5742
- tools/cpu16frames.py 2fb85ac8b83fe8a4d273b88a4c53fc2bfc3c8ae7
- tools/cpu16sim.py 6d3b53e241085d4f686af59a06cb5a3c05315d37

4/4 exact match. Python 3.13.5. The checked evidence archive lacks a full local 05269854 ROM. Retrieved the original 131072-byte blob e61e8c99813e95d2cfb4c8327c58bb2922fd01d0 from ReCore at revision 93e9658ba48077c5a859d703110e9eca15de09ad via connector; decoded and transferred only the two complete nominal routine excerpts and the original byte read by the step helper into a sparse local image. Unpopulated gaps are zero; this is NOT execution of a complete stock ROM. No fresh independent full-ROM SHA-256. Local fragment SHA-256: bounded step 74dab4548f13eae9eeac9d209a2ef0fd097362d3edd9ebcf46769dcd5a46282d; normalization 2774a01138e9806eff5a4465b3286ba70b3f0450000d73b43c87ac357c01cef7. Original stock byte unchanged.

## Actual executed nominal instruction tests

Executed the archived, hash-matching Python instruction interpreter in two modes (historical CPU and RawFrameCPU). Same underlying instruction semantics; these are not independent emulators.

| Routine | Cases per mode | Instructions per mode | Result mismatch | Restored-SP mismatch | Unexpected write sets |
|---|---:|---:|---:|---:|---:|
| Bounded step (all byte pairs, original stock state only) | 65536 | 425344 | 0 | 0 | 0 |
| Nominal normalization (all 256 byte inputs) | 256 | 1290 | 0 | 0 | 0 |

Total 131584 calls across both modes, 853268 executed modeled instructions, 65792 distinct nominal input cases. Independent arithmetic oracles agree in every case. B register of the step helper preserved. Verified ordinary call return restores SP and SK and the write set remains within the simulated call's own return frame. Step instructions per call 4–7, normalization 5–6; these counts are not E-cycles. No changed ROM option, forced hardware state, exception injection, or altered calibration.

## Synthetic general-register frame checks

First local probe: 31/31 ordinary nonempty general-register subsets, immediate push/pull roundtrip without intervening changes. Follow-up stronger probe: 31 subsets x eight ordinary register-value patterns x two frame modes = 496/496 PASS, 3968 instructions. Five general registers loaded with different values between save and restore; checked selected registers return to their initial values and unselected registers retain new values, SP and SK restored. Synthetic instructions independent of stock ROM. First 31 cases are a simpler precursor, not additional independent coverage. No IRQ, live stack depth, register-bank extensions or timing qualification.

## Disposition

Actual instruction-level execution restored for two self-contained nominal routines. CAL49 arithmetic results now corroborated for the original stock step state; normalization independently rechecked. Full startup twelve-callee dynamic trace, indirect ownership, physical retention, application and full strict geometry qualification remain open. Local scratch tests/results were executed but are not published as a portable regression runner in this pass. No complete native checkout or original ROM reconstruction, no CI invocation, no ASM/FLASH/calibration/XDF/generator/hardware changes. S01 OPEN.
