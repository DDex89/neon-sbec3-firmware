# G03 dependency comparisons, 2027-01-02

Main 51059a11a895d3b8178a70856a021c4315d1335d. Candidate fixture 3e4f3219173077ec8ed27772c277d8aa25616b8b. No historical pin updates.

## SCI model at 16 MHz

Using the same five source-checked profiles as [the first replay](g03-reconcile-20270102.md), changed only the explicit fsys argument from 16777216 to 16000000. Kept clock-domain inputs including SLOT=16000, environmental transitions and run endpoint 44500000. GAP20 650/650 rows identical including recoveries. All five IRQ19 profile objects identical after JSON normalization, including every timestamp, byte, ISR count and the original all_rx=false. Historical verifier passed for all five, distinguishing polled F7 from 175 interrupt-driven reads. The test does not preserve wall-time baud or demonstrate oscillator accuracy. No inference about IRQ21.

Replay via tools/qualification/g03_reconcile.py with --fsys 16000000 as of 8da61a4d655f9a8b59c8af3b763a3d1ad029d849. Execution used staged files and per-ROM processes, not the git staging wrapper.

## Interrupted EEPROM operation 15D01

Runner [g03_eeprom_delta.py](../../tools/qualification/g03_eeprom_delta.py) uses run_b01_eeprom_15d01.py from main. Two isolated Python processes with the same ReCore 4a426d6b0c7ed3193f4f6c0f95e2f3a85dce7e2b audit dependencies and equates. Only cpu16sim.py changed from blob 6d3b53e241085d4f686af59a06cb5a3c05315d37 to fc1b15e450d526cf81a9bdaf00ff4718e1f61e0f. Four ROM hashes checked by runner, 04887050, 04887051, 05293013AC, 05293014AC. Both cores passed nine cut points per ROM and cleared/retained recovery per cut, 36 prefixes and 72 suffixes each. Sorted JSON output identical byte for byte, SHA-256 fc4d536c54cb933b5dea82c8b4ea061f33fe23ba0def328822332f16be4a3ecb.

Directed reset slice with supplied cursor, mirror and device state. No GPT fixture involved. No full restart or hardware qualification. No additional history credit. Natural EEPROM 15C05 remains open.
