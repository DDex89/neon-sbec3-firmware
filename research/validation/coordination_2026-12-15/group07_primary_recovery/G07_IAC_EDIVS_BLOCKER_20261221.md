# G07 — corrected-core IAC blocker and FuelSenderMonitor replay

Branch base a4462c1cf523040dc6de50b5369f835887ce9529. Pinned firmware ad00ed9cdadcbedd02a4c4e3d37b2f8486296159. ROM 05269854 SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38.

## IAC: new observed blocker, not a pass
Three independent reset-to-MAIN runs with corrected core, natural crank/cam fixture and coolant stimuli -29, 26, 90 C (processed raw values 99,154,219). Each has 39 writes at $0A45C to $0690 and then EDIVS overflow at $0A414; no sample of comparator $11974/$11980 or its branches. The 90 C stimulus quantizes to processed 91 C. No RAM/ROM forcing; div_policy=halt; no cam errors; ROM unchanged. Archive audit confirms producer writes, not threshold qualification.

At +26 C, operand probe at clock 27547532: RAM $0200=8011, $0202=0; E:D=0x03D3:0x3FF9 (64176121 = 8011*(8011-0)); IX=1920 (stock word $5208=0x0780). Truncated signed quotient 33425 exceeds 32767 by 658. Genuine arithmetic overflow on these modeled operands, not evidence of a CLR regression or EDIVS opcode defect. Reason for the initial segment-history zero, and actual hardware overflow aftermath, remain unresolved. $065E is still zero at exception, $065C=10566, $0690=127. Do not apply saturate/truncate/keep to promote coverage.

G05 routing: inspect provenance of $0200/$0202 startup/IRQ timing and real EDIVS behavior; G07 will re-run after owner clarification. G00/G01 intake: native BLOCKED, archive audit PASS, physical DEFERRED, additive global coverage 0. G05 Bench HEAD observed 7f87d0fb349955b3b7df3a39cf55bd66de7b83bb; G00 EXT branch 02900564bfc786868be5a7e0d07d0f1a9c394723; no edits to those branches.

## FuelSenderMonitor
2304-pass archive was recovered, hash-verified, and published at a4462c1cf523040dc6de50b5369f835887ce9529. Independent fresh corrected-core run reached 512 passes; exact bounds, event records and counter writes match the first 512 of archived 2304. No threshold admission yet. Long replay requires uninterrupted host; supplied replay helper checks ten source blob pins and ROM hash, runs 3136 ordinary MAIN passes and independently audits the result. No artificial counter increments. The local command is `python replay_fuelmonitor19_clr.py`; on Windows the default result directory is Desktop. If a run aborts, preserve the partial ZIP and log. Do not claim report transition until actual gate and report row are observed.

## Reproduction
Archive contains original replay scripts, IAC probes, JSON traces + independent IAC audit, and logs. Run `python audit_iac_divtrace22.py .` from extracted archive. IAC probes require the same pinned source/ROM directory; `python run_07_iac_divtrace22.py <pins> iac_divtrace.json`. No physical or global coverage increment.
