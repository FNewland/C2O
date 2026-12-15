# NUMBERS — Chapter 3 (V2)
Script(s): `analysis/ch03_env_levels.py`; run 2026-12-03 (Python 3.13, numpy, scipy, PyYAML); inputs read from `sim/configs/eosat1/` working tree. Labels follow the volume NUMBERS.md (C calculated, A assumed). Every value below is printed by the script; the chapter text quotes them.
Tool: tools/testlevels (c2o_testlevels, T5) used for PSD grms, protoflight envelope, Miles and exact SDOF responses, psd_envelope. Assumptions: 7075 yield 503 MPa (illustrative, as S1 H6.7); free gas volume 50 % of envelope (4.14 L); Cd 0.6, 20 degC isothermal venting; shaker stroke 25.4 mm p-p; second launcher MPE in problem 3.5 illustrative.
Independent checks: own log-log integration 5.568 / 6.784 grms vs tool and published 5.57 / 6.8; trapezoid 20 001 points reproduces 8.19 grms; envelope inside bounds max(7.87, 6.78) <= 8.19 <= quadrature sum 10.39; Miles vs exact SDOF integral (Table 3.3); Miles limiting case at 20 Hz (1.77 grms); rail stress reproduces S1 H6.7 (7.20 MPa, MoS 41); venting incompressible lift-off check 218 Pa vs compressible peak 4 547 Pa (explained: peak late in ascent); dimensional check g2/Hz x Hz = g2. Note: NUMBERS H6d location is 925 Hz exactly (break point); baseline 924 Hz is a grid artefact.

## Output of `ch03_results.json`

| Key | Value | Unit | Inputs / note |
|---|---|---|---|
| rv.grms_MPE | 5.57 | grms | tool; own log-log 5.568; published 5.57 |
| rv.grms_MPE_plus3dB | 7.87 | grms | x sqrt(2) check 7.874 |
| rv.grms_GEVS_WM | 6.78 | grms | own 6.784; GEVS prints 6.8 |
| rv.grms_PF_envelope | 8.19 | grms | series baseline 8.19 (S1 E-03) |
| rv.wm_governs_band | [59.9, 667.3] | Hz | band where workmanship sets the envelope |
| rv.grms_quadrature_bound | 10.39 | grms | envelope must lie below this |
| rv.WM_minus_PF_min_dB | -4.43 | dB | at 925 Hz |
| rv.WM_minus_PF_min_freq | 925 | Hz |  |
| rv.WM_minus_PF_max_dB | 1.25 | dB | at 80 Hz |
| rv.WM_covers_PF_band | [60.0, 666.5] | Hz | only band where workmanship alone covers MPE + 3 dB (elsewhere it falls short) |
| rv.WM_at_925 | 0.0216 | g2/Hz | -3 dB/oct roll-off from 0.04 at 500 Hz |
| rv.PF_env_breakpoints | [[20.0, 0.02], [50.0, 0.03], [59.9, 0.03], [80.0, 0.04], [500.0, 0.04], [667.3, 0.03], [700.0, 0.03], [800.0, 0.06], [925.0, 0.06], [2000.0, 0.01288]] | Hz, g2/Hz |  |
| rv.vrms_MPE | 40.0 | mm/s |  |
| rv.xrms_MPE | 0.172 | mm |  |
| rv.vrms_PF_env | 59.2 | mm/s |  |
| rv.xrms_PF_env | 0.245 | mm |  |
| rv.check_PF_env_trapz | 8.19 | grms | trapezoid, 20 001 log points |
| sdof.miles[panel 150 Hz, MPE] | 5.94 | grms | exact SDOF integral 5.94; 3-sigma 17.8 g |
| sdof.miles[mode 924 Hz, MPE] | 20.87 | grms | exact SDOF integral 19.71; 3-sigma 62.6 g |
| sdof.miles[mode 924 Hz, PF env] | 29.51 | grms | exact SDOF integral 28.01; 3-sigma 88.5 g |
| sdof.miles[imager 300 Hz, PF env] | 13.73 | grms | exact SDOF integral 13.74; 3-sigma 41.2 g |
| sdof.miles[stowed wing 47.6 Hz, PF env] | 4.68 | grms | exact SDOF integral 4.61; 3-sigma 14.1 g |
| sdof.check_limit_fn_to_0 | 1.77 | grms | Miles at 20 Hz: small, quasi-static limit |
| rv.MPE_segments | [[20, 50, 1.33, 0.443, 0.381], [50, 700, 0.0, 0.0, 9.75], [700, 800, 15.63, 5.191, 2.181], [800, 925, 0.0, 0.0, 3.75], [925, 2000, -6.01, -1.995, 14.939]] | (f1, f2, dB/oct, m, g2) | sum 31.001 g2 |
| prob.notch6dB_924_response | 14.79 | grms | Miles scales with sqrt(ASD) |
| prob.notch6dB_input_level | 0.0151 | g2/Hz | 0.06 g2/Hz less 6 dB |
| prob.notch_vs_MPE_at_924 | -2.99 | dB | notched input relative to MPE |
| prob.flat_0.04_20_2000 | 8.9 | grms | sqrt(0.04 x 1980) |
| prob.flat_tool_check | 8.9 | grms |  |
| prob.two_launcher_envelope | 5.85 | grms | envelope of RPUG MPE and an illustrative second MPE (5.39 grms) |
| qs.axial_force | 1214 | N | 12.378 kg x 10 g |
| qs.lateral_force | 2064 | N | 12.378 kg x 17 g |
| qs.rail_end_stress | 7.18 | MPa | four 6.5 x 6.5 mm rail ends; S1 H6.7 7.20 MPa |
| qs.rail_end_MoS_yield | 41.0 | - | [ASSUMPTION sy = 503 MPa, 7075 typical]; yield design factor 1.65 (S1 H6.2); agrees with S1 H6.7 MoS_y = 41 |
| qs.rail_end_ratio_unfactored | 69.0 | - | allowable/applied - 1 without factors |
| qs.lateral_over_clamp_min | 1.44 | - | lateral limit load / EXOpod 6U clamp force at minimum rail size (1431 N) |
| qs.lateral_over_clamp_max | 0.47 | - | at maximum rail size (4365 N) |
| prob.axial_per_rail | 303 | N |  |
| sine.disp_peak_1.5g_5Hz | 14.9 | mm | x = a/(2 pi f)^2 |
| sine.disp_peak_1.5g_10Hz | 3.73 | mm | x = a/(2 pi f)^2 |
| sine.disp_peak_1.5g_100Hz | 0.04 | mm | x = a/(2 pi f)^2 |
| sine.crossover_1.4g_12.7mm | 5.23 | Hz | stroke 25.4 mm p-p [ASSUMPTION typical shaker] |
| sine.crossover_1.5g_12.7mm | 5.42 | Hz |  |
| ac.p_rms_OASPL | 185 | Pa | 139.3 dB re 20 uPa |
| ac.force_on_X_face | 15.3 | N rms | 366 x 226 mm face, in-phase bound |
| sh.slope_LV | 9.17 | dB/oct | 100-1000 Hz |
| sh.slope_sep | 9.23 | dB/oct | 100-1950 Hz |
| sh.sep_over_LV_at_1950 | 9.1 | dB |  |
| sh.PV_LV_knee | 1.56 | m/s | pseudo-velocity = SRS g0/(2 pi f) |
| sh.PV_sep_knee | 2.28 | m/s | pseudo-velocity = SRS g0/(2 pi f) |
| vent.V_envelope | 8.27 | L |  |
| vent.V_free | 4.14 | L | [ASSUMPTION 50 %] |
| vent.dpmax[A=1.0 mm2, 2.8 kPa/s] | 42591 | Pa | V/A = 4136 m |
| vent.dpmax[A=1.0 mm2, 4.5 kPa/s] | 57868 | Pa | V/A = 4136 m |
| vent.dpmax[A=5.0 mm2, 2.8 kPa/s] | 9100 | Pa | V/A = 827 m |
| vent.dpmax[A=5.0 mm2, 4.5 kPa/s] | 14627 | Pa | V/A = 827 m |
| vent.dpmax[A=10.0 mm2, 2.8 kPa/s] | 4547 | Pa | V/A = 414 m |
| vent.dpmax[A=10.0 mm2, 4.5 kPa/s] | 7310 | Pa | V/A = 414 m |
| vent.dpmax[A=50.0 mm2, 2.8 kPa/s] | 905 | Pa | V/A = 83 m |
| vent.dpmax[A=50.0 mm2, 4.5 kPa/s] | 1456 | Pa | V/A = 83 m |
| vent.check_incompressible_t0_10mm2 | 218 | Pa | rho/2 (V /dp/dt/ /(p Cd A))^2 at 1 atm |
| vent.sealed_bound | 101325 | Pa | a sealed volume ends with 1 atm across its walls |
