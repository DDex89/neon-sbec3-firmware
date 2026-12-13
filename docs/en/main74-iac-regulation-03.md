# MAIN-74 / IAC-REGULATION-03 — ordinary RPM error observation and MAP qualification gap (2026-12-13)

**STATIC + DOCUMENTARY PASS for selected RPM error arithmetic and sampled update/hold relation; active RPM/MAP target regulation OPEN.** Group07 only. Inspection HEAD d5bf70bfac57d59962fcd7c4e025da5a17d98920.

## Evidence reuse

Reopened owner 07_IAC_REGULATION02_20261213_081016_194025.zip locally as inert CSV/JSON, CRC PASS, independently recalculated archive SHA-256 b3afc3799df24216f28d5a70437b2890ca358a6f59720b2e8e3aa06cdde94214. Trace hash and environment recorded in IAC-REGULATION-02. Fixture c1c27611af370f5a1e6a0342215c2caac6e066d6; owner-reported ROM 05269854 SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38; no raw ROM or fixture execution here. Re-read exact bank0 source blob a29905d26d99f79d36cf41ae991b0f764dea5b11, lines 12563–12647 and 14341–14365. Separate error representation from output correction; do not transfer physical RPM units from other ROM catalogues.

## New targeted analysis

Parsed all 846 records and paired 101 complete manager intervals. Of those, 94 contain exactly one RPM routine entry and one subsequent MAP routine entry; seven contain neither. The latter is a downstream observation of the error field after the RPM routine, not an instruction-level store trace. No selected signed-adjustment routine entry.

The selected source calculates a 16-bit difference of segment-speed representation and the selected reference, with a separate event qualification. In these 94 paired intervals the reference-selection bit was clear at every RPM routine entry, the sampled ordinary reference was 7552 and the alternate reference was zero. The following comparisons use only that observed ordinary reference:

| Segment-speed code at RPM entry | Reference code | Error word at subsequent MAP entry | Signed difference (code units) | Count |
|---:|---:|---:|---:|---:|
|0|7552|57984| -7552|48|
|6103|7552|64087| -1449|46|

All 94/94 agree with (segment code minus reference code) modulo 65536. These are code units, not RPM or physical engine-speed error. At RPM entry the selected event bit is set in 30 intervals and clear in 64. In all 30 set observations the error word differs at the subsequent MAP entry; all 64 clear observations hold the same word. This is a sampled correlation consistent with the selected source, not exhaustive proof of each branch or all intermediate writes. Only two distinct numeric operand combinations, not 94 independent test cases. RPM and MAP entry separation is 1606..7432 model clocks; not direct arithmetic latency.

At all 94 MAP entries the sampled qualification byte 0667 equals 2 (bit 5 clear); the selected MAP source checks that qualification as one of several admission conditions. Other required operands, including the earlier qualification byte, are absent. Thus MAP active correction is not established in this profile; do not identify a unique complete cause or claim a controller defect. At RPM entry, MAP entry and manager exit the observed target is unchanged within all 94 selected intervals (143 for 93, 131 for one). Error computation is demonstrated numerically in the sampled ordinary profile, not a causal target response.

## Next distinct task

Prior registered MAIN74_SENSOR and MAIN74_TPS01 owner results already show directional MAP transfer and primary TPS transfer; TCC38/41 add working and relative TPS observations. Do not repeat those tests just to show ADC transfer. For a distinct offline variable-input qualification, observe ordinary supplied sensor changes, error publication and target/consumer history without modifying intermediate state or forcing admission, and classify unadmitted profiles as observation-only. Distinguish open-loop model input response from actual closed-loop physical stability. Remaining input is a naturally qualified trace with actual error-to-target correction, or a justified new ordinary observation profile. No repeat of the fixed-input regulation02 run. Physical DEFERRED. Zero new native trajectories or additive global coverage. No firmware, calibration, common emulator, other groups, shared register or CI changes.
