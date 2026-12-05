# Stock SBEC3 S01 — archived CCD PIT and bus IRQ successor review

Research ID: SBEC3-stock/S01-RING-CCD-PIT. S01/B03/B04 remain **OPEN**.

## Provenance and scope

Imported from Codex's 2026-12-05 transfer, `S01-RING-IRQ-handoff.md`, and local documentary commits 252dbf5b5ea5ea743c6c74e676afa624a4ced8d6 and 091bb8569bce8537f8674075df4e9b1866e08b24. The archive contains the patches but not the original ROM binaries. The following is the archived static/abstract evidence, not a new independently executed verification. Reuse [MAIN-24](s01-family-c-reset-shutdown.md) for G PCI dispatch, [HIGH-RPM-TIMER-04](high-rpm-timer-gates.md) for the AH receive bound, and [MAIN-25 through MAIN-30](shutdown-256k-audit.md) for normal shutdown and AJ provenance. Do not duplicate their test counts.

## Archived CCD PIT review

| Stock ROM | Schedule words | Searched JMP entries | Selected fixed write sites | Indexed sites |
|---|---:|---:|---:|---:|
| 05269833AH | 128 | 18 | 44 | 11 |
| 05269833AI | 128 | 18 | 45 | 11 |
| 05293190AC | 128 | 18 | 45 | 11 |

The archived review reports manifest-matched ROMs, 196,608 index arithmetic checks across the three images with zero mismatches, and resolution of every schedule word. These were arithmetic and static checks, not CPU16 instruction execution. Under ordinary stock pointer and stack assumptions, the selected CCD transmit branch, buffer/queue and local-variable destinations were reported outside RING scratch. This narrows the scoped post-diagnostic PIT successor question left by MAIN-24, without establishing actual post-RTI state.

## Archived CCD bus interrupt review

| ROM | Selected fixed write sites IRQ4 / CCD IRQ2 |
|---|---:|
| 05269833AH | 23 / 10 |
| 05269833AI | 25 / 10 |
| 05293190AC | 25 / 10 |

The bounded receive/clear destinations and selected fixed writes were reported outside RING scratch, subject to stock pointers and normal stack assumptions. The prior AH receive-bound result is reused, not counted again; the extension concerns AI/F and selected additional write domains. The archive also reports an additional F IRQ2 admission condition. Other dispatcher branches and foreground receive are not qualified.

## AJ scope and remaining gates

The archived comparison reports a manifest-verified AJ image with SHA-256 936d4a4fb642824c13a29b67d426ec562623260f4b1c072c557891f4d4e991d3, matching AI in the selected PIT, CCD schedule/handlers and bus IRQ wrapper/dispatcher spans and selecting the same CCD branch. This is limited to the archived comparison, not independent verification of AJ or general equivalence of its calibrations/options.

Actual IRQ request admission/order after PIT RTI, natural last-writer ownership, uninterrupted Main, remaining computed IC1/QSPI and IRQ2/foreground receive paths, full Shutdown and physical hold-up/EEPROM durability remain open. No additional native execution or HIL was run for this import. No firmware, ASM, FLASH, calibration, XDF or CI changes.
