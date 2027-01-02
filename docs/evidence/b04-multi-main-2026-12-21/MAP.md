# B04 • 05032017AA • QSPI and PCI receive slots

DDex89/neon-sbec3-firmware ecu/04-sbec3-stock-b03-b04 base 920e9e7a79a1f035fdb0460e6781d284fbde17b8. Static ROM plus four existing burst traces. No new native coverage.

## Transmit

QspiStop at 0x32088 starts with YK:Y = 0x31002. QspiService at 0x31FE4 toggles PciFlags mask 2, increments PciFrameCount every second completion and selects base + 11 * index. At count 8 the path at 0x32014 clears link-down. This explains the duplicate buffers in each series without assuming failed acknowledgments.

QspiSendFrame at 0x31EA8 writes 11 bytes to 0xFFD29 through 0xFFD3D at stride two and their sum modulo 256 to 0xFFD3F. All 128 captured buffers agree, including 96 initialization and 32 subsequent transfers. See records.json. A1 opens the sequence, A0 closes it. Their parameter meanings and peripheral side effects remain unknown.

## Receive

81 through 86 carry five byte pairs each. Treating the pairs as a receive configuration table is an inference. PciReceive at L31260 checks a nonzero low nibble of byte zero, shifts byte one left twice in B, compares against 0x78 and dispatches via 0x3105A. The effective index uses the low six bits. The 30 slot positions line up with all 30 jumps. All 13 zero pairs lead to 0x31714, which sets PciFlags mask 8 and returns. The 17 nonzero pairs have distinct destinations. Slot 8 contains 68 00 and reaches PciObdReceive via 0x312CE. A zero second byte alone does not mark an empty pair. No independent receiver trace establishes that these bytes are a message ID and length.

Source locations in src/05032017AA/bank3.asm include JumpTable_3105A, PciReceive, L31714, QspiSendFrame, L31FE4 and QspiStop. Next compare slot assignments with other PCI ROMs and receiver documentation.

Extract mapping.zip into mapping, MULTI_MAIN into sibling pack. Run python verify.py from mapping to regenerate slots.csv and records.json. frames.csv is copied from burst.zip. Use Python 3 with assertions.
