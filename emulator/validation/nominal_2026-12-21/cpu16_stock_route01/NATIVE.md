# G05 native routing 01

Run python batch.py with assertions enabled. Extract G04 04_B04_QSPI_GATE_20261221.zip inner gate.zip into g/ and nested multi-main g05.zip into native/. Supply verified build/05032017AA.bin. Input SHA256 pins are checked in the runner and G04 dependencies for gate.py, core and ROM.

44/44 complete parsed JSON matches including 4 KiB RAM digest. Each starts fresh at reset. 12 Main iterations per case. Original boot fixture through Main entry. Routed ADC samples, status and QSPI reads checked against fixture. Byte writes normalized at bridge. Synchronous completion, PIT step schedule, pending arbitration and QSPI deadlines remain host modeled. No production coordinator or hardware admission.

Mode, delta, steps, IRQ events, asynchronous transfers. Last row totals.
  
```
cold -10 223746 189 21
cold -100 223746 189 21
cold -1000 223745 189 21
cold -12000 223744 189 21
cold -15000 223739 189 21
cold -20 223746 189 21
cold -2000 223745 189 21
cold -250 223747 189 21
cold -4000 223745 189 21
cold -50 223746 189 21
cold -500 223745 190 22
cold -649 223742 202 34
cold -650 223742 202 34
cold -651 223742 202 34
cold -652 223742 202 34
cold -653 223742 202 34
cold -654 223745 189 21
cold -655 223745 189 21
cold -656 223745 189 21
cold -657 223745 189 21
cold -658 223745 189 21
cold -8000 223742 189 21
warm -10 221289 189 21
warm -100 221289 189 21
warm -1000 221286 189 21
warm -12000 221286 189 21
warm -15000 221290 189 21
warm -20 221289 189 21
warm -2000 221286 189 21
warm -250 221289 189 21
warm -4000 221286 189 21
warm -50 221289 189 21
warm -500 221291 202 34
warm -619 221292 202 34
warm -620 221292 202 34
warm -621 221292 202 34
warm -622 221292 202 34
warm -623 221292 202 34
warm -624 221286 189 21
warm -625 221286 189 21
warm -626 221286 189 21
warm -627 221286 189 21
warm -628 221286 189 21
warm -8000 221293 189 21
[9790724, 8460, 1068]
```
