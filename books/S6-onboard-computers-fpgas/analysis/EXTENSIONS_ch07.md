# S6 Chapter 7 — EOSAT-1 extension proposals

## E4 (revision) — TID requirement for OBC parts
- **Proposed value.** ≥ 14 krad(Si) demonstrated for every OBC part (RDM 2 on the 3-yr, 95 % dose of 6.82 krad(Si) behind the 2.5 mm Al solid-sphere series minimum), replacing the interim ≥ 12 krad(Si). At CDR, parts between 5.8 and 14 krad(Si) may be accepted on a part-level sector analysis (D3 sector dose at the OBC 2.91 krad(Si)).
- **Reasoning.** Series baseline: design life 3 yr is the sizing case; 2.5 mm minimum shielding (D3 X-1). D3 X-4 (≥ 20 krad for all EEE parts) satisfies this.
- **Source.** D3 Ch 6 dose–depth and sector analysis; [ECSS-E-ST-10-12C]; finding S6-DR-26.

## E5 (completion) — SEE parameters
- σ_sat = 1.6 × 10⁻⁸ cm²/bit over 432 128 bits (GR712RC on-chip memories) [Sturesson-2011]; Weibull `[ASSUMPTION: L0 = 1 MeV cm²/mg (sensitivity 0.5 and 3), W = 15, s = 1.5]` — the paper publishes none; corrected upsets were seen at every LET tested from 1.1.
- Resulting GCR rate at the OBC: 0.018–0.23 upsets/day for the device (0.18/day for L0 = 1, unmodulated spectrum); protons not included.
- SDRAM physics rate: D3's generic-device rates scaled by 39/32 for check bits: 13.0/day (quiet, LIS), 6.33/day (400 MV), 303/day (worst week). Simulator training rate 12.96/day unchanged.
