# To-do for the edited calibrations (R&D)

[Русский](TODO.ru.md)

## Next

- [ ] Choose between 05007037-edited A and B; compare them on the bench.
- [ ] Read the part number and the ROM of the 1996 ECU in the car; check whether the family C code
  fits it.
- [x] Automatic transmission: ATX rebuilt as a 31TH with the PCM torque converter lock-up
  (`TccEnableUpdate` / `TccLockupControl`, stock family C calibration), FCC 4874156 − 4874154 map
  difference, P0740 and P1899 on; the lock-up verified in the simulator (2026-11-30).
- [ ] Automatic transmission: check that the car's harness has the lock-up solenoid and the P/N
  switch on the pins family C uses (the decisions of
  [atx_review.md](mix-sohc-mp-egr/atx_review.md) were made 2026-11-30).
- [ ] Possible later: exhaust rework without the downstream O2 sensor. Before it: check whether
  family C uses the downstream sensor in the fuel trim; then disable P0420 and the downstream
  sensor codes (circuit, heater, response) in the fault table instead of removing code; note
  that the catalyst monitor readiness then never completes (an OBD inspection may reject it).

## Possible later improvements (to check, not planned yet)

- [ ] **WOT time enrichment.** The code has an enrichment that builds up after a sustained WOT
  (`WotEnrichControl`, `WotTimeEnrichMax`). It is off in every image we have, including Mopar
  05007038 (thresholds $FE / $FE). With the thresholds opened, the Mopar parameters add about
  +5.9 % fuel at 7000 rpm after about 16 s of WOT ([details](05007037-edited/README.md#simulation)).
  Before switching it on, log a wideband O2 sensor on real drives with long full-load pulls, for
  example uphill, and set the thresholds and the table from those logs. This would be our own
  change, so it becomes a separate variant, not part of 05007037-edited.
