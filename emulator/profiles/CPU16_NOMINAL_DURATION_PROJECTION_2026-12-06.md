# CPU16 nominal duration projection — isolated synthetic contract (2026-12-06)

Research ID: CPU16-NOMINAL-DURATION-PROJECTION-20261206. Owner: ECU-Test-Bench/main. Scope: generic supplied-duration arithmetic, no CPU execution or instruction-duration determination.

Preflight: MD blob e95e37d8539d2a593324f6a88b9f5c4eb811e3ea, JSON blob ea91b217fc03125e25bc3acdee859a64ab995ff2 (424 researchDeltas), worklist blob 459725feee99c9755863800983f28e1ad9d2e929, stock references 12ce4c10d5834fcc752bb456e1c3c9991c9a055d, ReCore dinofuel-128k references 3182612d5e18fdcc24fe6fa7cb1b31bd7c5a412f. Existing generic tick contract and nominal eligibility/consolidation reused at their existing scope. Targeted cross-repository search did not find this exact synthetic projection contract; not an exhaustive branch audit.

[Standalone test](https://github.com/DDex89/ECU-Test-Bench/blob/5c74dcc5be6ee0791bfce4a6a679c3b0b9ce61f0/tools/verify_generic_nominal_duration_projection.mjs), Git blob 7304b92aff464614171dfeb0d0e427568b2d795a. Connector evaluation PASS. Independently reconstructed source in local runtime matched Git blob using git hash-object; Node v22.16.0 standalone run exited 0 with identical JSON result:
```json
{"status":"PASS","assertions":87677,"histories":4095,"prefixes":19116,"unknownPrefixes":10107,"rejections":13,"newCpuExecutions":0,"observedClt":null}
```

The test covers supplied positive integer or null durations, three origins, sequences up to length five, exact BigInt prefix reference, cumulative known subtotal, persistent unknown absolute nominal coordinate, and overflow/invalid controls. Observed coordinates always null; no imputation of missing durations. This extends the prior generic accumulator test with unknown-duration propagation, not additional CPU semantic coverage. The same 87677 assertions were reproduced in both environments and are counted once. No CPU source, opcode binding, peripheral model, firmware, calibration, XDF, CI or hardware changes. Nominal integration remains 41/793; independent timing and hardware OPEN. Next: reconcile the nominal reporting contract with existing qualified fixture evidence, without claiming measured time.
