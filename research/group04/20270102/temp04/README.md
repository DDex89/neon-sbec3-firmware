# Group 04 • 05032017AA • PCI temperature consumers

Base 1132ca9a597b88bdd1f9cdfd82e1609859bdbc76. CPU16 simulator blob fc1b15e450d526cf81a9bdaf00ff4718e1f61e0f. Execute from package root with PYTHONPATH=current/core python3 temp04/run.py and PYTHONPATH=current/core python3 temp04/scan.py. For repository use PYTHONPATH=tools and extract the MULTI_MAIN archive into pack. Enable assertions.

Each of 256 iterations resets RAM separately for slots 23, 16 and 26. Handler calls run to RTS. Consumer blocks are entered explicitly with EK=0. No continuous Main, peripheral or physical unit qualification.

Slot 23 stores floor(115*x/256) minus 10 at Z+9C1. The signed tests at 3A09A through 3A0BE produce masks 00 for 0–146, 01 for 147–149, 03 for 150–151 and 0F for 152–255 in Z+F2. ROM bytes at 4E6 are 39 37 3A 39 hex. Negative values -10 through -1 stay below the thresholds. Setting mask 02 at Z+6BE after receipt forces zero for every input. SXT at 3ABAC also treats this byte as signed. Degrees and sensor identity remain unverified.

Slot 16 inputs 4*x cover all 256 output codes. A20 receives x and A21 mask 02 is set. ROM 0330 = 22 hex. Its clear bit 0 branches from 2C42A to 2C4B2, skipping the lookup path. In the separate block at 2C6EE the load from A20 is replaced by A5E at 2C704, verified with complementary input 255-x. Other uses of A21 remain possible.

Slot 26 stores all 256 repeated-byte test words at A1E without setting A21 bit 0. No direct Z-relative 16-bit displacement load of A1E or A1F identified by scan.py. The scan lists aligned candidates, may include data and does not resolve indirect access. Next trace A5E producers and downstream users of the F2 mask.
