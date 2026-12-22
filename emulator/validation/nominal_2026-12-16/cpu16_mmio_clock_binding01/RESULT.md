# MMIO_CLOCK_BINDING01 — scoped native PASS / publication COMPLETE

Group 05 baseline 448ea8e963dd65ed59a76e12a1c394bf763497b3. Previous SYNTHETIC_DEVICE_BINDING01 original archive and publication receipt reread from Git; local original archive SHA-256 matches prior independently verified remote archive. No repeat publication required.

Extracted three exact embedded modules from pinned MMIO-FAULT-REQUAL01 runner 83142b9c34a573176d8688d07b2c12350227bf60 (not the unavailable historical fault implementation): mmio_routing.py 355562da3a1812c59b210fb2a0957e6a22c1f31c, mmio_integration.py 8ca747bd85f17f76391676e123d870cd4e3ec42c, mmio_fault.py 9bd40fb4a0faff6510f0cc724212eb9588fde89f. Local reconstruction verified by exact Git identities before execution; dependencies separately published a7f913bc02f70aa027bfce68361b2558b7bdeb04. Four core inputs from verified prior native archive, pinned to firmware afa7bdb4043e2b3341a329a5c1bcca48dba3304e. Three fixed reference rows 45, 4A, 274C verified against timing reference v1 5e7b11c4333fbfa7fd2fd2fb99c96ba800075f14.

Native Linux CPython 3.13.5, exit 0, empty stderr. Matrix: both CPU variants, six modes (normal, route failure, mutating write fault, invalid read, internal callback failure, external boundary change), two periods, two initial counter states, with and without admission denial controls. Existing RoutedDataMixin/DataBus and FaultSession actually invoked. New bounded ledger credits only successful completion and delivers nominal periodic events afterward; this dispatch-before-delivery convention differs deliberately from previous toy event-before-retirement adapter and is not architectural timing. Fault invalidates absolute nominal coordinate; previously completed subtotal retained, no new nominal event credit for incomplete operations, all access timestamps null. Denial checks preserve tested state; external boundary mismatch invalidates coordinate without dispatch. Mutating callbacks retain their effects even where no successful transfer record exists. No automatic rollback.

| Metric | Count |
|---|---:|
| Scenarios | 96 |
| Decisions | 512 |
| Actual dispatch attempts | 224 |
| Completed instructions | 160 |
| Access faults | 48 |
| Internal faults | 16 |
| Boundary faults without dispatch | 16 |
| Admission denials | 112 |
| Latched denials | 160 |
| Logical transfer trace entries | 144 |
| Synthetic periodic events | 280 |
| Reference subtotal across scenarios | 832 |
| Mutating fault cases without new trace entry | 48 |
| Assertions | 4464 |

No new ISA identity or fixed credit. Counts are repeated bounded model runs, not independent silicon timing. No actual device callbacks beyond toy fixture, no hardware timer, reset or IRQ scheduling. Byte-only mapping; no word or partial multi-transfer integration in this new suite. No physical/observed CLT, no inferred device inactivity during unknown time. Runner is identified by commit 4ef0e314d2846de8e22d320719eb4f2fc33c4b40 and blob 457cfc8db819ba7f3fe641c8a86a60d50a049136. Native archive 05_CPU16_MMIO_CLOCK_BINDING01_NATIVE_20261216.zip, 167435 bytes, SHA-256 664febf26058b8e8354938ee55c5682b549d4c3093942542dabc930483a39c1a, Git blob d25d7aec3af56456d5b67b2be62f15cadf16a2d5. ZIP CRC and 12/12 payload checks passed. Exact original report and ZIP identity matched during connector publication bd33e4aa07e7a3d1e188f2c196d22fe5bbf3cebd. All ten primary paths independently verified by remote byte SHA-256, receipt 7d06ab62cd7fe6bee23fa7c6705f014347b4dafd. Direct DNS unavailable in agent container; GitHub connector succeeded.

Next: bounded lifecycle/reset seam using the existing pinned reset evidence; compare explicit timing policies only in synthetic scope, then assess multi-transfer partial effects and interrupt boundary integration. Fixed group 793/793, scoped nominal 826/842, disposition 842/842 unchanged. Main b68a5eec27c1502da015d8f129cda9d704bdd664 unchanged this cycle; no other-group, core, firmware, CI or central registry modifications.
