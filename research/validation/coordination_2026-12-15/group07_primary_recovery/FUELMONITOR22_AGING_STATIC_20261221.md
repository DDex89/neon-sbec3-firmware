# FM22 DTC aging static delta

Pinned firmware ad00ed9cdadcbedd02a4c4e3d37b2f8486296159; bank0 blob a29905d26d99f79d36cf41ae991b0f764dea5b11; bank1 blob d52ae25c07425b84b3b70d4dba4e6aa60cfc4d26. Static only, additive coverage 0.

MilLampUpdate $1BA6C requires $0588 mask 0x80 set and $010F mask 1 clear, then sets $010F mask 1. If list $98 nonzero and age $9B >= 0x32 and $BA zero, calls ClearFaultHistoryAndCurrentState. L1BAA6 increments $9B unless increment wraps to zero (saturates at 255). FaultListAdd L1BE5C resets $9B to zero. L1BBEC also reads age threshold. No explicit direct bit-clear of $010F mask 1 found in scanned bank0/bank1 literal operands; indirect, overlapping word and startup bulk writes remain unexamined. Thus no verified ignition-cycle or warmup-cycle unit.

Bank0 L05038 onward compares RefPeriod to words $052F and $0531. RefPeriod < $052F enters L05070, sets $0588 mask 0x80 if previously clear, clears $010B word and $03A0 and $0477, captures MAP. RefPeriod >= $0531 clears $0588 mask 0x80; intermediate band leaves it unchanged. Bank1 L11E5A also clears mask 0x8E conditional on $047E mask 0x10. This supports engine-running hysteresis interpretation, not yet calibrated RPM or native verification.

Next: trace startup/bulk initialization of $010F, identify calibration values and ROM row bytes, native lifecycle test with natural engine-run gate and no injected state. Prior FM22 checkpoint readback verified blob 659291476964a57a229644270b722a925c7bc246. No hardware admission.