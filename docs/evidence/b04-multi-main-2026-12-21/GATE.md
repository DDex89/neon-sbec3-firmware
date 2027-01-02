# Group 04 • 05032017AA • B04 QSPI

DDex89/neon-sbec3-firmware ecu/04-sbec3-stock-b03-b04 base bbe0578f1e30d533152fbb55a624bcbb3f299cfb.

The reference is the first drop_all write at 0x382DE in the ramp fixture. Only the first asynchronous completion is delayed. Later completions use +32 instructions.

| Boot | Zero | Last local normal clear | First local timeout clear |
|---|---:|---:|---:|
| warm |159601|158977 (-624)|158978 (-623)|
| cold |161638|160984 (-654)|160985 (-653)|

At both adjacent pairs the IRQ enters immediately. The handler clears bits 0x80 and 0x02 of RAM 0x947, leaving 0x40. On the earlier side PC 0x3806E sees 0x60 and 0x38088 clears 0x40. On the later side PC 0x3806E sees 0xE2 and branches to 0x3821C. The timeout write occurs at 0x382DE. The adjacent traces have 21 versus 34 asynchronous starts by Main pass 12. This classifies the timeout write, not every entry to the recovery routine.

18 short search traces and 44 full scenarios with shared boot prefixes. Ten consecutive offsets per boot around the local transition, sparse samples elsewhere. 22 scenarios with timeout, 22 without. All 1068 starts have matching returns. No universal monotonicity, hardware time, PCI payload or HIL claim. Next compare the scheduling of the extra starts around the transition.

Extract gate.zip into gate, adjacent 04_B04_MULTI_MAIN_QSPI_20261221.zip into pack and pack/g05.zip into sibling g05. From gate run python check.py for saved evidence or bash replay.sh on Linux with Python 3 assertions. JSON files contain full runs and .log files stop at the first clearing of bit 0x40. Offsets count emulated instructions.
