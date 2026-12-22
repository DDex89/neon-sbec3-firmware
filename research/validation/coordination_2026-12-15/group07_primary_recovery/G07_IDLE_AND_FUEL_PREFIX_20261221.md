# G07 MAIN Sensors — idle calibration crosswalk and FuelSenderMonitor prefix
Date: 2026-12-21
Base Bench branch: ecu/07-main-datchiki @ a25a959b5bb9ae70227d2960e79c473ab84df5f3
G00 dependency routing: 947559658f8e82dac67d7db5dcd1df5acebe6758 (CPU16_DEPENDENCIES)
Owner calibration annotation commit: b9a5857d0844303a58a79f442d3651c0ae73b612
Exact stock ROM 05269854: SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38.
Corrected native core blob fc1b15e450d526cf81a9bdaf00ff4718e1f61e0f; historical core is not interchangeable.

## FuelSenderMonitor19
Independent archive audit PASS, native status INCOMPLETE_PREFIX. Corrected-core natural sequence reached 2304 passes, 9 writes to $010B, 36 rejected thresholds and no admitted threshold or low/high ReportFault calls. Execution was interrupted by the environment, not a failing assertion. Counter threshold 12 remains unobserved. Do not add this to existing coverage or claim end-to-end qualification. The earlier 1024-pass prefix is superseded for progress tracking, not deleted. Prefix SHA-256 fd9633a2c5af1b3e11746007863edc36c652385a50772e7c4eec867522752462.
Run the existing replay helper on an uninterrupted host; it fetches pinned sources and ROM, checks hashes, writes its own evidence directory. No RAM seeds, no direct routine calls, no artificial counter jumps.

    python replay_fuelmonitor19_clr.py

## Idle calibration static crosswalk
Owner units: tempc = raw - 128 deg C; mult256 = raw/256; raw = no asserted physical unit.
Owner family A 04887050 names ShiftIdleRateCoolant $1F76 and ShiftIdleRateCoolantPN $1F9C; family B 05293013AC $1F9B and $1FC1; family C 05007038 $2284/$22D0, ATX $228C/$22D8, IacCrankCoolant $20EF. The 05269854 ROM was not annotated by the owner commit; the following is a local structural crosswalk, not a claim of official porting or identical data.

Exact 05269854 reads $0333 (processed coolant; producer ProcessCoolantTemp, $11128 onward) and chooses table $1F9C if DriveFlags.5 set, otherwise $1F76. Lookup2D call $11968. Compare $0690 + $80 with lookup result (branches on lookup sign and unsigned carry), not an RPM or RPM/s comparison. Producer at $0A45C saturates the shifted signed filtered term to [-128,127] or takes alternate saved $068A. Raw thresholds:
- $1F76: (-29 C,115), (-7 C,117), comparator-domain signed codes -13, -11.
- $1F9C: (127 C,136), signed code +8; one-point table, not a measured temperature limit.
Do not substitute family A's point counts (3 and 2) into this stock ROM (2 and 1).
- $0EE2: structural BattTempHeatFactor analogue, points (-29 C,96/256), (18 C,40/256), (49 C,16/256), (77 C,1/256); reads $0333 at $0CF8E, writes $0594 at $0CF96. Unit attribution follows owner family A; no new dynamic validation.

## Existing observations, read inertly
IAC_REGULATION07 archive SHA-256 673ab37eeccb4620fdf45b50f03e675374fde5ae6c0bfee5f229e2ecdfac1b3a. 3445 rows (3444 post-boot) have $0333=154 -> 26 C after boot. No coolant sweep. The archived active flag means runner post-boot, not IAC actuation. rate_candidate is $065E (16-bit), rate_filtered_candidate $065C (16-bit), not the comparator byte $0690. Trace does not record the latter or $11968 lookup; observed rate fields must not be compared directly to raw table thresholds. Historical execution BLOCKED_OR_FAIL, EDIVS overflow at decimal 42004 ($0A414). No closed-loop IAC or gear transition qualification.
BATTERYTEMP13 archive SHA-256 19c473d5ea95dac284735736d2b18a54eca55f3de7dc9b66d70b684fcb5b5a09. Historical scoped PASS on old pinned core: 40 passes, 5 correction matches; tables $403E/$4054/$4064, not $0EE2. No heat-factor qualification; physical acquisition still unidentified. New audit does not invalidate or upgrade the historical scope.

## Routing and next conditions
- G07: uninterrupted corrected-core fuel run to threshold admission and natural report path; corrected-core IAC observation with explicit $0690, $065C, $065E, $0333, lookup selector and compare outcome, only after applicable G05 scheduling/division dependencies clarified. No cross-ROM extrapolation.
- G05: CPU16 semantics; G03: TPS retention and stock source responsibilities; G00: integration and coverage decisions. Do not modify those branches.
- Physical: DEFERRED. Native additive global coverage: 0. New static audit PASS only.
