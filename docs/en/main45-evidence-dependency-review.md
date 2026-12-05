# MAIN-45 — evidence dependency review (interim)

2026-12-05. Read-only review of published evidence; no new instruction-model executions or hardware tests. MAIN-45 remains OPEN. B03/B04/S01 remain OPEN.

## MAIN-43 recovery is not a blocking dependency

[MAIN-43](https://github.com/DDex89/neon-sbec3-firmware/commit/3d23d8ab9a544b7a616a714eeba862db85732842) documents 5,760 isolated and 37,440 sequential calls, totaling 43,200, with original script and stdout SHA-256 values. Original runners are not published in that commit. Owner directed cessation of the separate recovery search. Independent tasks may proceed without them. A future replacement regression must have its own identity, source and output digests and explicit coverage; do not claim original-script equivalence based only on matching counts.

## MAIN-42 evidence boundary

Reviewed the [published runner](https://github.com/DDex89/neon-sbec3-firmware/blob/980002d4b83dba0d2db0ffaf6dfcc8a05132c86d/tools/stock_main42_nominal_map_audit.py) (blob 68636e5d6fd6c343027411e8d4ba10f1216e7a51) and [MAIN-44](https://github.com/DDex89/neon-sbec3-firmware/commit/ddcf67e59a829da4d66f94d9a21f835d47c6a7a9). The runner exercises 3 initial histories x 4 coefficients x 2 supplied reference pressures x 12 samples x 2 frame modes = 576 pairs per ROM; 11 ROMs = 6,336 pairs / 12,672 calls. MAIN-44 repeated these cases. The runner supplies measurement readiness, reference pressure and call order rather than deriving them from autonomous scheduling. The trace digest represents selected output bytes, not executed opcode/CCR traces. Matching frame-mode digests do not establish independence of their shared instruction implementation. Consequently this evidence cannot establish actual producer/consumer freshness or division-instruction non-use.

## Newly discovered emulator qualification dependency

[CPU16-DIVISION-REFERENCE-01](https://github.com/DDex89/neon-sbec3-firmware/commit/77f4b714d2a96719e63bf267a43a25b6dbf3fe67) reports 4,072 failing assertions in 16,320 selected synthetic executions on interpreter blob 6d3b53e241085d4f686af59a06cb5a3c05315d37. The report identifies the same interpreter baseline as MAIN-39/42/43. The separate candidate passes those selected cases but has not completed ROM regression or merged into main. Prior MAIN evidence is historical model evidence, not invalidated wholesale nor proof of unaffected behavior. Classify affected prior scenarios only with instruction and outcome evidence; the published MAIN-42 digest is insufficient. The synthetic cases must not be added to historical firmware call counts. The historical 200,576 figure is retained without increment or new conformance claim.

## Adaptation lifecycle — coordination with CAL stream

[CAL48 status](https://github.com/DDex89/neon-sbec3-firmware/commit/26a7c58498202f7f25c0dea2eb1398f6fd7d636c) reports 16 candidate bytes within retained-RAM checksum coverage, no intersection with two reviewed clear ranges and zero direct restore destinations in the 51-entry EEPROM table. These are source-scoped findings, not persistence proof. [CAL49](https://github.com/DDex89/neon-sbec3-firmware/commit/3a60c824583cce98ce263b10d43a787cc2d5fa10) records isolated arithmetic model evidence. [CAL50](https://github.com/DDex89/neon-sbec3-firmware/commit/97616f1b836bcee4a429d60dc4711e19b2d202f5) reports 5,081 fixed and 420 computed explicit write sites within the scoped scan, no fixed overlap under ordinary base assumptions, and unresolved computed/implicit effects. Do not duplicate CAL48–50 as new MAIN evidence. Retained RAM and EEPROM persistence remain distinct; neither full power-loss retention nor first-use validity is established.

## Disposition

Static annotation reconciliation, source-level measurement-provenance review, and coordination of RAM ownership evidence remain independent of original MAIN-43 runners. Dynamic qualification requires a suitable interpreter baseline and scenario-specific evidence. No changes to ASM, FLASH, calibration, XDF, CI configuration, emulator or hardware. No new execution count. This interim note records reviewed evidence boundaries, not completion of MAIN-45.
