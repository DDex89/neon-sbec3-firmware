# TCC-11 — documentary reconciliation of nominal command-state semantics

Date: 2026-12-06. Scope: existing annotation and architecture documentation only, no new processor execution. Preflight: TCC-10 report and shared register blob b5a8d59542ed68608c69289df384ce2e4682561c; no existing TCC-11 found.

## Annotation comparison

Reviewed nine available per-ROM equate inventories and the architecture document (7d8fe2dc927e6c8cd3967526ec023404d42f0b44). Eight explicitly identify an active-low logical lock-up command, with a different symbolic container in family C. The ninth, 05269854, lacks the searched functional names. This is a comparison of existing annotations, not independently traced implementation or physical output validation.

| ROM | Family | Documented logical command symbol | Annotation blob |
|---|---|---|---|
| 04887050 | A | ControlFlags943 | cedff41fb8b96f4d65f51382d6d3362b3626e269 |
| 05293013AC | B | ControlFlags943 | eb48e2530ff17ebb127b374e372753e246b85844 |
| 05007038 | C | FanBusFlags | 7f1364e94af9483a641deb814444868e4202753b |
| 05293148AA | C | FanBusFlags | 7f1364e94af9483a641deb814444868e4202753b |
| 05269833AH | D | ControlFlags943 | 7389f834bbf63b06df78cdb2f01e7e0091a12698 |
| 05269833AI | E | ControlFlags943 | bcdcd15d17282e565c800ff334c6d207d462966a |
| 05293190AC | F | ControlFlags943 | fb259ec6b004d28a7f29257724cea95f4378364d |
| 05032017AA | G | ControlFlags943 | 29c315e1187350a73b698be22009bad88bf3827e |
| 05269854 | A | not annotated under searched names | e510d3e87bda0bd149d810dd883fd147888086f1 |

04887051, 05293014AC and 05269834AJ individual equate paths returned 404; no direct annotation claim for those three. Reuse of published sibling evidence remains distinct from direct verification. Two C inventories returned the same blob and do not constitute independent annotations. Eight ROM entries cover seven unique annotated blobs and all seven families.

## Common interface vocabulary

At the documentation/model level distinguish equipment applicability, permission to control, logical commanded state, physical clutch response and diagnostic observation. In family C the similarly named ControlFlags943 field documents cruise-control outputs rather than the TCC command. Do not map state by name alone, or equate a command with mechanical engagement. The existing routine and open-questions documents support the generic apply/hold distinction, but exact A/B per-table semantic naming and remaining diagnostic correspondence are not independently resolved in this pass. No source renaming or changes to other projects.

## Disposition

CLOSED for documentary command-state comparison across seven representative families; 05269854 annotation and direct ROM validation, three sibling annotation paths, exact A/B per-table semantics, remaining diagnostic correspondence, and dynamic/physical qualification remain OPEN. No new ROM reads or CPU16/HC11 executions. Previous reported table totals not incremented. No firmware, calibration, CI or hardware changes.
