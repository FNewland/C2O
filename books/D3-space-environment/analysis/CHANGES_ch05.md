# D3 Chapter 5 — change log

## 2026-12-01 — first draft (agent D3b, chapters 5–8)

- Wrote `chapters/05_radiation_interactions.md` (about 6 200 words): Bethe derivation and PSTAR check, CSDA range,
  straggling, electrons (collision, bremsstrahlung, scattering), nuclear interactions, fluence/dose/LET/NIEL with
  conversions, range–energy method, worked example (EOSAT-1 wall: 21.9 MeV protons, 1.18 MeV electrons; 50 MeV →
  43.16 MeV), verification, summary, 8 problems with answers.
- Script `analysis/ch05_range_energy.py` (also the range–energy library for Ch. 6–8); NIST tables cached in
  `analysis/data/nist/`; numbers in `analysis/NUMBERS_ch05.md`.
- Figures: `fig_d3_05_1_stopping`, `fig_d3_05_2_bragg`, `fig_d3_05_3_range` (scripts in `figures/scripts/`, shared
  style helper `_style_ch05_08.py`).
- **Plan deviation:** figure numbering changed so figures appear in text order (PLAN had 5.1 range, 5.2 stopping,
  5.3 Bragg); PLAN.md should be updated by the editor. Tantalum (Problem 6 of the plan) replaced by tungsten, since
  PSTAR has no tantalum.
- House-style pass done (reversal frames, announced counts, stock words, em dashes).
