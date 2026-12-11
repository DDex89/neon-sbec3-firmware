# B01-WARM-DTC-PROVENANCE-11B — owner-run intake, 2026-12-11

**2/2 observational NATIVE PASS**, four ReportFault events, selected primary early histories with SRI seed 032F. Additive native history count **0**: B01 148, B02 269, local cumulative 417. 11A failed in runner integration (missing A allowlist, inherited snapshot method collision); 11B corrects those issues without changing stock firmware, calibration or emulator. B01/B02 remain OPEN.

## Artifact identity
- B01_WARM_DTC_PROVENANCE_11B_NATIVE_20261211_165159_862702.zip SHA-256: 512a8a533469da64ad7b74d5f12d18c47d0bedadd4680b4fd2ecd7b5fc09d6de
- result.json SHA-256: 73aa5da0ad699a9415bcd105f3bd81af762852867f61a15b44a7835b0aa0aba8
- full.log SHA-256: 48748c2a78e4b50a99a98f7b9cc58925663fa75b409542b474f22ae830aa135a
- runner.py SHA-256: 2b2da07edc9fce57b981b3c4627558a028f6a0f71e80c3ef04759c9840a3ac14; Git blob 2ba9981fc3240d10af3e99200c979bbada668186, commit a25bd9b5e41d49e756870c2d03d16cdf14f8b931.
- base_runner.py SHA-256: cfe2eb88eae9bbd5efdefcf6504c74ea8b115e0c734077338c514daa8a56d743; Git blob d6bffd9430d3c6cbb4c5c68e8383b094477ec845.
- ZIP CRC 4/4, three declared SHA-256 values match, both Git blob identities match published versions; all four structured log events equal JSON records. 122 reported path/blob pairs match prior independently verified canonical pinned-tree manifest SHA-256 b5efc25ecb7a5edd4ddcbc695c43578df5c1e3095236e20bf371476d33d40975 (sorted path + space + blob SHA, LF between records, no trailing LF).
- Stock source pin 804af3afbc053940aba680dd3c234df2c558ce55; Python 3.14.4, owner WSL2. ROM identity reported and checked by runner; raw binaries absent from this ZIP, not independently rehashed here. Original ZIP retained by owner, not uploaded in this commit.

## Native observations
| ROM | P-code | Actual caller PC | Descriptor | Attr | Disposition | Entry to exit-branch clocks |
|---|---|---|---|---|---|---:|
| 04887050 | P1495 | 1A2F4 | 3C2B | 83 | pending slot 1 allocated | 230 |
| 04887050 | P0412 | 13E26 | 3703 | 03 | attribute gate reject | 32 |
| 05293013AC | P1495 | 1EEDC | 3C56 | C3 | pending slot 1 allocated | 230 |
| 05293013AC | P0412 | 17048 | 372E | 03 | attribute gate reject | 32 |

Both P1495 reports enter pending path (1BD80 / 1E6C4), FaultPending1 00->B7 and FaultPendingCount1 00->01; slot 2 stays zero. Threshold byte 1B (27). P0412 does not change pending state, and neither code enters confirmation path. Both target FaultMem/FaultSet bits remain clear; MilFaultCount, FreezeFrameFault and DiagStatusFlags remain zero at recorded boundaries. P1495 pending remains at the final observation boundary. This is not a verified physical MIL output or an EEPROM readback.

P1495 caller is LdpCircuitCheck / Sub_1EE9A; preceding observed reads at F8803 and F8801 are zero. P0412 caller is QspiOutputStatus; RR0 bytes FFD00/FFD01 read 00/00 at PCs 13CDE / 16F32. OutputStatusWord=0000 and AsdRelay940=E7FF at P0412 entry. The observed values are from the existing idealized fixture, which returns QSM completion ready and does not model physical driver feedback. Selected reads establish immediate provenance, not complete upstream signal causality.

Baseline matches earlier execution: A first calls 3739474/3763054 clocks, foreground 160634; B first calls 3755210/3777590 clocks, foreground 152696. No clock regression at measured boundaries. Exactly one observed call per code per history; no repeated-call counter evolution measured. Clocks are model clocks, not physical timing.

## Disposition and remaining work
11B CLOSED for the two selected primary histories. DTC Provenance parent PARTIAL NATIVE PASS: sibling exact-ROM observation and repeated naturally admitted events / confirmation and retained-state lifecycle remain OPEN. No synthetic calls or forced confirmation counted; no inference of physical persistence or full output-driver fidelity. Next choose targeted sibling observation or repeated naturally admitted report trace, preserving earlier baselines and avoiding double counting. No fresh execution in intake. Group 01 to reconcile documentation and original evidence.
