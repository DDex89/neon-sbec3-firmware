# CAL-DISCOVERY-48 — retained RAM lifecycle evidence

2026-12-05. Independent read-only source and original-ROM review. Current tree 38095431aea16b0ec487135b02c7d5479e771ff4 contains unchanged 05269854 source blobs relative to CAL31 pin 6a128c3eb135f90bfbaf6e77cb61612e8c0db0f5: bank0 a29905d26d99f79d36cf41ae991b0f764dea5b11, bank1 d52ae25c07425b84b3b70d4dba4e6aa60cfc4d26, equates e510d3e87bda0bd149d810dd883fd147888086f1. Original ROM fetched through the ReCore connector at revision 93e9658ba48077c5a859d703110e9eca15de09ad, blob e61e8c99813e95d2cfb4c8327c58bb2922fd01d0, decoded 131072 bytes. No fresh SHA-256 in this pass.

## Reset and retention evidence

Reviewed bank0 15928–15960, 16148–16215, 18525–18538 and 17030–17054. The checksum routine covers 258 bytes; both eight-byte candidate adaptive arrays lie entirely within that range (16/16). The normal reset initialization uses different starts for the two selected RAM-clear ranges, with 1742 and 1526 bytes respectively. Both ranges exclude all 16 candidate bytes. Controlled power-down calls the checksum routine twice in the reviewed path before returning to normal initialization. These are source-derived range and call-site observations, not executed CPU16 scenarios or power-cycle measurements. Retained RAM coverage does not imply actual retention across complete removal of supply, nor unconditional preservation through every reset or producer.

Bank0 14271–14309 seed-copy path and its conditional caller 16525–16529 rechecked. Stock seed eight bytes zero, stock copy-enable gate false, as CAL31 observed. Do not infer that RAM contents are zero or that the entire runtime adaptive function is inactive. Bank0 13051–13099 contains a conditional read/modify/write path and a separate read path using the arrays, with selected indices; full runtime index reachability and exclusive ownership remain unqualified.

Independent lexical scan of both source banks: six explicit immediate loads of the two array bases, all in bank0; zero direct literal Z-relative operands intersecting the target range using the scanned instruction-width set. Computed references, symbolic aliases, broad operations and unrecognized instruction forms are not excluded. Equate scan found no exact symbolic definitions at those offsets. This is not exhaustive RAM ownership proof.

## EEPROM restore boundary

Read bank1 EepromReadInit at 6008–6023. Independently decoded both 51-entry source/destination word lists from the exact ROM, big-endian. 51 unique source and 51 unique destination entries; destinations in RAM bounds; zero direct destinations in the 16 candidate bytes. Thus this particular table does not directly restore either array. This does not exclude alternate EEPROM reads, intermediate copies or indirect restore paths. No EEPROM dump or device programming used.

## Disposition

Strong static evidence for placement in the retained-RAM domain rather than direct restoration by the reviewed EEPROM table. Physical retention after key-off, loss of retained supply, other reset paths, full indirect ownership and first-use correctness remain OPEN. Next: controlled stationary bench observation with output loads disabled, separately recording normal key-off, reset while retention supply is maintained, and complete supply loss; compare read-only snapshots before/after, avoid any forced reset-state markers or altered stock calibration. No new simulator/native CPU16 execution, hardware test, generation, source or calibration changes. S01 OPEN.
