# S3 — Changes, Chapter 6

## 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/06_lithium_ion_cells.md` (≈6 100 words): sections 6.1–6.5, WE6.1 (ECM from NASA PCoE B0005 and
  transfer to the GomSpace cell), WE6.2 (linear vs datasheet-anchored OCV), WE6.3 (cycle-life screen), 8 problems.
- Downloaded the NASA PCoE Battery Data Set zip (cited as PCoE-battery) outside the repository; `ch06_cell_fit.py`
  reads B0005.mat by path (`--b0005`). No data copied into the repository.
- Scripts: `ch06_cell_fit.py`, `ch06_ocv_compare.py`, `ch06_cycle_life.py`, `ch06_problems.py`; `NUMBERS_ch06.md`.
- Figures: fig_s3_06_1_cell (schematic), fig_s3_06_3_ocv, fig_s3_06_2_ecm, fig_s3_06_4_cycle_life.
- Results that differ from the plan's expectations, reported honestly in the text: the borrowed B0005 OCV curve fails
  the GomSpace capacity check (98.7–99.3 % vs 88.6 %); the datasheet-anchored OCV curve fails the 87 Wh window check
  (69.4–71.0 Wh), extending finding F3; cycle-life ratio falls to 0.83 with the 87 Wh window plus 20 % fade (F9).
- Plan deviation: WE6.1's planned "discharge capacities to the two cut-offs within 3 %" check could not be met by any
  transferred curve; the chapter shows the failure and builds the EOSAT-1 curve from the datasheet instead. Temperature
  sensitivity of cycle life (10/25/35 °C Sandia sets) not computed: the Sandia data were not downloaded in this pass;
  discussed qualitatively.
- ECSS-E-HB-20-02 is cited only for its existence and scope (SOURCES records a listing check only).
- No new references.
