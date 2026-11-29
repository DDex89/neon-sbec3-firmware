# To-do for the edited calibrations (R&D)

[Русский](TODO.ru.md)

## Next

- [ ] Choose between 05007037-edited A and B; compare them on the bench.
- [ ] Read the part number and the ROM of the 1996 ECU in the car; check whether the family C code
  fits it.
- [ ] Automatic transmission: review the low-confidence items of [mix-sohc-mp-egr ATX](mix-sohc-mp-egr/atx_review.md);
  find the 31TH torque converter clutch control and calibration in family C; decide which
  transmission fault codes apply; a family C automatic image, if found, replaces the B transfer.

## Possible later improvements (to check, not planned yet)

- [ ] **WOT time enrichment.** The code has an enrichment that builds up after a sustained WOT
  (`WotEnrichControl`, `WotTimeEnrichMax`). It is off in every image we have, including Mopar
  05007038 (thresholds $FE / $FE). With the thresholds opened, the Mopar parameters add about
  +5.9 % fuel at 7000 rpm after about 16 s of WOT ([details](05007037-edited/README.md#simulation)).
  Before switching it on, log a wideband O2 sensor on real drives with long full-load pulls, for
  example uphill, and set the thresholds and the table from those logs. This would be our own
  change, so it becomes a separate variant, not part of 05007037-edited.
