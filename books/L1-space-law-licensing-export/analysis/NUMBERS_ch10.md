# L1 — Numbers, Chapter 10 (Liability and insurance)

Script: `analysis/ch10_insurance_mpl.py` (run 2026-12-01; output `analysis/ch10_insurance_mpl.json`). Casualty screening by SpaceCDF `reentry_casualty()` (design/packages/spacecdf-common/src/spacecdf_common/physics/debris.py) on Chapter 12's component list (`ch12_debris.json` D8, [ASSUMPTION: masses and materials partly assumed; L2 owns the final list, E-6]).

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Counted fragments (pieces) | 6 | – | C | battery cans 4, lens 1, Ti thruster body 1; wheels, star-tracker optics, fasteners < 15 J | per-fragment energies listed in json |
| Surviving mass | 0.325 | kg | C | as above | 4 × 0.025 + 0.125 + 0.100 = 0.325 |
| Debris casualty area | 2.3136 | m² | C | (0.6 + √A_i)² summed | second implementation 2.314 m²; floor 6 × 0.36 = 2.16 m² exceeded |
| Population density (i = 97.39°) | 14 | people/km² | R | SpaceCDF screening table | – |
| Casualty expectation | 3.239 × 10⁻⁵ (1 in 30 873) | – | C | DCA × density | hand: 2.3136 × 1.4 × 10⁻⁵ = 3.239 × 10⁻⁵; equals ch12 D8 |
| Margin factor vs 1:10 000 | 3.09 | – | C | 1e-4 / E_c | by hand |
| Value per casualty V | 10 000 000 | EUR | A | [ASSUMPTION: illustrative round figure, not sourced] | results scale linearly |
| Expected loss E[L] | 324 | EUR | C | E_c × V | dimensional: people × EUR/person |
| E[L] at 1e-4 / 1e-5 | 1 000 / 100 | EUR | C | – | by hand |
| UK baseline / E[L] at 1e-4, 1e-5 | 60 000 / 600 000 | – | C | 60e6 / 1 000, / 100 | by hand |
| P(N ≥ 1), Poisson / exact | 3.239 × 10⁻⁵ / 3.239 × 10⁻⁵ | – | C | Poisson(E_c); Poisson-binomial over 6 pieces | two methods agree |
| P(N ≥ 2), Poisson / exact | 5.245 × 10⁻¹⁰ / 4.371 × 10⁻¹⁰ | – | C | as above | ratio 1.20; Poisson overstates (allows multiple hits per fragment) |
| MPL-style casualty count (P ≥ 1e-7, 14 CFR 440.3) | 1 (both methods) | – | C | – | small-E_c limit: P(N≥2) ≈ E_c²/2 = 5.2e-10 < 1e-7 |
| E_c at which 2nd / 3rd casualty enters MPL | 4.472 × 10⁻⁴ / 8.434 × 10⁻³ | – | C | √(2e-7); (6e-7)^(1/3) | closed form; Figure 10.2 step positions |
| MPL-style loss | 10 000 000 | EUR | C | 1 × V | – |
| UK baseline / E[L]; / MPL-style loss | 185 242; 6.0 | – | C | 60e6 / 324; 60e6 / 1e7 | by hand |
| Lens fragment casualty area; E_c contribution | 0.4076; 5.707 × 10⁻⁶ | m²; – | C | A = 0.001478 m² | (0.6 + 0.0384)² by hand |
