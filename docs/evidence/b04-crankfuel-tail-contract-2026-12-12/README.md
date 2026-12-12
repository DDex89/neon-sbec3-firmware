# B04 CrankFuel arithmetic tail — independent fixed-point model

Base e073837a6481fab1bed7d70493f7d00a2fb713de. Group 04. Prior Lookup3D stock dependency accepted; no repeat. Selected isolated arithmetic suffix after table-dependent operand preparation, starting with STD ScratchA and ending at original RTS. This avoids claiming the entire procedure has a verified oracle. Synthetic RAM operands are not a complete startup state or a physical fuel-delivery test.

| ROM | Entry | Exclusive end | Final 2D table |
|---|---|---|---|
| AI | 12340 | 123D0 | 09F9 |
| AJ | 12340 | 123D0 | 09F9 |
| F | 125F0 | 12680 | 0A85 |
| G | 1240A | 1249A | 0A83 |

AI/F/G source inspection confirms corresponding arithmetic and original four-cylinder calibration. AJ routine-byte identity previously established, its table bytes and cylinder calibration are explicitly checked on original input by the runner. Source bank1 blobs AI 06d72876c488f0d376cc1d8ad6eaeb06f13c86ab, F b003e072bf333feed1619c8fa11b446e1aab0979, G 265b30db5755fc8c68ceeb4980597dae072f1896. Bank0 source blobs AI 11ee87b1dd371da1cf9bb6922b3895cc985c04b7, F 0e75dba4e18e598fde263433f114903218c996e6, G 09b7d689212daf6cd42c8d53485a6d8fe502b3c0. All source addresses refer to stock images.

## Arithmetic model

Unsigned rounded Q16 product R(a,b)=floor((a*b+32768)/65536). The three decay terms are multiplied successively, with zero interpreted as skipped multiplication (identity). The vacuum term is always applied, including zero. The optional additive term stores the intermediate value in Scratch8, then adds a rounded Q16 product modulo 65536. For stock four-cylinder configuration, halve with truncation then multiply by three, retaining low 16 bits. Bank result saturates at 65535 when pulse >= 16384. Otherwise bank = 4*pulse. Final coolant term is floor(bank*factor/256), without rounding; factor is 64 in AI/AJ/F and descending integer interpolation 96 to 32 over columns 177 to 232 in G. Stock table identity and Lookup2D code pin verified by test admission, not assumed from source similarity.

Independent arithmetic identity check executed in JS: 393216 comparisons of rounded Q16 against separate quotient/remainder decomposition, 65536 saturation comparisons, zero disagreements. Synthetic vectors checked numerically: the selected base codes 10965/10966/10967 with vacuum 0xFF00 yield pulses 16383/16383/16386, straddling saturation. These checks are arithmetic only, no native instructions executed.

## Native qualification plan

tools/b04_crankfuel_tail_native.py and tools/b04_crankfuel_tail_local.py. 4 ROMs x 16 operand vectors x 256 coolant codes = 16384 cases. Four RAM fill seeds distributed deterministically. Synthetic values include zero branches, rounding, optional addition, overflow/wrap and saturation boundaries; high operands do not establish physical reachability. Verify original full ROM/core hashes, decoded entry/RTS/lookup and calibration pointer, original four-cylinder count, full non-stack RAM, stack balance, IPL, final E, unchanged flash, read/write/PC guards. Call isolated suffix with synthetic frame; no controller hardware or output actuation. Retain failure in log and ZIP. No modification to firmware, calibration or core. Native execution pending local WSL; no dynamic credit yet. Earlier Lookup3D raw ZIP/log archival still pending, acceptance report already published. Next after suffix qualification: independent upstream operand derivation and native full CrankFuel with actual startup state, then continuous Late Join. B03/B04/S01 OPEN; physical DEFERRED; main and registry unchanged.
