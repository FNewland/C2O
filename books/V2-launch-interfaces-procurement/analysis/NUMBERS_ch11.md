# V2 Chapter 11 numbers (verification for launch)

Run 2026-12-03, Python 3 with numpy, scipy, PyYAML; inputs read from `sim/configs/eosat1/` at the working-tree state of 2026-12-01. Labels: C calculated, A assumed, X extension. Every value below is printed by the script named; the chapter text quotes these values only.

## Inputs and assumptions
- [SXRPUG] Table 4-6 MPE breakpoints (20 0.01, 50 0.015, 700 0.015, 800 0.03, 925 0.03, 2000 0.00644 g2/Hz); GEVS workmanship (20 0.01, 80 0.04, 500 0.04, 2000 0.01); Tables 6-1/6-2; App. G mass tolerances +-15 % / +-1 %.
- `prop.yaml` masses (12.40 kg wet); [CDS14] 12.00 kg; [EXONOVA] 16.0 kg, CG guideline +-45/+-20/+-70 mm.
- A12: three load cells at 120 deg on r = 0.20 m, sigma_F = 0.05 N.

## Independent checks
- grms closed form vs `tools/testlevels` (5.568, 6.784 grms) and exact envelope 8.189 grms vs 20 001-point trapezoid 8.19 grms; published 5.57 (RPUG) and 6.8 (GEVS). Envelope 8.19 grms equals the series-baseline protoflight level.
- Worst margin -4.43 dB at 925 Hz (the baseline script now reports the same corner).
- CG sigma closed form 0.101 mm vs Monte Carlo 0.10 mm (200 000 draws).
- Mass by hand: 12.40 x 0.99 = 12.276; 16.0 - 12.524 = 3.476; 0.40/12.40 = 3.2 %.
- VCD counts computed from the same REQS list that prints Table 11.2.

## Values
| Key | Value | Unit | Script | Note / check |
|---|---|---|---|---|
| `grms_MPE` | 5.57 | grms | `ch11_vcd.py` | testlevels: 5.568 |
| `grms_GEVS` | 6.78 | grms | `ch11_vcd.py` | testlevels: 6.784 |
| `grms_MPE+3dB` | 7.87 | grms | `ch11_vcd.py` | Table 6-1 protoflight / Table 6-2 qualification |
| `GEVS_over_MPE_min_dB` | -1.42 | dB | `ch11_vcd.py` | at 925 Hz |
| `GEVS_below_MPE_bands` | [[777, 1285]] | Hz | `ch11_vcd.py` | bands where GEVS is below the level |
| `GEVS_over_MPE+3dB_min_dB` | -4.43 | dB | `ch11_vcd.py` | at 925 Hz |
| `GEVS_below_MPE+3dB_bands` | [[20, 60], [667, 2000]] | Hz | `ch11_vcd.py` | bands where GEVS is below the level |
| `grms_envelope_GEVS_MPE` | 6.94 | grms | `ch11_vcd.py` | trapezoid, 20 001 points; testlevels exact envelope 6.938 |
| `grms_envelope_GEVS_MPE+3dB` | 8.19 | grms | `ch11_vcd.py` | trapezoid, 20 001 points; testlevels exact envelope 8.189 |
| `PF_random_duration_total` | 3 | min | `ch11_vcd.py` | 1 min per axis x 3 axes (Tables 6-1, 6-2) |
| `m_wet` | 12.378 | kg | `ch11_vcd.py` | H1a |
| `mass_tol_final` | 0.124 | kg | `ch11_vcd.py` | +-1 % (flyaway >= 10 kg) |
| `mass_tol_kickoff` | 1.86 | kg | `ch11_vcd.py` | +-15 % CBE |
| `m_wet_low_1pct` | 12.254 | kg | `ch11_vcd.py` | still above CDS 12.00 kg |
| `CDS_excess_at_low_bound` | 0.254 | kg | `ch11_vcd.py` |  |
| `EXONOVA_margin_at_high_bound` | 3.498 | kg | `ch11_vcd.py` |  |
| `CDS_needed_meas_error` | 3.1 | % | `ch11_vcd.py` | error that would hide the exceedance |
| `weigh_W` | 121.4 | N | `ch11_vcd.py` |  |
| `sigma_cg_x_cells` | 0.101 | mm | `ch11_vcd.py` | r sqrt(1.5) sigma_F / W, CG at centre |
| `sigma_cg_y_cells` | 0.101 | mm | `ch11_vcd.py` |  |
| `sigma_cg_x_MC` | 0.1 | mm | `ch11_vcd.py` | 200 000 draws |
| `P5_sigma_cells` | 0.151 | mm | `ch11_vcd.py` | r = 0.15 m, sigma_F = 0.1 N |
| `P5_rss_with_2mm` | 2.01 | mm | `ch11_vcd.py` |  |
| `P1a_margin_16kg` | 3.62 | kg | `ch11_vcd.py` |  |
| `cg_guideline_y` | 20.0 | mm | `ch11_vcd.py` | EXONOVA Table 2, 6U/6UXL Y |
| `leak_test_band` | [24.86, 26.1] | bar | `ch11_vcd.py` | MEOP +5/-0 %; former tank, problem 11.1(c) only |
| `vcd_n` | 20 | requirements | `ch11_vcd.py` |  |
| `vcd_methods` | {'T': 13, 'I': 4, 'A': 5, 'R': 1} | - | `ch11_vcd.py` | ECSS-E-ST-10-02: T test, A analysis, R review of design, I inspection |
| `vcd_status` | {'C': 16, 'W': 1, 'O': 3} | - | `ch11_vcd.py` | C closed, O open, W waiver |
| `vcd_closed_pct` | 80.0 | % | `ch11_vcd.py` |  |
