# G07 — IAC / FuelSenderMonitor checkpoint

Base: a25a959b5bb9ae70227d2960e79c473ab84df5f3.
Firmware documentation reference: DDex89/neon-sbec3-firmware@b9a5857d0844303a58a79f442d3651c0ae73b612, docs/en/calibration.md.

## Evidence boundary
Published fuel prefix: 1024 passes. Previous session reported 2304 passes with RAM $010B=9, but the raw trace is not available for independent verification in this session. Do not admit this as new coverage. Threshold 12 and subsequent fault/report transition remain OPEN.

## IAC observer correction
Previous session identified legacy rate_candidate as $065E, while switching thresholds use $0690. Treat this as a pending source/trace reconciliation, not a newly qualified semantic result. Keep separate raw fields ram_065e and ram_0690; do not compare the former directly against thresholds for the latter. Preserve original trace labels and bytes. Apply units only after verifying operand width, signedness, scale and ROM identity. Reference calibration documentation distinguishes IdleRpmLoop, IdleMapTargetCalc, IacBaseCalc and IacSetTarget; these must not be conflated.

## Next admission gates
- Recover original runner and 2304-pass trace, verify hashes and exact emulator revision.
- Run uninterrupted stock fuel monitor through threshold and report transition; retain scheduler cadence and actual writes, without forcing the counter.
- Check IAC threshold boundaries with both RAM operands observed independently and record branch PCs.
- No hardware qualification, ROM modification, or coverage increment is claimed by this document.
