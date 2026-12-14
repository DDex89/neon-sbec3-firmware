# MAIN-74 / IAC-REGULATION-05 — digital movement and overlap review
2026-12-15. **EXISTING TRACE DIGITAL MOVEMENT PASS; active RPM/MAP regulation remains OPEN.** Group07 only. Inspection base 1d6eddf1163fb888e53d26095a8c0e74cc13d95e; Bench group07 HEAD 00807cf914f52578f475a28146ef451b266a9792. Reuse REGULATION02/04 and prior cadence evidence.

## Primary archive intake
Local Python zipfile/csv/json/hashlib read-only analysis, no archived code execution. REGULATION02 original 07_IAC_REGULATION02_20261213_081016_194025.zip SHA-256 b3afc3799df24216f28d5a70437b2890ca358a6f59720b2e8e3aa06cdde94214, 846 CSV rows. REGULATION04 original 07_IAC_REGULATION04_20261213_082615_890746.zip SHA-256 19381ae0dbaa7e7b0f806307b641cc34c4367c9cb1e96e1161900ba91c8dd9b2, 3803 CSV rows. Both CRC PASS and 20/20 complete manifest member SHA-256 comparisons PASS. Owner source c1c27611af370f5a1e6a0342215c2caac6e066d6, fixture 095e72114092887429cb8c0abbbee068cd15514f, WSL2 Python3.14.4, exact ROM 05269854 reported SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38. No fresh ROM/dependency rehash in this cycle; exact ROM readback documented TCC45. Prior reports main74-iac-regulation-02.md and main74-iac-regulation-04.md.

The newly supplied 07_VBAT02_20261213_235124_904013(2).zip is byte-identical to the previously mounted original, 63520 bytes, SHA-256 68edc0e45f8f017d7f3caa087a000da24414047e275a40916e0ce64d2ad85cc8, CRC PASS, manifest 9/9 PASS. Existing NATIVE_VBAT_OBSERVATION_PASS retained without recount (Bench profiles/GROUP07_SBEC3_VBAT_02_2026-12-13.md, commit 1e81d1ffde33e46b492eda6ea0bf1074b2a3c9a1). Not a new IAC input.

## Digital driver observations
Pair DRIVER_IN/OUT by ordinal, verify strict pair order and nonoverlap. REGULATION04 793/793 pairs ordered and target unchanged between entry and exit. REGULATION02 156/156 likewise. Every one of the shorter trace's 312 driver boundary rows matches the corresponding longer trace prefix across 37 common fields excluding sequence ID; this includes modeled clocks. Do not sum those 156 pairs as independent observations.

| Entry relation | REG04 positive unit step | negative unit step | unchanged |
|---|---:|---:|---:|
|Target above position|174|0|13|
|Target below position|0|24|12|
|Target equals position|0|0|570|

All 198 observed unit movements are toward the sampled target. All 793 phase changes agree with the signed position change modulo4. Digital command changes in 198/198 movement pairs and one additional initial no-movement pair; remaining 594 unchanged-position pairs have unchanged command. Pair clock spans: positive movement 882 clocks in all174, negative 888 clocks in all24, no movement 52..886 clocks (median52). These are model boundary intervals, not physical motor step duration. All movement occurs in initial stage; 429/429 later pairs hold position and target. No observed active MAP regulation.

## Publication visibility
REG04 180 recorded publications, 111 sampled by at least one driver entry and 69 not sampled. All 793 linked driver entries have target matching their linked publication. First observed entry after each of the 111 sampled publications: min/median/max 200/59944/125972 model clocks = 0.011921/3.572941/7.508516 ms. All 69 unsampled publications have a following replacement, lifetime min/median/max 4322/4322/16914 clocks = 0.257611/0.257611/1.008153 ms. This measures sampled publication visibility, not actual first instruction reading it or a hardware deadline. Prior counts retained, not credited again. Initial driver command and movement are distinct observations; do not infer physical movement from command.

## Disposition
New retrospective partition of 793 existing driver pairs, 111 first-visible intervals and 312 exact overlapping rows; no new independent native trajectories, zero additive global coverage. The previously observed lack of active RPM/MAP regulation is not resolved by these results. Physical movement, load, position and timing remain DEFERRED. Next distinguish the already qualified digital movement contract from missing ordinary closed-loop response; only a justified independent passive observation is useful. TPS lifecycle and FCC V9 dependencies remain open. Handoff to group01 via this report, no delivery claimed. No firmware, calibration, XDF, emulator, CI, hardware, other group or central register changes.
