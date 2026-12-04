# S8 Chapter 1 — Changes

## 2026-12-01 — Pass 1: first draft

- Wrote `chapters/01_spacecraft_radio.md` (about 6 500 words): sections 1.1–1.4 as PLAN.md, plus 1.3.4 (design-review finding) and 1.5 (verification); Worked Example 1.1 (16-line RF requirement set with T/A/R/I methods); single-point-of-failure screen (Table 1.2); 8 problems with answers.
- Script `analysis/ch01_requirements_table.py` (plan name `01_requirements_table.py` renamed to the chNN_ form); numbers in `NUMBERS_ch01.md`.
- Figures: `fig_s8_01_1_rf_chain.py` (values read from ttc.yaml/eps.yaml), `fig_s8_01_2_rvm.py`.
- Proposed extension E-ch01-1 (RF margin policy) in `EXTENSIONS_ch01.md`.
- Findings (provisional IDs, chapter range 1x; the last agent renumbers):
  - **S8-DR-11** Deployable S-band patches (manual: burn-wire release gating HIGH) versus body-mounted practice; options keep / burn wire releases UHF dipole with commissioning gate for HIGH / remove gate. Book follows option 2 in antenna chapters (plan Q1).
- Cross-references recorded, not owned: CDS 45-minute rule (V1/V2, O1 Ch 2/14); 5.0 W PA level (Ch 7, Q7).
- Plan deviation: none in content; chapter is 6 500 words against 5 500 planned.
