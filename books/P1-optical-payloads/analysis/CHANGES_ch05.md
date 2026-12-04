# P1 Ch. 5 — Changes

## 2026-12-01 — Pass 1: chapter drafted

- Wrote `chapters/05_detectors.md` (about 7 500 words): silicon absorption and QE limits; FI/BI; CCD (CTE),
  CMOS, linear/multi-line/area formats, TDI; EMVA 1288 linear model and photon-transfer method; dark current
  vs temperature and the cooler; displacement damage, hot pixels, CTE loss; readout and ADC; detector
  requirement set (Table 5.5, DET-01 to DET-10). Worked examples 5.1–5.4; 8 problems with answers.
- Script `analysis/ch05_detector.py` (blocks D1–D9), output `.out`/`.json`; results in `NUMBERS_ch05.md`.
  The script asserts that its SNR and signals equal `00_baseline_check.json` H3.
- Figures: `fig_P1_05_1_si_qe`, `fig_P1_05_2_ccd_cmos`, `fig_P1_05_3_ptc`, `fig_P1_05_4_snr_regimes`,
  `fig_P1_05_5_dark_vs_T` (200 dpi, Montserrat from `design/docs/assets/fonts`, falls back to DejaVu Sans).
- New sources (in `SOURCES_ch05.md`): PVEDU-SI (silicon absorption, Green & Keevers data), EMBERGER2024
  (proton damage rate, arXiv:2406.19942). Both fetched and confirmed 2026-12-01.
- Interface values taken from D3 (`books/D3-space-environment/analysis/NUMBERS_ch08.md` 8-17, 8-19): 10 MeV-eq
  fluence 4.63 × 10⁹ cm⁻² and DDD 4.45 × 10⁷ MeV/g (3 yr, 2.5 mm Al).
- Doubling temperature 7 K adopted as an ASSUMPTION (checked against the generation law: 6.71 K at 258 K,
  8.11 K at 285 K); Chapter 12 uses the same value.

### Plan deviations

- §5.4.2 discusses thermoelectric and Stirling coolers; the configuration classifies the EOSAT-1 cooler as
  Stirling-class (`tcs.yaml`), so the chapter follows it. The 15 W allocation question is left to Ch. 12
  (finding P1-DR-12a) to avoid a duplicate finding; Ch. 5 computes the input power the configured law needs
  per setpoint (11.14 W at −15 °C) and cross-refers.
- Problem 6 (hot-pixel rate from NIEL) replaced by the mean dark-current growth (no verified open hot-pixel
  model was available); hot pixels are treated qualitatively. A problem 8 (doubling temperature) was added.
- Worked example 5.4 uses an open current-related damage rate (EMBERGER2024) and a 1 MeV neutron NIEL taken as an
  ASSUMPTION (2.04 × 10⁻³ MeV cm²/g), because the Srour universal damage factor could not be verified openly.

### Design-review findings (provisional IDs)

- **P1-DR-05a** — Detector technology and the long serial register. A single-port 8192-pixel CCD register needs
  CTI ≤ 1.23 × 10⁻⁶ for < 1 % charge loss; CTI 10⁻⁵ (plausible after displacement damage, to be tested) loses
  7.9 %. Options: four-port CCD with charge injection and proton test; CMOS multi-line (recommended unless a
  qualified CCD with published EOL CTI is found); extra shielding. Linked to open question Q4.

### Cross-volume notes for the editor

- D3 §8.3.1 calls the EOSAT-1 FPA cooler "thermoelectric"; `tcs.yaml` (2026-08b) reclassified it as a
  Stirling-class machine at 23 % of Carnot. P1 follows the configuration.

No files outside `books/P1-optical-payloads/` were changed; no git commit. Housekeeping note: a shared scratch
directory (`/tmp/figgen`) used by another agent caused six stray `fig_S2_*.py` files to be generated in
`figures/scripts/` during this pass; they were deleted at once and no other volume's files were touched.
