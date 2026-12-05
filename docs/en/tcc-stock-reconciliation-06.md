# TCC-06 — stock calibration model and diagnostic annotation reconciliation

Date: 2026-12-05. Scope: documentation and existing static evidence only. No new CPU execution or hardware work; no changes to stock firmware, calibrations or CI.

Preflight: checked TCC-05 and shared registry blob 9d265c34299fbca223e13f6cb320211dd7093563; source/catalogue pin 23f9eb89b104d4f62978ccb0ed36831bcc7638ee.

## Calibration inventory

For each of five published catalogues compared the same ten named scalar items by parsed hexadecimal raw value, and four named TCC lookup tables by declared point count and size. All 50 scalar entries parsed. These are catalogue-derived values and geometry; no claim of independent binary or physical validation.

| ROM | Family | Scalars equal to D | Table point counts (hold max/min, apply max/min) | Catalogue blob |
|---|---|---:|---|---|
| 05007038 | C | 9/10 | 5/1/5/1 | 98c9d849f21d6a14ae6b925569e6129736dd4d78 |
| 05269833AH | D | 10/10 | 5/1/5/1 | d6fb6743d729282fc0e12c23ddebadc308c5ad5e |
| 05269833AI | E | 10/10 | 5/1/5/1 | 3cfe35f75e29990e5cc31ce2c785675b903406b4 |
| 05293190AC | F | 10/10 | 5/1/5/1 | 302770105f4d2d630172b6e621bb78ba10b2dc6d |
| 05032017AA | G | 0/10 | 1/1/1/1 | d9294d51efd7b9041837385e35c5d395a8dad257 |

C differs from D in the named speed split scalar only. G differs in every selected scalar and both maximum-throttle table geometries. Table point-count equality is not cell-value equality. Stock applicability, table contents and units remain distinct. The G source equality from TCC-05 must not be used as evidence of calibration equivalence.

## A/B diagnostic annotation

Reviewed both generated equates (A blob cedff41fb8b96f4d65f51382d6d3362b3626e269; B blob eb48e2530ff17ebb127b374e372753e246b85844) and their existing RAM-name inventories. One of the two residual changed diagnostic conditions is associated with different documented DTC identifiers (P1295 versus P0106); the other remains unnamed in the reviewed inventories. Preserve the former as a documented semantic distinction, not an inferred equivalence, and the latter as unresolved. No diagnostic bypass or altered operating behavior is proposed. Actual fault-condition correspondence is not established by annotation alone.

## Common documentation model

Reuse three previously established structural groups (A/B, C, D/E/F/G). At the functional documentation level distinguish factory applicability, ordinary transmission/sensor inputs, speed-dependent apply and hold maps, delayed state transitions, commanded state, diagnostic observation, and physical clutch behavior. Keep diagnostic qualification separate from nominal control, and commanded state separate from actual engagement. G remains a separate calibration group. Existing 256 KiB monitor evidence is not counted again.

## Disposition

Five-catalogue scalar and geometry comparison complete. One named diagnostic difference recorded; second unresolved. No independent full table-content comparison or new execution. Full functional and physical qualification remains OPEN; no source renaming. Existing Stock-first priorities retained.
