# D3 Chapter 7 — EOSAT-1 extension updates

## X-3 RS EDAC on SDRAM, 24 h background scrub — status: CONFIRMED (TBC removed); finding D3-DR-23

- Uncorrectable codewords per year with a 24 h scrub: 3.1 × 10⁻⁴ (Ch. 7 quiet rate, GCR LIS bound),
  4.6 × 10⁻⁴ (simulator rate). Scrub period for < 10⁻³/yr: 77.5 h (Ch. 7), 52.5 h (simulator).

## X-6 Position-dependent SEU rate in the simulator — status: SUPPORTED by analysis (finding D3-DR-22)

- Ch. 7 predicts 5.2–10.7 upsets/day (256 MB, generic SDRAM) against the simulator's 12.96/day; trapped-proton
  rate peaks at 116 × its mean in SAA passes; GCR rate 2.86 × its mean at zero cutoff; CREME96 worst week ×23.
  Proposal unchanged: SAA term + high-latitude term normalised to 1.5 × 10⁻⁴ s⁻¹; optional storm multiplier ~23.

## X-12 (proposed) Generic SDRAM radiation parameters for teaching — pending PLAN Q4

- Value: per-bit heavy-ion Weibull σ_sat 1.0 × 10⁻¹⁰ cm², L₀ 0.5 MeV cm²/mg, W 15, s 1.5; per-bit proton Weibull
  σ_sat 2.0 × 10⁻¹⁵ cm², E₀ 5 MeV, W 30 MeV, s 1.2; SEL per device σ_sat 1.0 × 10⁻⁵ cm², L₀ 8, W 30, s 2; two 1 Gb devices.
- Reasoning: Ch. 7 needs a device; no part is named (Q4). Values are order-of-magnitude representative of commercial
  SDRAM, not taken from a specific test report; to be replaced by open test data for a named part.
- Consistency: gives an orbit-average rate within a factor 1.22–2.5 of the simulator constant; no config change.
