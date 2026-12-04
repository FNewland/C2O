# V2 Chapter 13 — numbers log

Script: `analysis/ch13_separation.py` (run 2026-12-03; Python 3, numpy, scipy, sgp4 2.27, PyYAML). Inputs from `sim/configs/eosat1/` unless stated. Every value below is printed by the script and matches the chapter text.

## Assumptions

- [ASSUMPTION A5] ejection 1.5 m/s.
- [ASSUMPTION] a pass is usable for LEOP-001 if at least 4 min remain after transmitter enable.
- Separation at `orbit.yaml t0_epoch` for the single-epoch case; 288 separation times every 5 min over one day for the sweep.
- [EXTENSION X8] first RF 45.0 min; [EXTENSION X9] receiver on at 30.5 min (nothing powered during the timer).
- Worst eclipse fraction 0.372 (O1 NUMBER_LOG).

## Values

| Key | Value | Unit | Inputs / note | Independent check |
|---|---|---|---|---|
| A.a | 6871.9 | km | Kepler from TLE mean motion |  |
| A.v | 7616 | m/s | circular speed sqrt(mu/a) |  |
| A.T | 94.49 | min | 2 pi / n |  |
| A.range[along,30min] | 4962 | m | two-body 4961 m (-1 m) | two-body integration (scipy rtol 1e-12), difference in note |
| A.range[radial,30min] | 4015 | m | two-body 4015 m (+0 m) | two-body integration (scipy rtol 1e-12), difference in note |
| A.range[cross,30min] | 1234 | m | two-body 1234 m (+0 m) | two-body integration (scipy rtol 1e-12), difference in note |
| A.range[along,45min] | 12558 | m | two-body 12554 m (-3 m) | two-body integration (scipy rtol 1e-12), difference in note |
| A.range[radial,45min] | 5387 | m | two-body 5389 m (+1 m) | two-body integration (scipy rtol 1e-12), difference in note |
| A.range[cross,45min] | 201 | m | two-body 201 m (+0 m) | two-body integration (scipy rtol 1e-12), difference in note |
| A.radial_recontact_cw | 0 | m | CW: x,y return to 0 at t = T for a radial impulse |  |
| A.radial_min_range_2body | 2.5 | m | two-body minimum near one period, at t = 94.49 min | second-order estimate 3 pi da = 2.5 m (A.radial_drift_per_orbit_est) |
| A.radial_max_along_excursion | 5414 | m | CW: |y|max = 4 dv/n at half period |  |
| A.radial_max_radial_excursion | 1353 | m | CW: |x|max = dv/n |  |
| A.radial_da_second_order | 0.27 | m | vis-viva: da/a = (dv/v)^2 for a radial dv |  |
| A.radial_drift_per_orbit_est | 2.5 | m | along-track drift per orbit 3 pi da |  |
| A.along_drift_per_orbit | 25.51 | km | 6 pi dv / n | two-body 25.53 km |
| A.along_drift_per_orbit_2body | 25.53 | km | two-body after one CW period |  |
| A.dT_per_m_s | 2.23 | s per m/s | dT = 3 T dv / v | Kepler: dT/T = 3 dv/v; O1 2.2 s |
| P5.drift_2p4 | 40.82 | km | 6 pi dv/n, 2.4 m/s | linear scaling from 1.5 m/s case |
| P5.dT_2p4 | 5.36 | s | 3 T dv / v | linear scaling from 1.5 m/s case |
| P5.range45_2p4 | 20092 | m | CW range at 45 min | linear scaling from 1.5 m/s case |
| P5.range30_1p2 | 3970 | m | CW range at 30 min, 1.2 m/s | linear scaling from 1.5 m/s case |
| P1.radial0p5_max_along | 1805 | m | 4 dv/n | two-body |
| P1.radial0p5_min_range_2body | 0.28 | m | two-body minimum near one period | two-body |
| B.along_err[1.5m/s,2h] | 27 | km | AOS time error 3.5 s (|y|/v) | secular 3 dv t (389 km at 24 h) bounds CW value |
| B.along_err[1.5m/s,6h] | 102.2 | km | AOS time error 13.4 s (|y|/v) | secular 3 dv t (389 km at 24 h) bounds CW value |
| B.along_err[1.5m/s,12h] | 198.1 | km | AOS time error 26.0 s (|y|/v) | secular 3 dv t (389 km at 24 h) bounds CW value |
| B.along_err[1.5m/s,24h] | 383.4 | km | AOS time error 50.3 s (|y|/v) | secular 3 dv t (389 km at 24 h) bounds CW value |
| P2.along_err[0.2m/s,24h] | 51.1 | km | time error 6.71 s | secular 3 dv t = 51.8 km |
| P2.along_err_secular_only | 51.8 | km | 3 dv t | secular 3 dv t = 51.8 km |
| B.point_err[2h,1000km] | 1.55 | deg | angle subtended by the along-track error at the given slant range | atan(error/range) |
| B.point_err[2h,2000km] | 0.77 | deg | angle subtended by the along-track error at the given slant range | atan(error/range) |
| B.point_err[6h,1000km] | 5.84 | deg | angle subtended by the along-track error at the given slant range | atan(error/range) |
| B.point_err[6h,2000km] | 2.93 | deg | angle subtended by the along-track error at the given slant range | atan(error/range) |
| B.point_err[24h,1000km] | 20.98 | deg | angle subtended by the along-track error at the given slant range | atan(error/range) |
| B.point_err[24h,2000km] | 10.85 | deg | angle subtended by the along-track error at the given slant range | atan(error/range) |
| B.hpbw[Iqaluit] | 1.06 | deg | 70 lambda/D, D = 9.0 m, lambda = 13.63 cm | 70 lambda/D rule of thumb |
| B.hpbw[Troll] | 1.31 | deg | 70 lambda/D, D = 7.3 m, lambda = 13.63 cm | 70 lambda/D rule of thumb |
| C.first_RF_now | 31.67 | min | H4b |  |
| C.first_RF_X8 | 45 | min | X8 |  |
| C.first_contact[LEOP,now] | 69.7 | min | Troll pass AOS 69.7 min LOS 78.2 min, max el 31.5 deg | passes cross-checked vs smo_common contact_windows (max AOS diff 12 s, 27 passes each) |
| C.first_contact[LEOP,X8] | 69.7 | min | Troll pass AOS 69.7 min LOS 78.2 min, max el 31.5 deg | passes cross-checked vs smo_common contact_windows (max AOS diff 12 s, 27 passes each) |
| C.first_contact[ALL5,now] | 69.7 | min | Troll pass AOS 69.7 min LOS 78.2 min, max el 31.5 deg | passes cross-checked vs smo_common contact_windows (max AOS diff 12 s, 27 passes each) |
| C.first_contact[ALL5,X8] | 69.7 | min | Troll pass AOS 69.7 min LOS 78.2 min, max el 31.5 deg | passes cross-checked vs smo_common contact_windows (max AOS diff 12 s, 27 passes each) |
| C.sweep[LEOP].median_now | 72.7 | min | first usable contact after separation, 288 separation times over a day | 288 separation times; X8 mean delay 13.4 min vs 13.33 min extra silence |
| C.sweep[LEOP].p90_now | 148.8 | min | 90th percentile | 288 separation times; X8 mean delay 13.4 min vs 13.33 min extra silence |
| C.sweep[LEOP].max_now | 272.3 | min | worst case | 288 separation times; X8 mean delay 13.4 min vs 13.33 min extra silence |
| C.sweep[LEOP].median_X8 | 85.8 | min |  | 288 separation times; X8 mean delay 13.4 min vs 13.33 min extra silence |
| C.sweep[LEOP].p90_X8 | 163.8 | min |  | 288 separation times; X8 mean delay 13.4 min vs 13.33 min extra silence |
| C.sweep[LEOP].max_X8 | 287.3 | min |  | 288 separation times; X8 mean delay 13.4 min vs 13.33 min extra silence |
| C.sweep[LEOP].mean_delay_X8 | 13.4 | min | mean extra wait for the X8 timer | 288 separation times; X8 mean delay 13.4 min vs 13.33 min extra silence |
| C.sweep[LEOP].frac_pass_lost_X8 | 14.9 | % | share of separation times where X8 moves first contact to a later pass (>15 min later) | 288 separation times; X8 mean delay 13.4 min vs 13.33 min extra silence |
| C.sweep[LEOP].frac_delayed_X8 | 19.4 | % | share of separation times where X8 delays first contact at all | 288 separation times; X8 mean delay 13.4 min vs 13.33 min extra silence |
| C.sweep[ALL5].median_now | 49.7 | min | first usable contact after separation, 288 separation times over a day | 288 separation times; X8 mean delay 13.4 min vs 13.33 min extra silence |
| C.sweep[ALL5].p90_now | 73.2 | min | 90th percentile | 288 separation times; X8 mean delay 13.4 min vs 13.33 min extra silence |
| C.sweep[ALL5].max_now | 112.2 | min | worst case | 288 separation times; X8 mean delay 13.4 min vs 13.33 min extra silence |
| C.sweep[ALL5].median_X8 | 62.9 | min |  | 288 separation times; X8 mean delay 13.4 min vs 13.33 min extra silence |
| C.sweep[ALL5].p90_X8 | 87.2 | min |  | 288 separation times; X8 mean delay 13.4 min vs 13.33 min extra silence |
| C.sweep[ALL5].max_X8 | 126 | min |  | 288 separation times; X8 mean delay 13.4 min vs 13.33 min extra silence |
| C.sweep[ALL5].mean_delay_X8 | 13.3 | min | mean extra wait for the X8 timer | 288 separation times; X8 mean delay 13.4 min vs 13.33 min extra silence |
| C.sweep[ALL5].frac_pass_lost_X8 | 26.4 | % | share of separation times where X8 moves first contact to a later pass (>15 min later) | 288 separation times; X8 mean delay 13.4 min vs 13.33 min extra silence |
| C.sweep[ALL5].frac_delayed_X8 | 40.6 | % | share of separation times where X8 delays first contact at all | 288 separation times; X8 mean delay 13.4 min vs 13.33 min extra silence |
| C.second_contact[LEOP].max | 6.12 | h | worst-case time from separation to the SECOND usable pass (first one missed) | same sweep |
| C.second_contact[LEOP].p90 | 4.94 | h | 90th percentile | same sweep |
| C.first_contact_worst[LEOP] | 4.54 | h | worst first usable pass |  |
| C.second_contact[ALL5].max | 2.87 | h | worst-case time from separation to the SECOND usable pass (first one missed) | same sweep |
| C.second_contact[ALL5].p90 | 1.96 | h | 90th percentile | same sweep |
| C.first_contact_worst[ALL5] | 1.87 | h | worst first usable pass |  |
| D.K | 291.2 | W/m^2 | H3a |  |
| D.P_tumble_stowed | 9.05 | W | H3c | Monte Carlo A/4 (baseline H3, appC C4) |
| D.P_load_beacon | 9.3 | W | H3d |  |
| D.balance_stowed | -0.25 | W | H3e | H3e |
| D.spin_axis_sun[pz] | 3.29 | W | orbit average, face pz toward the Sun |  |
| D.spin_axis_sun[mz] | 0 | W | orbit average, face mz toward the Sun |  |
| D.spin_axis_sun[px] | 10.97 | W | orbit average, face px toward the Sun |  |
| D.P_tumble_wings | 20.03 | W | body + wings, uniform tumble |  |
| D.balance_tumble_wings | 10.73 | W | beacon-mode load |  |
| D.E_wing_deploy | 0.96 | Wh | 2 wings x 2 A x 30 s x 28.8 V | hand: 2 wings x 2 A x 30 s x 28.8 V = 3456 J = 0.96 Wh |
| D.wing_payback_min | 5.4 | min | deployment energy / balance gain with wings out (tumbling) | 0.96 Wh / 10.98 W |
| P6.wing_first_gain_detumble | 13.2 | Wh | (balance with wings - balance stowed) x 4322 s detumble (aocs.yaml sweep) | (20.03 - 9.05) x 4322/3600 |
| A.half_period | 47.2 | min | cross-track range returns to zero at T/2 |  |
| D.E_tx_hold | 0.417 | Wh | one 300 s TX hold at 5 W |  |
| D.SoC_first_contact_batt_only | 83.9 | % | no Sun at all from separation to the first LEOP pass |  |
| D.SoC_first_contact_neutral | 89.8 | % | orbit-average balance H3e |  |
| D.SoC_UV | 45.8 | % | H3f basis |  |
| D.endurance_batt_only | 4.75 | h | H3f |  |
| F.SoC_req_first[LEOP] | 83.3 | % | battery-only (no Sun) to the worst-case FIRST usable pass, 4.03 h of load | hand: 45.8 + 9.3 x 4.03 = 83.3 % |
| F.SoC_req_second[LEOP] | 98 | % | battery-only (no Sun) to the worst-case SECOND usable pass, 5.61 h of load | hand: 45.8 + 9.3 x 5.61 = 98.0 % |
| F.SoC_req_first[ALL5] | 58.5 | % | battery-only (no Sun) to the worst-case FIRST usable pass, 1.36 h of load | hand: 45.8 + 9.3 x 4.03 = 83.3 % |
| F.SoC_req_second[ALL5] | 67.8 | % | battery-only (no Sun) to the worst-case SECOND usable pass, 2.36 h of load | hand: 45.8 + 9.3 x 5.61 = 98.0 % |
| F.cover_h_at_90 | 4.75 | h | same as H3f |  |
| E.doppler_slope[600km] | 709 | Hz/s | f v^2 /(c rho_min), overhead-ish pass | dimensional Hz/s; f v^2/(c rho) |
| E.df_at_TCA[600km] | 9.5 | kHz | two objects with TCA 13.4 s apart |  |
| E.doppler_slope[1500km] | 284 | Hz/s | f v^2 /(c rho_min), overhead-ish pass | dimensional Hz/s; f v^2/(c rho) |
| E.df_at_TCA[1500km] | 3.8 | kHz | two objects with TCA 13.4 s apart |  |
| E.dt_TCA_6h | 13.4 | s | 1.5 m/s along-track, 6 h after separation | 102.2 km / 7616 m/s |
| E.doppler_max | 55.9 | kHz | upper bound f v / c |  |
| C.check.sim_propagator | 12 | s | max AOS difference vs smo_common contact_windows (27 vs 27 passes in 12 h) |  |
