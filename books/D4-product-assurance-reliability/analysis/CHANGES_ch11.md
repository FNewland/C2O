# D4 — Changes, Chapter 11 drafting pass (2026-12-01)

- Wrote `chapters/11_radiation_hardness_assurance.md` (Chapter 11), about 6 300 words: §11.1–11.5; worked examples (a) dose bracket, (b) RDMs, (c) SEL detectability, (d) EDAC scrubbing, (e) SEFI and the reboot counter; 2 figures, 1 table, 8 problems with answers.
- Script: `analysis/ch11_rha.py`, which uses the SpaceCDF screening model `spacecdf_common.physics.radiation.estimate_radiation` (MIT) as the Phase A tool, cross-checked against ALENA2022 and STEINER2025. Figures: `fig_d4_11_1_dose_depth.py`, `fig_d4_11_2_rha_flow.py`.
- **Plan deviations:** D3's dose–depth table does not exist yet, so the planned `11_rdm.py` from D3 output was replaced by a bracket (screening model and published points). The planned `11_see_rate.py` figure-of-merit estimate was not done: no verified open source for the FOM constants was available within the search budget; the SEE work is done parametrically over the uncertainty range instead. Shielding follows the series baseline (2.5 mm) instead of X9 (2 mm); see EXTENSIONS_ch11.md.
- **Design-review findings (provisional numbers):**
  - D4-DR-92: D3 proposed X-4 COTS level 20 krad(Si) gives RDM 1.197 < 1.2 (ECSS MRDM) against the upper-bound dose 16.71 krad(Si); closes if D3's computed 3-y dose behind 2.5 mm is ≤ 10 krad(Si). Owners D3, D4.
  - D4-DR-93: PDM line overcurrent trips cannot detect SEL behind converters (0.040 A against 2.309 A headroom on the payload line). Owners unit designers, S6, D4.
  - D4-DR-94: `fdir.yaml` rule `obdh.reboot_count > 4 → spacecraft_emergency` counts lifetime reboots; P(emergency within 3 y) = 0.984 at one SEFI reboot per 100 days. Owners S7, O1, D4. Coordinate with Chapter 5 (HSIA problem on the same rule).
- House-style pass done.
