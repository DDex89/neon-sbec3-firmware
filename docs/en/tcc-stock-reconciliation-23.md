# TCC-23 — SBEC3 nominal relative TPS arithmetic
2026-12-06. Owner: Stock SBEC3/main. Preflight central MD 38d0b30a78925c534df26f55db3e20f9d0df88c2; JSON 5401d3d2eb7ed280eedb3e8732db8c50e74a75f0 (439 researchDeltas); worklist 48e65768e0af51d98f239cc8e6b6c1b0f419fb3f; Stock index 5d55b1a0103d86bee9458f4c94d3f99b467b3488. TCC-22 retained. Scope: ordinary nominal sensor arithmetic and selected documented consumer roles; no changes to executable code or calibration.
 
## Selected ordinary relative representation
Read the named source publications in one representative of each A-G family. The fourteen selected six-line arithmetic sequences agree after local-label and whitespace normalization. In this scope the relative quantity is max(0, Throttle - ThrottleClosed), in the ECU's internal byte representation. Throttle and ThrottleAboveClosed are therefore not interchangeable. This matches the mathematical form of the selected FCC TCC-21 publication; physical scaling, input acquisition/filter provenance, baseline learning and scheduling equivalence do not follow from this result.
 
| ROM | Two source blob identities containing selected publications |
|---|---|
| 04887050 | 601d59d4e39ce5623a2b7960d8de913c3d9b0c11 / acb4b0098910df5926d04e63c2bb121c0c3bfc66 |
| 05293013AC | 81aa8e6db5ed95e74c9b8a05034ba09bb72c181d / c40f669dd32dcec886a14ce53d43b35a8b41d49b |
| 05007038 | d169b26557a54632d84a84f7689c40bef04fb5d3 / 0f1598661145e1fe54101e79036f4786defbb21b |
| 05269833AH | 4031921cdcec924f60e045067461212e9f9df655 / f580286079b645daee46325971dfc29bedf27808 |
| 05269833AI | 85bb3a253216885ffd155f27aa9e3fe2019848bc / 9b699e53e3c8c1a55ca521d9674bff7bfeb7d6d3 |
| 05293190AC | 2941e3ebd1d6932193a3fd69939a849823594850 / ed73be48b05a050e275c65a268cad0921046d3e1 |
| 05032017AA | 9004837bfeb924ea18b3042e4f505138477bd6ff / 214d9156b12e4bf49ecfe1a6cd75982e1622c85a |
 
This is selected source correspondence, not exact-ROM execution or proof of all writers, path reachability, sibling equivalence or 05269854 equivalence. Do not count TCC-21 four FCC observations again.
 
## Selected ordinary catalogue consumers
Read seven representative Stock catalogues; selected TipInThrottleIndex, DecelLeanThrottleScale and IacRollThrottleScale entries agree on the named relative input. Deceleration metadata additionally names ThrottleLast. All 21 selected input-domain observations agree; geometry 9/3/5 points in six representatives, 9/5/5 in C. This is documentary role evidence, not verification of actual table axes, calibrated values or actuator behavior. Reuse MAIN-43 historical filter tests without increment. No new model, native or physical execution.
 
## Disposition
Selected nominal relative arithmetic STATIC PASS in seven representative SBEC3 sources, and mathematical form matches FCC TCC-21. TCC-23 PARTIAL: raw-to-processed producer semantics, learned baseline lifecycle, first-use validity, remaining siblings and 05269854, complete cross-architecture equivalence and functional TPS/TCC integration OPEN. Physical deferred. No firmware, calibration, XDF, emulator, CI or hardware changes.
