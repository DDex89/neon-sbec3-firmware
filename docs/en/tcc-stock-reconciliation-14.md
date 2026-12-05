# TCC-14 — nominal speed display composition and TPS evidence reuse

Date: 2026-12-06. Scope: documentary and abstract arithmetic only. Physical tests explicitly deferred until the end of software qualification. Preflight JSON registry blob 37f092d12a318299c3c711735674fbfa0d69f6f1 (330 entries); TCC-13 present; no TCC-14 found.

## 05269854 speed representation

Reused MAIN-73 (current blob 04152c6d62af92a050c8594992dca609aa103604): historical 8192 fine/coarse arithmetic pairs and 256 diagnostic arithmetic comparisons, not counted again. TCC-13 establishes nominal half-mph consistency, not physical calibration.

New abstract composition evaluates the previously documented fine/coarse and display conversions together across the same 8192 working-word values. Reference for this illustrative calculation is the ideal unquantized nominal speed under the half-mph assumption. No new CPU execution or proof of full reachable domain.

| Quantity | Result |
|---|---:|
| Composite model input values | 8192 |
| Distinct displayed integer values | 206 |
| Monotonic nondecreasing | yes |
| Maximum absolute nominal fine error | 0.779526 km/h |
| Maximum absolute nominal coarse error | 1.584198 km/h |
| Maximum absolute nominal composite display error | 0.970886 km/h |
| Input multiplicity per displayed value | 16–64 |

These results quantify only the composed mathematical model, including quantization and upper-end saturation. They are not physical speed accuracy, and not cross-family proof. A single displayed value is insufficient to uniquely recover the underlying working word. Cross-variant speed scaling still OPEN.

## TPS and ADC reuse

FCC io_map.md blob ba4d0eb26d1105c896b0bab8c92885a0f7f22eae identifies the TPS input and the distinct VSS pulse input. Existing ECU-Test-Bench FCC_bench_adc_nominal_qualification.md blob e5f0043529c42a054c03ebf9f86030b0a0fb431f records 4872 historical software conversion assertions across eight channels (609 TPS), not new tests here. S02_reference_ratio_uncertainty.md blob 8431f96af71149c5f9bbd74d89511bab6ff8a540 records an offline passive TPS/VREF ratio sensitivity grid: 0.922115 percentage points common gain and 1.289930 percentage points independent extrema under the specific illustrative assumptions. Reuse only within that scope. These are voltage-ratio errors, not mechanical angle accuracy; do not add the counts again or treat them as actual sensor measurements.

Keep raw ECU values, measured bench voltage, reference ratio, processed throttle and mechanical travel distinct. No physical conversion profile assigned. Existing nominal ADC software qualification does not establish stock ECU input processing or filter lifecycle.

## Disposition

PARTIAL. Abstract composite quantization comparison complete for the documented 854 model; other SBEC3 variants, processed TPS semantics and stock dynamic qualification remain open. Physical VSS/TPS/actuator qualification deferred to the final stage, not a prerequisite for unrelated software analysis. Original 854 direct table reread remains open. No new CPU16/HC11 executions, firmware, calibration, XDF, emulator, CI, hardware or bench profile modifications. Historical counts unchanged.
