# Group 04 B04 • 05032017AA • 2026-12-21

Base 767e73c11ecdca2ecd625f2c21fb5d537f3fb53a, DDex89/neon-sbec3-firmware, ecu/04-sbec3-stock-b03-b04.

Cold and warm ramp runs match the previous drop_all pass records through 32. The fourth selector clears in pass 33. Transfer five starts in pass 34. With completion enabled from transfer five at +32 instructions, 32 of 32 subsequent starts return via QSPI. Permanent suppression gives eight starts, seven selector clears, no QSPI returns and one pending selector at pass 64. No claim about later passes, bus data, physical time or HIL.

results.txt columns are scenario, starts, IRQ returns, fourth clear pass, fifth start pass, final [busy, PCI, hardware error], last end reason.

Extract QSPI64_ext.zip into ext. Unzip the adjacent MULTI_MAIN ZIP into pack. Extract pack/g05.zip into g05 alongside pack and ext. From ext run python check.py to verify logs or bash replay.sh to regenerate. Python 3 with assertions enabled. Next test delayed completion near recovery threshold.
