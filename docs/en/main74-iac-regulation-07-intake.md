# MAIN-74 / IAC-REGULATION-07 — owner archive intake
2026-12-15. **BLOCKED_OR_FAIL (original owner verdict retained); completed prefix RPM arithmetic PASS; active regulation OPEN.** Group07 only. Inspection base f0bd5449ccb34e48fed744e2e463a997a0882c0a. Runner publication 03e607a7a26f0a9925e90eabc9bf4064f2ffa96d, blob 0df23eca528e1a4c9f43ab662dbe0b068368f81d independently matched archive and connector readback.

## Primary identity
Owner archive 07_IAC_REGULATION07_20261215_013759_672101.zip, 100077 bytes, independently computed SHA-256 673ab37eeccb4620fdf45b50f03e675374fde5ae6c0bfee5f229e2ecdfac1b3a. Local Python read-only review: outer CRC 10/10, manifest 9/9 with complete member coverage, inner CRC 4/4 and inner/outer byte identity 4/4, AST parse 2/2, launcher native_summary equals summary.json. No archived executable run. Runner SHA-256 9174995eb13374bd04ca6aa3c8a88dcb15ef0254f46e568c0ef53b8c3d16146f; trace.csv f1f1836927aa6faf59cc443cd2f359a09aa2297495eb5ce6a21d21c140911996; full.log 246f95a378efd50e715b6e77fb3d8b851c953fb85aa6e506ab31a81159001533; summary.json fd7b2110bf819b06ca533d64874fddf7476453e373d9fcb0c16e37816071fc25; original_native.zip 377c21ef493c1ff620ee3d73714e30eb8ecf05cfd7f3e091b0446861a44838ef.

Owner WSL2 Python3.14.4, launcher exit1, elapsed184 s. All nine dependency pins and ROM digest reported PASS, source c1c27611af370f5a1e6a0342215c2caac6e066d6, fixture 095e72114092887429cb8c0abbbee068cd15514f, 05269854 SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38. Underlying ROM/dependency bytes not in archive, not independently rehashed in intake; exact ROM identity previously verified TCC45.

## Interrupted execution
Owner log shows signed division quotient overflow and model halt, zero reported CAM errors. Preserve failure and strict halt policy. No END, run_ok, completed final summary or publications.json. Last recorded sample at 5.501746 modeled seconds from BOOT (not the exact failure timestamp), after entry into the fifth profile segment. Final two profile segments were not observed. The trace does not provide the operands and complete instruction state at the fault, so cause attribution to CPU model, fixture or firmware is unqualified. No hardware defect conclusion or workaround proposed.

## Completed observation prefix
3445 CSV records, 3444 distinct clocks, contiguous sequence and nondecreasing time, histogram matches summary. 461 manager entries and 460 returns, 454 RPM entries and 453 MAP entries; one final unpaired entry excluded. 715 driver entries and returns, 180 target changes, zero selected adjustment entries.

| Segment (planned input RPM) | Completed RPM/MAP entry pairs | Matches existing difference reference |
|---|---:|---:|
|800 initial|244|244|
|800 to 650|28|28|
|650 hold|154|154|
|650 to 1050|25|25|
|1050 partial hold|2|2|
|Total|453|453|

All 453 ordered pairs agree with the previous modulo-65536 difference reference using observed ordinary reference code. Twelve distinct operand combinations in the completed prefix; ten additional combinations relative to the two in REGULATION06, not global unique coverage. All 453 entry pairs have unchanged target. All 180 recorded target changes occur in stage0, final publication at 2.451095 model s. All 1492 rows from stage1 onward show target=position=150. Driver pair deltas: 174 positive unit, 24 negative unit, 517 unchanged. Startup movement must not be attributed to subsequent RPM variation. Partial observation does not demonstrate active regulation, complete return to initial condition, closed-loop stability or physical motion.

## Disposition
One new interrupted owner trajectory, 453 retrospective arithmetic matches, zero new successful native trajectories or additive global coverage. Maintain original fail outcome and distinguish valid prefix observations. Next dependency: ask CPU16 model owner to review the recorded signed division halt under the exact pinned environment and determine whether a qualified observation fixture is available; this is a documentary handoff, not confirmed delivery. Do not alter arithmetic, suppress the halt, tune inputs to avoid failure, or change another group's implementation. Active IAC regulation remains OPEN. TPS lifecycle and FCC V9 remain prior dependencies. Continue independent evidence work rather than repeat the failed scenario without new information. No firmware, calibration, XDF, common emulator, CI, hardware, other group or shared registry changes.
