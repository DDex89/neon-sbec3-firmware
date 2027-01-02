# Group 04 • B03/B04 reconciliation • 2027-01-02

DDex89/neon-sbec3-firmware. Base main 51059a11a895d3b8178a70856a021c4315d1335d. Source ecu/04-sbec3-stock-b03-b04 bc0dd1be04f90372d5fe3b2b952d391b598d1e06. Candidate ecu/04-reconcile-20270102. No merge approval implied.

paths.tsv inventories 120 source-side changes since the common ancestor. 118 paths absent at these exact locations on main are proposed unchanged by Git blob. Two crankfuel READMEs have different versions. The main versions remain in place. Review the branch copies in historical/ before merging their findings. This comparison does not detect renamed equivalents. Historical reports retain their original status dates. Do not add their case counts together.

## Reconstructed PCI arithmetic

This is a new replay of the previous test design, not the original lost CSV archive. CPU16 function calls on 05032017AA only. Each row in old.log and current.log gives slot, cases, instructions, SHA-256 over concatenated RAM offsets 000–AFF after each return. 130 denotes 800 extra slot 13 flag cases. Reset registers and clear RAM per case. Immutable code decode cached per PC. Both cores agree on 132128 cases and 2761633 instructions per core. This does not qualify interrupt or peripheral behavior.

* 13 at 314BA stores saturated quotient by 60 and remainder in 9C3, and min(x,255) in 17B. ROM 16A8 is zero so 17C stays unchanged.
* 16 at 31586 stores floor((x+2)/4) modulo 256 in A20.
* 23 at 316EE stores floor(115*x/256) minus 10 modulo 256 in 9C1.

For the portable package run bash verify.sh at its root. For repository reproduction extract the 20261221 MULTI_MAIN ZIP in docs/evidence/b04-multi-main-2026-12-21, extract its g05.zip into old and copy tools/cpu16sim.py, cpu16.py and cpu16_isa.json from the base into current/core. Run python replay.py CORE_PARENT ROM_FILE with Python 3 assertions enabled for each. See INPUTS.sha256. No emulator pins changed.

## Open decisions

Review crankfuel documentation, compare renamed evidence, and obtain group 07 ownership records for shared sensors. Maintain separate native, modeled and physical results. Historical initial composition archive recovered on Dec 15. E2.4–6, matched EEPROM, physical timing and closed lifecycle remain unqualified here. No percentage until byte classification and reachable-function denominators exist. See docs/migration/README.md, docs/ru/images.md and docs/evidence/group04-lifecycle-acceptance-matrix-2026-12-15.md.
