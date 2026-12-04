# CHANGES — Chapter 3 drafting pass (2026-12-01)

- Wrote `chapters/03_solar_cells.md` (≈5500 words): absorption, junction, diode equation, single-diode model and
  Lambert-W solution, WE3.1 fit of the 3G30-Adv cell, fill factor and SoA table reading, sensitivities, reverse bias,
  current matching from the AM0 table, temperature theory and WE3.2, qualification and calibration, datasheet reading;
  7 problems with answers.
- Script `analysis/ch03_cell.py`. pvlib is not installed in this environment, so the independent check of the solver is
  Newton iteration against the explicit Lambert-W form (agreement 2.5e-15 A); pvlib remains the tool benchmark (TOOLS.md).
- Figures fig_s3_03_1..4.
- **Notes for the editor (cross-chapter consistency):**
  - The four-point single-diode fit is sensitive to the assumed shunt: with the 500 Ω used by `ch05_cell_model.py` and
    `ch09_cell_model.py` the fitted ideality is 0.59 per junction (unphysical); Chapter 3 uses 1e5 Ω cm² (3.3 kΩ,
    n = 0.85 per junction). MPP-region results of Ch. 5/9 are unaffected; temperature translation via I0 is.
  - EXT-S3-09 dVoc/dT is −6.0 mV/K in ch05 and −6.2 mV/K in ch09; Ch. 3 uses −6.0 and reports the ideal-physics
    estimate −4.93 mV/K. Reconcile when merging EOSAT1_EXTENSIONS.md.
  - SoA2026 Table 3-1 entries for 3G28C and ITJ list Pmp > 1350 W/m² (irradiance in the power column), Z4J implies
    1301 W/m² reference irradiance, TASC mixes per-cell and per-area figures: noted in §3.2.4.
