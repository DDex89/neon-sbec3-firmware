# B04 • 05032017AA • QSPI restart

Base d378b567af91f762d2242cb1e0902b8234ab5039, ecu/04-sbec3-stock-b03-b04. Four 20-pass CPU16 ramp replays. First completion relative to the drop_all busy clear at 159601 warm or 161638 cold. Later completions at +32 instructions.

| offsets warm / cold | starts through 12 | starts through 20 |
|---|---:|---:|
| -624 / -654 | 16 + 5 | 16 + 8 |
| -623 / -653 | 32 + 2 | 32 + 8 |

The net +13 is +16 initialization starts and three fewer subsequent starts at the cutoff. In both late traces the first sequence ends before 0x382DE clears busy. PciFlagsInit at 0x320C2 writes RAM 0xA02 from 0 to 6. QspiCheck at 0x3205E changes 6 to 4 and calls QspiStop. Main pass 10 repeats all 16 transmit buffers byte for byte. PC 0x32014 clears 4 to 0 inside the last IRQ before RTI. See src/05032017AA/bank3.asm in the base tree.

The first low bytes are A1, 81 through 86, A0, each twice. The following command sequence is 06 03 06 04 03 03 04 06 in all runs. No assertion of identical subsequent payloads or physical link acceptance. Buffer snapshots are 24 bytes from 0xFFD28. The next task is to map the command fields to the receiver specification.

Extract burst.zip into burst and the adjacent MULTI_MAIN archive into pack. Extract pack/g05.zip into sibling g05. Run python check.py inside burst for saved evidence or bash replay.sh on Linux to regenerate. Python 3 with assertions required.
