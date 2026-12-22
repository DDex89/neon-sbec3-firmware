# G07 TPSLEARN18 — observed blocker and G05 incident handoff (2026-12-21 UTC)

**TPS learning OPEN / BLOCKED_DEPENDENCY. Retention OPEN / BLOCKED_DEPENDENCY.** Three model runs halted on strict signed division overflow at 0A414. This is not a model or physical qualification. No additive global coverage.

Exact ROM 05269854, SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38; source base c1c27611af370f5a1e6a0342215c2caac6e066d6, nine exact Git blob pins verified. G07 Bench input HEAD b2fa30a552ad5c78d7f1391719c3180ee7b4f68a; firmware G07 f0d447ba66abdbae5683b6759d86defa0dad37d8. G03 HEAD c026a839f62ef63203b4947e27656ffddf05cfff; recent constructor, reset, MAIN, ADC and fault evidence does not demonstrate learned TPS restart retention. Prior MAPTPS07 and HIGHSPEED17 remain intact. No execution on real hardware, no modifications to ROM/calibration, no forced RAM, no altered division policy.

## Exact stock static crosswalk
- MINTHR at F8009. Reset startup writer CF1E observed in all three runs, producing 3 from initial zero model state; boot raw/working 40, relative 37.
- Runtime store 11AC0: diagnostic substitution 64; 11B38: downward adjustment; 11B72: opening increment; 11C7C: gated increment (switch 0303 bit0, RPM high byte >=48, MAP<93, limit 61, flag 031F bit3 clear).
- Relative TPS store 11C9A: max(0, working TPS - MINTHR).
- SwitchInputsRead 12270 reads word at F8800; synthetic external bit0 was proposed only at that read site, not forced into state RAM. Its physical pin assignment is unverified. Both runs stopped before the planned asserted read occurred. Do not claim switch-input admission.
- Retention: Reset's marker check at $06 (4AB5) and later startup recalibration at CF1E require independent lifecycle/state provenance qualification, not mere copy of a scalar.

## Actual profiles
| Run | Initial inputs and change | Completed/observed MAIN boundary entries | Relative stores audited | Runtime learning | Outcome |
|---|---|---:|---:|---:|---|
|1|2000 rpm, MAP raw20, TPS40; planned later stages not reached|8|8|0|EDIVS 0A414|
|2|800 rpm ramp to 2000, MAP77 then requested20, TPS40|81|81|0|EDIVS 0A414|
|3|repeat profile 1 only for new operand/provenance trace|8|8|0|EDIVS 0A414|
All three independent archive CRC/manifest, recorded relative arithmetic and prefix status checks pass. Prefix correctness does not qualify the aborted scenario. No DTC substitution runtime store observed. No actual learned value suitable for restart testing. Initial host preflight reject on incorrect assumed read PC 12272 (correct 12270) did not reach CPU execution; preserved log.

## G05 direct evidence: division incident
Same address as IAC07 incident; new observation at model clock 1743820 in profile 3. This does not prove original IAC07 operands were identical.
- 0A3FE LDD $0200,Z: source word 0x3B9B = 15259.
- 0A402 SUBD $0202,Z: source word 0; D=15259.
- 0A406 STD $0658,Z: stores 15259.
- 0A40A LDE $0200,Z: E=15259.
- 0A40E EMULS: E:D = 0xDE0CFD9 = 232837081 (15259*15259).
- 0A410 LDX $5208: IX=0x0780=1920. Exact ROM word at 0x5208 = 0x0780; addressing is not immediate.
- 0A414 EDIVS: E=3552, D=53209, IX=1920, CCR=8448 (0x2100), mathematical quotient 121269, which is outside signed 16-bit [-32768,32767]. Strict model halted; no remainder/IX postcondition inferred.
- TPS baseline3, working40, relative37, RPM high59, MAP40, switch state0 at failure. No native learning write.

Independent archive-only auditor verifies operand arithmetic and the overflow condition against trace records, without executing the archived runner. G05 needs review of producer provenance for $0202 and the actual CPU16 hardware division exception/overflow behavior. Do not switch fixture to permissive quotient policy, patch calibration, or admit TPS learning from this prefix. G03 must qualify retained-memory lifecycle before restart testing. Next G07 task not dependent on these gates: FuelSenderMonitor diagnostic natural counter threshold.

Artifacts: native ZIPs (each contains exact runner, summary and observation JSON with member SHA256), individual audit JSONs, logs and source scripts. No original proprietary ROM bytes included in delivery.
