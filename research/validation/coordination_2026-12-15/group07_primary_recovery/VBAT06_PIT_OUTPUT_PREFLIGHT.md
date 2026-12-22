# VBAT06 — PIT-local output and CalcDeadTime word observer preflight

2026-12-16. **HOST_OBSERVER_SELF_TEST_PASS 11/11; exact-ROM decode preflight PASS; native output observation OPEN.** Group07, exact 05269854 only. Bench inspection a5f4dbec627b7e908ce8615fde40fc13c21fdc88; Stock runner publication b31388ac47e4e124f3f9b1886337948ca2493075, tools/qualification/run_07_vbat06.py, Git blob fc5810a6d00ae1eefdd4f8c719b47e49bb0082a5, SHA-256 f00fea2d0639316313b36ad12bb19fef48b78af33b3c7efed4131b25a2fbdb74. This is a new offline observer of previously unrecorded outputs; not an attempt to increase counts by repeating the old neutral observations.

## Design and exact identity

Derived locally from the actual VBAT02 archive runner (archive SHA-256 68edc0e45f8f017d7f3caa087a000da24414047e275a40916e0ce64d2ad85cc8, previous published runner blob 5f138246acfc8a5a223a1f61b2d14dfbacb9a245). Preserve the nine exact dependency pins, original ROM SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38, ordinary boot/run, original input schedule, strict halt policy, original trace and prior observation checks. The additional observer does not change intermediate memory, model, calibration or firmware. The new runner derives and checks the selected instruction sequences from the exact image at execution.

Independently fetched the actual 131072-byte original from recore-sbec3 93e9658ba48077c5a859d703110e9eca15de09ad, blob e61e8c99813e95d2cfb4c8327c58bb2922fd01d0, and the exact decoder table from historical Stock c1c27611af370f5a1e6a0342215c2caac6e066d6, blob 7cc7427ae08bd042e4ec007aab8f3458257d5742. Connector JavaScript decoded 17 PIT and nine CalcDeadTime instructions including register load and output store boundaries. This is an independent static preflight, not instruction execution; the full image SHA-256 is checked by the runner on the owner host. Re-read historical fixture and CPU register definitions.

New observations:
- PIT: actual loaded ADC code and coefficient registers, repeated readiness polls, selected local output accumulator and post-exchange register high byte. Compare with the documented conditional arithmetic reference.
- CalcDeadTime: actual corrected input load, returned lookup byte, pre-store word and observed RAM word after store. Compare the shift/store representation (lookup byte times eight), not lookup table correctness or physical dead time.
- Preserve incomplete tail, reject overlapping capture after operand load, retain actual failure; report neutral/non-neutral coefficients actually observed without forcing a non-neutral condition.

Output vbat06_observations.json holds per-pair records and any incomplete tails; new native verdict requires nonempty completed observations of both paths and all selected output comparisons to agree. Old trace counts not credited again. A neutral-only run cannot establish non-neutral runtime qualification or independent acquisition provenance. A completed prefix does not establish hardware timing.

## Actual tests and limitation

Python 3.13.5 syntax compile PASS; --self-test executed locally, 11/11 host observer predicates PASS, including synthetic arithmetic output match, deliberate wrong output, incomplete capture and legitimate repeated polling. No real CPU steps. Published exact self_test JSON blob ab892c5916548b1be3401af7db9afb16d2186cea, SHA-256 70b786086ea9ae739466a43e046c4b4bb5386a89c867ebe3649ed80e709efdbf. Synthetic events do not prove model hook compatibility; that is the next native gate. Direct git ls-remote failed again with Could not resolve host: github.com. Search of accessible Project/Library metadata did not locate a complete local pinned source checkout or matching ROM archive; no assertion of absence on the owner Windows machine. No new native execution performed here.

## Owner host command

Run the published runner with Python 3 and Git available. The standalone launcher resolves Windows Desktop via the known-folder registry, looks for the pinned source in Desktop/repo, Downloads and Desktop, checks matching ROM bytes including nested ZIPs, uses an ordinary Git fetch fallback, creates a temporary workspace and emits a timestamped 07_VBAT06_*.zip on Desktop with original trace, extended observation JSON, summary, runner, log and SHA256SUMS. Native Windows execution has not yet been exercised; historical original run was WSL2. All files in the actual test archive must be rechecked before accepting any native verdict. No local script execution on owner machine claimed.

## Coordination

Group05 HEAD 4ef0e314d2846de8e22d320719eb4f2fc33c4b40 has new MMIO clock-binding runner/dependency sources; no incident response in issue #14 (open, zero comments at inspection). Group02 8345065e043fc8c41c9c4602f7fcd3b35a00ff9f adds long native heating launcher, not a V9 short-interval diagnosis. Group03 135f60017bb7e878bc299481fb8b4a3baf802ade unchanged. No closure of IAC or TPS dependency. No firmware, calibration, common emulator, hardware, CI, other-group branch or registry edits. Zero new native executions and additive global coverage.
