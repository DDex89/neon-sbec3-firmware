# B01-DTC-FREEZE-FRAME-14F — offline representation

Status: STATIC PASS for selected primary-family internal response paths; NATIVE READY (published, not compiled or executed here). No new independent history or native PASS. The tests stop before the common response continuation/rejection routines, without any physical diagnostic transport.

## Actual verification in this turn
Read exact pinned src/04887050 and src/05293013AC bank0.asm, bank1.asm and 00_equates.asm at Stock 804af3afbc053940aba680dd3c234df2c558ce55. Inspected mode-02 dispatch and common payload-store boundaries, source support bytes, and CPU16 MUL/ADCA/IND20 behavior in pinned cpu16sim.py.
Opened both supplied 14B archives, CRC OK and identical result.json SHA-256 8828f2c654d601793c02fda15f4c5876f56f0a36b7ffa75beeddc19880a15271. Confirmed their recorded final frame per ROM. No independent native execution.
Directly read the already supplied exact primary B image in 03_B01_10A_PRIVATE_INPUT(2).zip: 131072 bytes, SHA-256 e2cd98527a32d0618d0c3f0bc0b637440d3a10e3447f93a51ae2fff49e539f23. Verified support bytes 7E 38 00 00 at 0333, B7 descriptor code word 1495, special selector byte 3A8A=89 hex, and 14D general descriptor pointer F10A with C8/C9 references. Independently checked all thirteen 14E B descriptor pointers and all four indirect lists against the exact image; reference IDs distinct within each list. Sibling checks remain runtime guards. Private image not uploaded.

## Internal response contract
Both families dispatch 14 table entries and construct internal payload bytes, with family-specific gating. A derives availability bit from the DTC-selection handler (priority >=3 and nonzero table code or override); other fields use the current flag. B recomputes availability for nonzero PID from priority >2 before dispatch; B DTC response itself follows support/row selection rather than that availability flag. The same raw frame header is therefore not sufficient to assume identical presentation behavior.

| PID | Stored field / transformation |
|---|---|
| 00 | Four support bytes |
| 02 | DTC table word or family-specific alternate source |
| 03 | Fuel-system status, second byte conditional on support |
| 04 | Load byte |
| 05 | max(0, coolant byte - 88) |
| 06–09 | (raw + (256 if bit7 set else 512)) div 4, conditional support |
| 0B | (raw MAP * 105 + 128) div 256 |
| 0C | stored RPM byte * 128 as big-endian word |
| 0D | (stored speed byte * 206 + 128) div 256 |

Single-byte results set internal length code 08; two-byte 09; support bitmap 0B. Primary A/B support bytes 7E 38 00 00 imply PID08/09 rejected in this selected frame-response path. These are internal encodings, not proof of a complete on-wire frame or measured physical quantities. The runner uses unchanged exact ROM, synthetic RAM in the offline CPU model only, and stops before response continuation/rejection. It does not transmit requests or responses.

From actual 14B B capture bytes (03 B7 01 00 00 DB 00 00 00 00 5F 00 00 00), predicted internal payload includes DTC 14 95, status 01 00, coolant 83, MAP 27, RPM 00 00, load/speed 00, trim 80 for supported first-bank fields. These are static expectations, not new native results.

## Matrix and publication
Runner tools/qualification/run_b01_dtc_freeze_frame_14f.py, final publication 55712cb980fdf5b21c0dc4ad7308c0c76c2aecf9, Git blob 2f15c5e4e61a526cfb7da4459b1ac1b332877ec9.
Independently enumerated the input tuples using a separate JavaScript enumeration: 1854 generated per primary-family model, 1853 distinct after removing one duplicate. The runner now asserts the same count for each exact ROM.
Plan per ROM: 1792 byte-domain cases (seven supported fields), four unsupported-field boundary cases, 14 archived-frame PID cases, 20 availability cases, nine fuel-status cases, five unsupported/invalid PID cases, three entry-gate cases, two alternate DTC source cases and five absent-frame controls; one overlap removed. Total 7412 planned directed cases, not yet executed.
The contract checks exact internal payload, unchanged frame and metadata, availability flag, response header, length code, bounded write scope and stop boundary. Support-profile equality is an explicit guard; an unexpected individual-ROM profile is not silently treated as equivalent.

## Package
14C: four observational histories READY; 14D: 992 directed READY; 14E: 130 directed READY; 14F: 7412 directed READY. Total new directed plan 8534, separate from four observational rekey histories. Next common launcher, one WSL command, then archive intake. No new firmware/calibration/emulator changes; prior independent histories remain 417 (148 B01 + 269 B02), prior directed count 6548 executions / 6468 distinct ROM-input states.
