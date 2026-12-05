# CPU16-TIMING-REFERENCE-07 — ordinary register, immediate and data operations

2026-12-05. Documentary and arithmetic screen; no CPU execution.

Compared 120 additional forms (112 distinct mnemonics) from the [Q02 branch matrix](https://github.com/DDex89/neon-sbec3-firmware/blob/6aa78e39ce5df4b31e3b179a04dab2d20959024f/docs/en/cpu16-qualification-02-branch-opcodes.csv), blob ae7cfd9084c55f3612534d0504e87bac8d58fdb3, with visually reviewed CPU16RM table 6-36. These are outside the 637-form screen in [REFERENCE-01–05](https://github.com/DDex89/neon-sbec3-firmware/blob/182bd85afaebea1b3dbad0798dd8b6549720ece8/docs/en/cpu16-timing-reference-01-05.md).

| CPU16RM printed page | Forms compared | Nominal matches | Nonnegative residuals |
|---|---:|---:|---:|
| 6-270 | 6 | 6 | 6 |
| 6-271 | 15 | 15 | 15 |
| 6-272 | 10 | 10 | 10 |
| 6-274 | 6 | 6 | 6 |
| 6-275 | 4 | 4 | 4 |
| 6-276 | 7 | 7 | 7 |
| 6-277 | 5 | 5 | 5 |
| 6-279 | 5 | 5 | 5 |
| 6-280 | 13 | 13 | 13 |
| 6-285 | 26 | 26 | 26 |
| 6-286 | 23 | 23 | 23 |
| Total | 120 | 120 | 120 |

[Manufacturer reference](https://www.nxp.com/docs/en/reference-manual/CPU16RM.pdf), table 6-36 and section 8.2 / table 8-1. Scope: selected register arithmetic, register transfers, immediate arithmetic, DSP data operations, and ordinary data moves. For the nominal aligned 16-bit bus screen, residuals computed by subtracting estimated program and operand access costs from the tabulated total. All 120 are nonnegative. Histogram of calculated residuals: 0:102; 2:7; 4:2; 6:3; 8:2; 20:2; 22:1; 36:1. This is a consistency screen, not independent measurement of internal clocks or validation of all bus transactions.

Cumulative arithmetic-screen scope 757/842 (637 historical + 120 additional), 85 outstanding. The three STD corrections from [REFERENCE-06](https://github.com/DDex89/neon-sbec3-firmware/blob/a59fada4727bac3a29ecc7e177217385f97b4df9/docs/en/cpu16-timing-reference-06.md) remain pending in the working matrix; no historical results overwritten. No new native execution, firmware count, timing model, or physical qualification. Do not duplicate historical runs. S01/B03/B04 remain open.
