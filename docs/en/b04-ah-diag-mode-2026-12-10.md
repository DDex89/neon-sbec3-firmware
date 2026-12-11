# B04 AH diagnostic startup boundary — 2026-12-10

Evidence ID: B04-AH-DIAG-MODE-20261210. Group 04. Stock 05269833AH CPU16, 262144 bytes, SHA-256 91cb7e264c3cc657153ccab9c8137ef2ae12d96ce5dae670ed29a4a3ed6af9da. Main baseline 443f7d9afa8c28fd87615e26b569e6d2b9f24ce8; group starting commit b23dba6b8a3ab950372a5cf108096089b0642cde. Python 3.13.5, original ROM and pinned three model components independently verified locally. Bank0 source blob 25ed3adeccca9779e85bd9e87e071c8d08dcf107, bank2 f580286079b645daee46325971dfc29bedf27808. No ROM published.

## Native offline model evidence

| Scope | Passing cases | Instructions |
|---|---:|---:|
| DiagModeInit at 243B0, isolated, all 256 control bytes x 4 RAM patterns x 2 IPL states | 2048 | 18432 |
| Continuous DBAE to DBC6, including actual watchdog and diagnostic initialization | 1024 | 58112 |
| Isolated DBD2 to DC0E stock calibration branch | 256 | 256 |
| Total | 3328 | 76800 |

Exit 0. 4096 watchdog byte writes checked in caller slice. Independent byte-level oracle for diagnostic mirror and request updates, stack balance and IPL preservation, unchanged FLASH and RAM outside expected working/stack areas; isolated routine writes additionally checked against allowlist. No EEPROM, security routine or actual Main execution; no peripheral timing, hardware, W1C or IRQ qualification. Caller fixture supplies flat register values and RAM, not a retained trajectory. Calibration branch uses original option, no modification of ROM. These are new model cases, not complete Reset trajectories. No historical matrix rerun.

## Exact evidence artifacts

- [Executed runner](https://github.com/DDex89/neon-sbec3-firmware/blob/771b45375043daa6f7bea2c2ebc5c3c2e9415386/tools/ah_diag_mode.py): Git blob fbc667226708aa7c21c521fc2946526ce7a82031, SHA-256 eca218f6030665d4273257609040afa14b4c75fff32ef6843bd2f9c97313d823.
- [Execution log](https://github.com/DDex89/neon-sbec3-firmware/blob/48de8295e843b9a213f8a78ccb6033bc792333ba/docs/evidence/b04-ah-diag-mode-2026-12-10.log): Git blob 7af0fa4f663fee7b958d71415d8f74e94a8f3bc5, SHA-256 3041d2a9b6b9b6bbd40eebc534d3a0148600af82e5021af1d0230573dd8696b4.

Remote Git blob identities independently match locally executed runner and actual log. The runner uses existing tools/cpu16sim.py, cpu16.py and cpu16_isa.json in its directory. User supplies exact private ROM path: python tools/ah_diag_mode.py PATH_TO_ROM. No core edits.

## Remaining dependency

DBAE–DBC6 now has a continuous local slice; DBD2–DC0E has an independent stock branch slice. DBC6–DBD2 remains unqualified, comprising EepromReadInit, SecurityState and SkimState. Do not stub them or treat the branch test as evidence that they return naturally. Full startup continuity and First Main remain OPEN; matched AH EEPROM and the qualified ordinary startup/IRQ environment remain dependencies. Independent B04 AI/AJ/F/G post-rekey and B03 Family C residual work can proceed. Group 05 owns common model; group 01 owns shared registration. Previous 24-index report retained; no registry or worklist edits, no main merge, no firmware/calibration/CI/hardware change. B03/B04/S01 OPEN; physical DEFERRED.
