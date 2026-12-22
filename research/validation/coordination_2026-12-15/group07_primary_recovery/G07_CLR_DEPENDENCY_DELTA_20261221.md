# G07 MAIN Sensors — corrected CPU16 dependency delta — 2026-12-21

Coordination owner directive CPU16-CORE-CLR-WRITE-ONLY-20261218, Bench commit aa7f312cb062f9f5847d5fd8aa2dc81bc0491be3. Historical evidence remains unchanged. Corrected firmware revision ad00ed9cdadcbedd02a4c4e3d37b2f8486296159: core blob fc1b15e450d526cf81a9bdaf00ff4718e1f61e0f, fixture 0606c72040bd8cf16b8ea544c07c9cc3f644eca7. Other seven historical paths identical byte-for-byte. Fixture now resolves ROM identity using roms/README.md (blob 15e1b33b1b4506e1db919eae96b637aac0ca9807), added pin to profile-applying fuel runner. Exact ROM SHA256 unchanged. First host preflight missed README; corrected dependency, no native qualification from that preflight.

Group00 owner fault/fuel/spark renames inspected (eec331ce6, d96815a67, 2760ab949): no selected 05269854 source/blob changes; routine addresses used by G07. Group03 ROM-PROFILE-13 da1767ddd provides independent stock IRQ word-clear evidence. G03 current HEAD 77333e6c; G05 Bench HEAD 7f87d0fb; no new learned-TPS retention or resolution of exact EDIVS incident established by recent commits. Do not assume hardware qualification.

## TCC MAIN OBS phase resets

Historical archive SHA256 9dfb509b18dd9157aa3231b9084166e9602318c21ddfc52afedec03867bb1954; original status BLOCKED_OR_FAIL, completed model trajectory, 485 control entries, 243 monitor entries, two phase anomalies (3->1 and 4->0). Original result preserved.

Corrected-core startup-only profile 0.22 model seconds, exact same stock image and candidate crank/cam timeline, actual 23 counter-byte writes, 58 TCC call/return observations, 19 Control entries. Independent replay of each byte write from zero and every sampled TCC counter confirms 58/58. Two full word clears:
- 0x5130 at clock 690582: counter 3->0, next observed TCC counter 1.
- 0x508A at clock 1644076: counter 5->0, following TCC counter 0.
Natural low-byte increment 0xE680. Both phase jumps match historical observation clocks exactly; new direct trace, not proof of all historical intermediate writes. Corrected short native scoped PASS. No additive global coverage. Full corrected-core replay complete: 485 Control and 243 Monitor entries, all 484 full intervals have correct observed call order, 482 ordinary phase pairs, two identical jumps. 161446-byte trace.csv is byte-identical to historical trace, SHA-256 145b23cf0984de73492bf540281f42b5fba1db70bd04d4dc9249df065c0c9e5e. Same original BLOCKED_OR_FAIL due to obsolete unconditional phase continuity predicate; no change to historical fail/admission. Active firmware runner re-pinned at 66193b00beea2042355f7d501df4fd5cf26a130a; predicate unchanged. A future full trace writer-based gate must be separately qualified. Corrected archive SHA-256 9220f4841acafdfd3ac8bfb114f49f4483bee71dcf841b9e518f5fd2dbc2e01a.

## FuelSenderMonitor

Original old-core job interrupted after logging 1536 passes / Count3s=6, no final archive. No native qualification. Corrected run records atomic archive prefix every 256 natural MAIN passes; no state seed, no restore, no injected counters. Independent 1024-pass prefix audit: 4 actual counter writes, 16 threshold rejects, zero accepted, no low/high ReportFault calls. Target 3136 passes and threshold 12, not yet qualified. Raw mux $0328=0, BatteryVolts=227, no crank/cam edges. No re-count of historical coverage. Local full-replay helper syntax check PASS; end-to-end Git downloader not executed in cloud, due long execution/environment interruption risk. It verifies exact source and ROM and retains prefix/log and full archive; generic invocation `python replay_fuelmonitor19_clr.py` from the unpacked delivery. No original ROM bytes included.

Group07 remains OPEN; TPS/MINTHR remains BLOCKED_DEPENDENCY, while core correction changes future inputs rather than rewriting existing evidence.
