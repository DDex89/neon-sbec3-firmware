# TCC-03 — stock TCC cross-family structural coverage (2026-12-05)

Scope: documentary and normalized source comparison. No new CPU execution, firmware or calibration modification, CI or hardware activity.

Reviewed TCC-01 and TCC-02 and the shared research registry before this pass. Source pin: 6087d9ac14099455207d846f32fd564f5c089afc.

## Family C
Both independently recovered source files contain the TccLockupControl-to-TccMonitor span in bank1. Removing comments, blank lines and excess whitespace gives 108 identical statements, including 91 instructions and four Lookup call sites. No normalized statement differences. This establishes source equivalence for the selected span, not calibration or vehicle equivalence.

| ROM | Bank1 blob |
|---|---|
| 05007038 | 0f1598661145e1fe54101e79036f4786defbb21b |
| 05293148AA | 5ebd136958603c081f6bd1f221d1d106ceb55535 |

## 256 KiB families D/E/F/G
Read the labeled bank2 TccLockupControl span up to the next named routine MtvTiming. Excluded 101 data directives per image from instruction counts. The resulting 90 instructions and four Lookup call sites per image have identical ordered mnemonic sequences. Operand equivalence not established.

| ROM | Family | Bank2 blob |
|---|---|---|
| 05269833AH | D | f580286079b645daee46325971dfc29bedf27808 |
| 05269833AI | E | 9b699e53e3c8c1a55ca521d9674bff7bfeb7d6d3 |
| 05293190AC | F | ed73be48b05a050e275c65a268cad0921046d3e1 |
| 05032017AA | G | 214d9156b12e4bf49ecfe1a6cd75982e1622c85a |

The separate AJ bank2 file is not present at this pin. Existing [AI/AJ generated comparison](../diffs/05269833AI_05269834AJ.md) reports zero code bytes different, 1021 total differing bytes, including 687 in 70 tables and 122 in directly read constants. Reuse only the published sibling code-identity result; AJ calibration and dynamic equivalence not established.

## Family B
Neither bank0 nor bank1 of 05293013AC exposes the searched exact TccLockupControl or TccEnableUpdate labels. This is an annotation/navigation gap, not evidence that the function is absent. Existing [AC sibling comparison](../diffs/05293013AC_05293014AC.md) reports zero differing code bytes and 955 total differences. The B functional identification remains OPEN; do not repeat the existing whole-image sibling comparison.

## Existing monitor evidence
The historical [256 KiB monitor report](fault-obd-qualification.md) covers five exact ROMs and 1040 TCC caller cases plus five enable controls. It does not establish full normal operating trajectories. No historical cases counted as new.

## Disposition
C selected source equality PASS. D/E/F/G ordered mnemonic comparison PASS for four directly inspected ROMs; AJ sibling identity reused from the existing report. Family B identification OPEN. Full functional, operand, calibration and physical qualification remain OPEN. Three observed structural groups A, C, D/E/F/G; B not yet classified. Cosmetic naming deferred unless needed for identification.
