# GROUP07 — TCC monitor settling reference, conditional arithmetic only

2026-12-15. **MATHEMATICAL REFERENCE PASS; native downward filtered-word qualification OPEN.** Exact-image context 05269854. Inspection Stock 4c69df90ea8633547ed569cc3fdbd00758d8c186; Bench 130c2c657e67f658ab03392632f2e5d1d045d400. Reuse TCC43/44/45/46 and GROUP07_TCC_COMPOSITION_SENSOR_AUDIT_2026-12-15.md (03749e275b18e73cc45fc70bb263a803590aec48). No target execution.

## Mathematical scope and prior evidence

The existing MAIN56/57 reports concern a different FilterWord reference that stops on high-byte equality. They must not be used as the settling contract for the TCC43 target-directed blend, which has full-word equality as its terminal condition. This pass considers only the previously documented TCC43 mathematical reference at the already corroborated coefficient25, constant target, uninterrupted admitted updates. No varying-target reconstruction, firmware instruction validation or physical timing inference.

A standalone JavaScript calculation in the tool runtime enumerated all 65535 positive unsigned-word distances to a fixed target using distance reduction and dynamic programming. Cross-checked the result against direct word arithmetic at six representative fixed target codes over all 65536 initial words (393216 comparisons). Zero discrepancies, zero strict-progress or range violations. Both calculations implement the same mathematical premise; not an independent ISA oracle.

| Conditional quantity | Result |
|---|---:|
| Positive distances checked |65535|
| Direct word comparisons |393216|
| Maximum updates to exact equality |91|
| Maximum updates to within 256 word units |54|
| Distances reaching maximum exact update count |3169|
| First distance in maximum class |62367|
| Last distance in maximum class |65535|

Distance zero requires zero updates. Distance symmetry is a mathematical property of this reference, not an observation of downward runtime behavior. Time bounds cannot be deduced without an actual qualified schedule.

## Retrospective checkpoint consistency

The prior TCC46 rising profiles start at distance65280. The new conditional arithmetic reproduces the reported 54th and 91st update checkpoints (within one code and exact respectively). Prior TCC43 TPS stages also report 35 updates to within one code for distance9472, 16/53 updates for distance1280, and 23/59 for distance2560. These counts agree with the mathematical reference; the earlier traces are not reopened or rerun here. No added coverage for those observations.

The previously reviewed composition archive establishes decreasing sampled input values but lacks filtered-word observations. A calculated trajectory cannot substitute for those missing observations. No change to native downward status, no reconstruction of the composition trajectory and no recommendation to change calibration or operate hardware.

## Accounting clarification

MAIN65 (24b2e49816837f72d1168188d1e4d674d5f62947) already established temperature display inverse ambiguity, including 89 input codes mapping to the lowest output. The 88 codes strictly below the clipping threshold in SENSOR-HANDOFF-02 exclude the threshold code itself. These descriptions agree; neither is new coverage. MAIN56/57 mathematical counts likewise remain separate from the TCC reference.

Historical image SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38, historical source c1c27611af370f5a1e6a0342215c2caac6e066d6 and fixture 095e72114092887429cb8c0abbbee068cd15514f, owner WSL2 Python3.14.4 per earlier evidence. No fresh binary/dependency rehash or native execution. Zero additive independent global coverage. Group01/11 documentary handoff only; receipt not confirmed. Other dependencies unchanged. No firmware, calibration, XDF, emulator, hardware, CI, other-group or shared registry edits. Publication in group07 Bench branch, manual-only workflow, no dispatch.
