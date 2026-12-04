# D4 — Changes, Chapter 9 drafting pass (2026-12-01)

- Wrote `chapters/09_eee_parts.md` (Chapter 9, EEE parts: selection, grades and COTS), about 6 200 words: outcomes and sections as PLAN.md §9.1–9.7, worked example (PDM DCL check), 2 figures, 2 tables, summary, 8 problems with answers.
- Scripts: `analysis/ch09_parts.py` (part level/risk class, DCL policy check, Arrhenius activation energy implied by the EEE-INST-002 PEM burn-in table with least-squares second method, PDM lot common-cause comparison, ECSS pure-tin power-function check). Data: `analysis/data/ch09_pdm_dcl.yaml`. Figures: `figures/scripts/fig_d4_09_1_part_levels.py`, `fig_d4_09_2_cots_flow.py` (style module `style_ch09_12.py`) → `figures/out/*.png` at 200 dpi.
- Numbers in `analysis/NUMBERS_ch09.md`; new sources in `analysis/SOURCES_ch09.md` (TI product pages, GR712RC page); extensions note in `analysis/EXTENSIONS_ch09.md`.
- Plan deviations: the planned `09_dcl_check.py` is `ch09_parts.py` (naming per drafting instruction). MSFC grades kept as a subsection. Problem 9.5 (cost of Level 2 vs 3) became a screening-effort comparison because no open cost data were verified.
- Findings: none raised to design-review level; the DCL check result (18 of 90 parts below the X5 Level 2 policy; one unselected part) is presented as a parts-control-board action list.
- House-style pass done (reversal frames, announced counts, stock words, dashes).
