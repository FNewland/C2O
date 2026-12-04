| Method | Benchmark | Reference | Computed | Difference | Script |
|---|---|---|---|---|---|
| Log–log PSD integration | GEVS Table 2.4-4 workmanship, published 6.8 g rms (published value rounded to 0.1 g) | 6.8 g rms | 6.78924 g rms | -0.158 % | `00_baseline_check.py` |
| Log–log PSD integration | GEVS Table 2.4-3 qualification, published 14.1 g rms | 14.1 g rms | 14.1246 g rms | +0.175 % | `00_baseline_check.py` |
| Log–log PSD integration | GEVS Table 2.4-3 acceptance, published 10.0 g rms | 10 g rms | 9.98763 g rms | -0.124 % | `00_baseline_check.py` |
| Log–log PSD integration | SpaceX RPUG v11 Table 4-6 MPE, published 5.57 g rms | 5.57 g rms | 5.56782 g rms | -0.039 % | `00_baseline_check.py` |
| Log–log PSD integration | Same MPE, numerical trapezoid on 200 001 log points (second method) | 5.56782 g rms | 5.56782 g rms | -0.000 % | `chApp_C_derivation_checks.py` |
| Margin of +3 dB | GEVS 2.4-3 qualification / acceptance ratio = √2 | 1.41421 — | 1.41421 — | -0.000 % | `00_baseline_check.py` |
| Plate frequency, closed form | SSSS plate (NASA SP-160 form) vs FD eigen-solve, Richardson | 47.5726 Hz | 47.5725 Hz | -0.000 % | `00_baseline_check.py` |
| Plate frequency, Rayleigh–Ritz | SSSS closed form vs Legendre Ritz | 47.5726 Hz | 47.5726 Hz | -0.000 % | `ch06_plates.py` |
| Plate with point support | SSSS + centre point: Ritz vs FD Richardson | 86.3784 Hz | 86.3791 Hz | +0.001 % | `ch06_plates.py` |
| CalculiX S8R shell, modal | SSSS plate closed form, 1664 elements (CalculiX 2.21, Gmsh 4.15.2) | 47.5726 Hz | 47.451 Hz | -0.256 % | `ch10_fe_benchmarks.py` |
| CalculiX S4 shell, modal | SSSS plate closed form, 1664 elements | 47.5726 Hz | 47.5694 Hz | -0.007 % | `ch10_fe_benchmarks.py` |
| CalculiX B32, static | Cantilever tip deflection, closed form | 0.0341896 m | 0.0330646 m | -3.291 % | `ch10_fe_benchmarks.py` |
| CalculiX B32, modal | Cantilever first frequency, closed form | 12.183 Hz | 12.4572 Hz | +2.250 % | `ch10_fe_benchmarks.py` |
| CalculiX S8R, static | Cantilever tip deflection, closed form | 0.0341896 m | 0.0337644 m | -1.244 % | `ch10_fe_benchmarks.py` |
| CalculiX S8R, modal | Cantilever first frequency, closed form | 12.183 Hz | 12.285 Hz | +0.837 % | `ch10_fe_benchmarks.py` |
| Clamped plate bending (FD) | Clamped square, edge moment β: 41 vs 81 nodes vs Richardson (bounded by clamped strip 1/12) | 0.0513312 — | 0.0512937 — | -0.073 % | `ch12_tank.py` |
| ECSS factor chain | ECSS-E-ST-32-10 Tables 4-1–4-3: 1.25 × 1.0 × 1.2 × 1.1 | 1.65 — | 1.65 — | +0.000 % | `00_baseline_check.py` |
| ECSS factor chain | Same, ultimate 1.25 × 1.0 × 1.2 × 1.25 | 1.875 — | 1.875 — | +0.000 % | `00_baseline_check.py` |
| ECSS factor chain | Correlated, KM 1.0: 1.375 / 1.5625 | 1.5625 — | 1.5625 — | +0.000 % | `00_baseline_check.py` |
| Margin recomputation (K_M 1.2 → 1.0) | Rail-end margin: Ch. 4 direct vs Ch. 14 rescaling | 42.9674 — | 42.9674 — | +0.000 % | `ch14_final_margins.py` |
| Miles' equation | Exact SDOF integral over the EOSAT-1 envelope (WE 9.1) | 13.7408 g rms | 13.7294 g rms | -0.083 % | `00_baseline_check.py` |
| SDOF integral | Closed form π f_n (1 + 4ζ²)/(4ζ) vs quadrature | 4759.51 Hz | 4759.51 Hz | +0.000 % | `chApp_C_derivation_checks.py` |
| Effective mass | 2-DOF: Σ m_eff = total mass | 11.1 kg | 11.1 kg | +0.000 % | `chApp_C_derivation_checks.py` |
| Effective mass | EOSAT-1 X model: Σ m_eff + support mass = 12.40 kg | 12.4 kg | 12.4 kg | +0.000 % | `ch08_dynamics.py` |
| Deployed-wing model | Rigid-wing limit vs closed form | 1.4256 Hz | 1.4256 Hz | +0.000 % | `ch08_dynamics.py` |
| Rayleigh quotient | Cantilever + tip mass, static shape vs 200-element eigen-solve (upper bound) | 128.599 Hz | 128.925 Hz | +0.254 % | `chApp_C_derivation_checks.py` |
| Stick model (Ch. 14) | Rigid rail ends reproduce Ch. 8 WE 8.1 first mode | 122.457 Hz | 122.457 Hz | -0.000 % | `ch14_correlation.py` |
| Model updating | Recovered k_im scale vs synthetic truth 0.80 (k_θ unidentified (0.161 vs 0.40)) | 0.8 — | 0.803272 — | +0.409 % | `ch14_correlation.py` |
| SRS by SDOF integration | Half-sine pulse, undamped SRS at 100 Hz vs residual closed form | 39.6274 g | 39.627 g | -0.001 % | `ch09_srs.py` |
