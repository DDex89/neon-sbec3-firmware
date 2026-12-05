# MAIN-45 — Family C annotation crosswalk (read-only)

2026-12-05. Source pin 374446933c3b0a04eb201ff68850bae102042586. Scope: annotation consistency only, not a calibration or firmware change. Extends MAIN-38 by comparing metadata fields and variant-specific table differences. No new instruction executions.

## Crosswalk

| Existing inherited label | Catalogue digital input | Catalogue digital output | Metadata disposition |
|---|---|---|---|
| BaroFuel / CalcBaroFuelAdder | BatteryVolts2 | InjectorFuel80A | Existing x_in=Baro conflicts with the catalogue; x=raw is appropriately conservative, y=raw retained. The inherited description, including its scaling statement, is not established for Family C. |
| InjectorDeadTime / CalcDeadTime | Baro | Separate base-fuel correction word | Existing description says battery voltage although the actual catalogue input is Baro; x=raw retained. Existing y=pwus32 is inherited and not independently physically qualified. |

The two Family C variants have identical ported label blobs (0cae24626fa5ad903a3aa24eaf8897ceecbe36e6), table metadata blobs (023fe2948f896090c0321d364e2c4b8c3ceb045a), RAM metadata and routine notes at this pin. The generated 05007038 catalogue (98c9d849f21d6a14ae6b925569e6129736dd4d78) reports the digital inputs and outputs above. The 05293148AA versus 05007038 comparison (8b72765f5785b6b51230774c652b0ba0976da2a2) reports six differing bytes in the first table and one in the second. Shared annotation identity does not imply identical calibration contents. Use variant-specific evidence for any later physical interpretation.

## Disposition

Two inherited descriptions conflict with the established digital input roles; one explicit input field conflicts; one inherited output unit is not independently qualified. This is an annotation issue, not a newly demonstrated stock control defect. Maintain the existing generated artifacts and executable sources unchanged; use this crosswalk as a documentation-only clarification. Formal annotation changes remain pending review of downstream metadata dependencies and independent physical-unit evidence. No source rename, table edit, XDF change, emulator change, hardware operation or CI invocation. MAIN-45 and B03/B04/S01 remain OPEN. Historical execution count unchanged.
