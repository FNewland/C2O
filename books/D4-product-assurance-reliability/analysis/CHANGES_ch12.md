# D4 — Changes, Chapter 12 drafting pass (2026-12-01)

- Wrote `chapters/12_materials_processes.md` (Chapter 12, Materials, mechanical parts and processes), about 5 600 words: §12.1–12.6; worked example screening 15 payload-compartment materials with real GSFC database records against CDS and ECSS limits, condensable inventory, decontamination requirements; 2 figures, 1 table, 8 problems with answers.
- Script: `analysis/ch12_materials.py`; data `analysis/data/ch12_eosat1_dml.yaml` (record IDs kept) and `analysis/data/ch12_galvanic_subset.json`. Figures: `fig_d4_12_1_outgassing.py`, `fig_d4_12_2_galvanic.py`.
- Plan deviations: the galvanic figure uses ECSS-Q-ST-70C Rev.2 Table 5-1 (a subset of 8 metal families) as its verified source, which resolves the "data source to be verified" note in PLAN.md. The planned `12_dml_check.py` is `ch12_materials.py`. A contamination deposit prediction was deliberately not made, because ECSS-Q-ST-70-02C cl. 5.1d forbids using screening data for predictions; the chapter ranks the condensable inventory instead.
- **Design-review finding D4-DR-95 (provisional):** the radiator white (nearest record GSFC32464, RML 4.09 %) and baffle black (GSFC33016, RML 1.32 %) named in `tcs.yaml` fail both CDS and ECSS mass-loss screens; options in §12.6.2. Owners S2, P1, D4.
- House-style pass done.
