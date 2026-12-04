# V1 Chapter 1 — changes log

## 2026-12-01 — first draft (pass 1)

- Wrote `chapters/01_ait_life_cycle.md` (about 6 450 words): sections 1.1–1.5 per PLAN.md, worked example 1.1 (EOSAT-1 inventory and mass roll-up), Tables 1.1–1.3, Figures 1.1–1.3, summary, 8 problems with numerical answers.
- Script `analysis/ch01_equipment_inventory.py`; numbers in `NUMBERS_ch01.md`. Figures `figures/scripts/fig_v1_01_{1_vmodel,2_eosat1_units,3_reviews}.py` → `figures/out/` (200 dpi, Montserrat, series style via `c2o_core.plotting`).
- **Design-review finding V1-DR-01 (provisional): unallocated dry mass.** 11.23 kg identified against 12.0 kg dry; 0.77 kg (6.4 %) unallocated; AOCS node leaves 0.16 kg after four wheels; transponder and OBC nodes read as single units although O1 describes cold-redundant pairs. Options in §1.4.2.
- **Deviation from PLAN.md.** The plan's worked example quoted the 0.71 kg / 11.29 kg roll-up of NUMBERS H6.3 (which adds a 0.056 kg catbed estimate). The chapter uses the series-baseline figures 11.23 kg / 0.77 kg and explains the 0.06 kg difference; PLAN and NUMBERS H6.3 should be aligned by the editor.
- **Deviation from PLAN.md, outcome 4.** No published small-mission AIT schedule share could be verified (the KLESH-2019 full text did not download and the search budget was exhausted). The chapter estimates the environmental share from the EOSAT-1 schedule of Ch. 4 (22 of 85 working days, 26 %) and argues the LEOP risk transfer from EOSAT-1 cases. KLESH-2019 remains in a problem only.
- Figure 1.3 is drawn on the Ch. 4 schedule (days from `ch04_ait_schedule.py`) instead of a static table.
- New extension V1-X17 (heritage categories for units not in V1-X01) in `EXTENSIONS_ch01.md`.
- Nothing outside the named files was changed. No git commit.
