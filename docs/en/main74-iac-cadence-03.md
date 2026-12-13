# MAIN-74 / IAC-CADENCE-03 — native nine-tick cadence and model service latency (2026-12-13)

**NATIVE_CADENCE_OBSERVATION_PASS in the selected offline profile. Driver interval variation explained by model service-delay variation, not by timer period or divider changes.** Physical timing, general interrupt-delay provenance and active IAC regulation remain OPEN/DEFERRED as scoped below.

Group07 inspection HEAD and runner publication d60d1bc694acfad61a811ef682b66a2024f41990. Owner archive 07_IAC_CADENCE03_20261213_041742_518055.zip, 127744 bytes, SHA-256 06b42c34a2dd29a71c8e515878af556a35b2403bfa51752d4c6bb7d0f69b26a0. Direct read-only Python review: outer CRC 11/11, declared SHA-256 10/10, nested CRC 5/5, inner/outer member identity 5/5, AST parse 2/2, native summary identical to launcher copy. No archived executable code executed. Runner Git blob independently computed as 408b8691e234a2974bad0a5805199692807a293a, matching publication. Runner SHA-256 f8618cfdc8d68feccb8db39418ba17de929e18141436932a403fbf7192a5de2f. Native ZIP SHA-256 382274d06fa123241f51cee59779785f985559799d7ddd86a846014fb607f9d0; trace.csv 8a0f88220a0cbe4dcdd534ea23cc06c3b8bf18f412ecd9501b5c841d96933aa5; intervals.json 98471855996c47b5b7861dc56a955904f268e89ec773f9ccfab2bcc2f9e31a31; summary.json 83d8882e14bf810b9924e4457ad1406acb2cb654addc43120a4d8c5d25583c72; full.log 655f7f7516dbf81e01dee79bead4a288067119a71b065dc055ee78c8ddb123b1.

Owner WSL2 Python 3.14.4, exit 0, 77 s elapsed. Source c1c27611af370f5a1e6a0342215c2caac6e066d6; nine source pins PASS per owner log, fixture blob 095e72114092887429cb8c0abbbee068cd15514f. ROM 05269854 owner SHA-256 aef58a611d4fe4981ef8846fc9ee0b1cb2e42e81b0bdde9223c9cf73cc42ae38; underlying ROM/dependency bytes absent, not independently rehashed. Supplied 800 rpm, MAP77/TPS40, 1.2 modeled seconds, 16.777216 MHz reference. No reported CAM errors or division overflows.

## Independent CSV reconciliation

6031 rows, 4690 distinct clocks, nondecreasing order, event histogram exactly matches summary. 1404 each PIT_DUE/PIT_ACCEPT/PIT_IN/ELIGIBLE, 156 DRIVER_IN/OUT each, 101 MANAGER_IN, BOOT/END. All 1404 timer deadlines uniquely pair in order with accept, handler entry and eligible observations; all event timestamps ordered, all previous_pending values zero. All 1403 successive deadline differences exactly 14336 clocks (0.8544921875 modeled ms). 1403/1403 successive eligible divider values follow decrement/reload; all 156 driver entries have reload 9. Every one of 155 complete driver intervals spans exactly nine eligible and nine accepted PIT ticks, exactly 129024 deadline clocks (7.6904296875 ms). Independently reconstructed all 155 interval records from CSV, exact equality to intervals.json; all interval decompositions agree.

For each driver entry E_i and associated deadline D_i, latency L_i=E_i-D_i. Then E_(i+1)-E_i=129024+L_(i+1)-L_i for all 155 intervals. No pending-at-due events or missed/coalesced deadlines observed in this window. Model event timing only, not measured silicon latency.

| Quantity | Min | Median | Max |
|---|---:|---:|---:|
|Driver interval clocks|117574|129024|140520|
|Driver interval modeled ms|7.007956505|7.690429688|8.375644684|
|Deadline to PIT acceptance clocks (all PITs)|0|4|11830|
|Acceptance to driver entry clocks (driver PITs)|184|184|230|
|Deadline to driver entry clocks|184|188|11684|
|Change in consecutive driver latency clocks|-11450|0|11496|

All 1404 acceptance-to-handler-entry differences are 16 model clocks. Extreme driver interval attribution: longest interval = 129024+11496, consecutive driver deadlines-to-acceptance delays 4 then 11500 clocks, acceptance-to-driver entry 184 then 184. Shortest interval =129024-11450, consecutive deadline-to-acceptance delays 11500 then 4, acceptance-to-driver entry 184 then 230. Therefore most extreme jitter in this trace is attributable to varying delay before interrupt acceptance; the fixed timer and divider are not responsible. No claim of a specific interrupt or mask as the root of every delay; no event history for that attribution. Numerical extrema and median reproduce earlier two registered trace summaries, not independent validation of every old interval.

## Manager and digital output observations

101 manager entries yield 100 intervals: 154326/200718/213770 clocks min/median/max, or 9.198546/11.963725/12.741685 ms. Eligible-tick differences: 11 (1), 13 (6), 14 (86), 15 (7). Hence the median nominal 14-tick correspondence must not be asserted for every observed manager interval.

156 driver entry/return pairs; 143 positive unit digital steps, 13 unchanged positions, all 143 reduce distance to sampled target; all 156 phase deltas agree modulo four, targets unchanged within each observed driver pair. 144 command-code changes. This is digital state and command observation, not a physical actuator response or proof of active closed-loop regulation. Do not add these observations to previous independent movement qualification totals.

## Disposition

Accept one new owner native timing trajectory; no reviewer CPU execution, zero additive global independent coverage. Supersedes the remaining interval-variation question of IAC-CADENCE-02 in this selected profile. No repeat of cadence-only tests required. Specific interrupt arbitration/masking cause of every service delay remains unqualified; shared emulator and group05 work untouched. Next distinct group07 task: active IAC target producer and regulation observability, reuse existing MAP/TPS acquisition and digital movement evidence; no forced actuator commands, firmware changes or hardware output. Physical timing and actuator displacement DEFERRED. Group01 owns central register. Original archive is owner-held; this commit publishes documentary intake only, not binary ZIP. No other groups, firmware, calibration, CI or shared registry modifications.
