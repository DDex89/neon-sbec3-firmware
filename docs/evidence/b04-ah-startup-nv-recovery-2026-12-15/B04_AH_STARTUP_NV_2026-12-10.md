# B04-AH-STARTUP-NV-20261210

Group 04 / B04 Family D (AH). Scope: offline read-only qualification of NvInit and its native RingFindLatest call, using synthetic RAM only.

## Provenance

- ROM 05269833AH, 262144 bytes, SHA-256 `91cb7e264c3cc657153ccab9c8137ef2ae12d96ce5dae670ed29a4a3ed6af9da` verified in runner.
- GitHub DDex89/neon-sbec3-firmware main advanced from `804af3afbc053940aba680dd3c234df2c558ce55` to `443f7d9afa8c28fd87615e26b569e6d2b9f24ce8`, checked this turn. Latest commit describes 05269854 cam-clear persistence and retry lifecycle. AH bank0 blob remains `25ed3adeccca9779e85bd9e87e071c8d08dcf107`; AH equates `7389f834bbf63b06df78cdb2f01e7e0091a12698`; ROM manifest `15e1b33b1b4506e1db919eae96b637aac0ca9807` unchanged. Branch search ecu/04 empty. No remote changes.
- Python 3.13.5; normalized LF Git blobs verified against current main: cpu16sim.py `6d3b53e241085d4f686af59a06cb5a3c05315d37`, cpu16.py `9da4a5068bda97cd35f7b0f7556c166edeee2085`, cpu16_isa.json `7cc7427ae08bd042e4ec007aab8f3458257d5742`.
- Exact ROM decode verifies Reset call at DC1E -> NvInit E884 and native call E892 -> RingFindLatest CB76. Current bank0 source lines 17153 onward and 14884 onward reviewed. Prior B04-AH-STARTUP-O2-OBD-20261210 report reopened; prior S01-RING-IRQ-handoff.md inspected for already registered Scratch8.0 dependency. No previous scenarios re-executed.

## New execution

| Case family | PASS | Instructions |
|---|---:|---:|
| Already initialized | 512 | 1024 |
| Ordered synthetic RAM history | 12288 | 1191936 |
| Flat synthetic RAM history, scratch bit clear | 2048 | 167936 |
| Total | 14848 | 1360896 |

Exit 0; no failed runs. Four background fills; IPL0 and IPL7 represented (two fills each, not full Cartesian IPL matrix). All flag byte values covered: 128 already-initialized values per fill, remaining 128 per fill for ordered and flat inputs. Ordered histories test four positions and six terminal values including threshold neighbors. Flat histories test four values with incoming Scratch8.0 clear. The oracle compares all RAM outside scratch and top 32 stack bytes, checks scratch count and validity bit for executed ring, SP and IPL; guard rejects writes to ring, MMIO, ROM and out-of-domain reads. Ring bytes compared to input; all eight read bytes observed in non-bypass cases. Already-initialized cases assert no ring reads. Final whole-ROM equality verified. Scratch bytes other than checked fields and stack contents are not independently predicted. No EEPROM, hardware, IRQ scheduling or peripheral model.

## Boundaries and reuse

This is an independent routine slice, not a continuous Reset. The existing RING-IRQ evidence describes stale Scratch8.0 behavior for Family C/D; deliberately not repeated here. Incoming scratch validity bit is clear for invalid-ring cases; arbitrary corrupted histories, concurrent accesses, retention across real power loss, and natural reachability are not proven. No writes to ring or EEPROM. No matching EEPROM substituted. Remaining caller gaps include DB24–DB42, DBAE–DC0E, and continuity of DC0E–DC34; ObdResetInit active-record paths open. Prior isolated IacResetHold, O2ResetStart, MisfireEventCountReset, KnockWindowInit and FlexLearnInitRun results reused; next independent action: compose DC0E through MainLoop entry with supplied RAM and explicit TCNT/SLOCK fixtures; do not claim full Reset or actual Main execution. Group 05 owns common peripheral model, group 01 registry.

Local separate directory, not Git worktree. No commits, firmware, calibration, core, CI, shared register or hardware changes. B03/B04/S01 OPEN; physical DEFERRED.

## Reproduction and evidence

From b04_ah_startup_nv with the three pinned core files and authorized private ROM: `python ah_startup_nv.py ../b04_provenance/05269833AH.bin`. Private ROM not distributed.

39c23f18a225f3f1be30f209d184a3d382f112a2e6cf2c6aa118c3d209b6cf1f  B04_AH_STARTUP_NV_2026-12-10.log
d4d56817bd5849bd159a39c0043cd06315918f3ad519f5cbc46af84f1bdc6326  b04_ah_startup_nv/ah_startup_nv.py
