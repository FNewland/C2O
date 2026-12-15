# V2 — Numbers log

Every computed or assumed number in V2. The headline table below comes from `analysis/00_baseline_check.py` (first run 2026-12-01, rerun by the reviewer 2026-12-03 with identical results apart from the H6d frequency; Python 3,
numpy 2.5.3, scipy 1.18.1, PyYAML 6.0.3; machine output in `analysis/baseline_results.json`). Inputs are read from
`sim/configs/eosat1/` at the working-tree state of 2026-12-01 (O1 `NUMBER_LOG.md` baseline commit 2373ae0).
Labels: **C** calculated, **E** estimated (basis given), **A** assumed (`[ASSUMPTION]`), **X** proposed extension
(see `EOSAT1_EXTENSIONS.md`).

## Assumptions used by the baseline script

| ID | Assumption | Value | Basis / what would replace it |
|---|---|---|---|
| A2 | Tank loaded and pressurised at | 20 °C | Clean-room fuelling temperature; replace with the fuelling procedure value. |
| A3 | Volumetric thermal expansion of LMP-103S | 6 × 10⁻⁴ K⁻¹ | Typical of aqueous ammonium-salt/methanol blends; replace with propellant datasheet value. |
| A5 | Dispenser ejection velocity | 1.5 m/s | Inside the EXOpod Nova band of about 1.2–2.4 m/s [EXONOVA Fig. 15]; replace with the mission ICD value. |
| X3 | Maximum predicted tank temperature, pad to separation | 50 °C | Proposed extension (S2 to confirm). |

## Headline numbers

| # | Quantity | Value | Unit | Label | Inputs (config path = value) | Independent check |
|---|---|---|---|---|---|---|
| H1a | Launch (wet) mass | 12.378 | kg | C | `subsystems/prop.yaml` sc_dry_mass_kg = 12.0, propellant_mass_kg = 0.378 (iodine, since 4 December 2026) | O1 NUMBER_LOG lists 12.4 kg, before the iodine thruster. |
| H1b | Margin to CDS Rev 14.1 6U limit (12.00 kg) | −0.378 (−3.2 %) | kg | C | H1a; [CDS14] Table 1 | 12.378/6 = 2.063 kg/U against the 2.00 kg/U the table implies: over by the same 3.2 %. |
| H1c | Margin to EXOpod Nova 6U (14.0 kg) / 6UXL (16.0 kg) | +1.622 (+11.6 %) / +3.622 (+22.6 %) | kg | C | H1a; [EXONOVA] Table 1 | Hand subtraction. |
| H1d | Margin to J-SSOD W6U at 366.0 mm (10.8 kg) / at 340.5 mm (10.2 kg) | −1.578 (−14.6 %) / −2.178 (−21.4 %) | kg | C | H1a; [JSSOD-ICD] JX-ESPC-101133 Rev E clause 2.1.5(1). Corrected 2026-12-15: 6.8 kg, used until then, is in no revision that could be read. | The clause's own ballistic-number rule (115 kg/m², Cd 2, mean of the three face areas) gives 10.89 and 10.25 kg, which truncate to the stated 10.8 and 10.2 kg. The ISS/J-SSOD route stays closed by mass and by orbit. |
| H1e | Envelope X × Y × Z | 100 × 226 × 366 | mm | C (read) | `geometry.yaml` bus.size_m = [0.100, 0.226, 0.366] | Z = 366 mm is the CDS Rev 14.1 6U rail length (366.0 mm, Appendix B drawing CDS-14-007, read from the rendered page for the GenCube research) and matches the EXOpod 6UXL rail (365.9 mm); Exolaunch calls 340.5 mm its standard 6U [EXONOVA]. |
| H2a | Ullage at BOL | 237.4 | cm³ | C | prop.yaml tank_volume_cm3 = 560, propellant 0.400 kg at 1240 kg/m³ | prop.yaml comment quotes 237 cm³. |
| H2b | MEOP, hot case, gas only | 24.25 | bar abs | C | tank_pressure_bol_bar = 22.0; A2; X3 | Charles' law: 22.0 × 323.15/293.15. |
| H2c | MEOP, hot case incl. liquid expansion (proposed MEOP) | 24.86 (346 psid) | bar abs | C | H2b + A3 | Liquid (322.6 cm³) grows 322.6 × 6e-4 × 30 = 5.8 cm³; ullage 237.4 → 231.6 cm³, ratio 1.025: 24.25 × 1.025 = 24.86. Above the MCS yellow limit 24.0 and below red 26.0 (`mcs/limits.yaml`), consistent with a pad-only excursion. |
| H2d | Pressurant stored energy (isentropic to 1 atm) N₂ / He | 863 / 628 | J | C | H2c, ullage 231.6 cm³, γ = 1.40 / 1.66 | Bounds: expansion to vacuum pV/(γ−1) = 1 439 J (N₂); isothermal pV ln(p/pₐ) = 1 843 J. All three ≪ 20 000 J. |
| H2e | Classification against SpaceX rideshare thresholds | pressure vessel (MEOP > 100 psid; energy < 20 000 J) | — | C | H2c, H2d; [SXRPUG] Table 5-7 | The MEOP criterion alone decides it; energy criterion would not. |
| H2f | Required proof / burst (non-DOT vessel) | 37.3 / 49.7 | bar | C | H2c × 1.5 / × 2.0; [SXRPUG] Table 5-6 | Hand multiplication. |
| H2g | Tank pressure at depletion (check of config) | 9.33 | bar | C | 22.0 × 237.4/560 | prop.yaml tank_pressure_eol_bar = 9.33: agrees. |
| H3a | Array constant K at BOL | 291.2 | W/m² | C | `subsystems/eps.yaml` cell_efficiency 0.295, array_losses (0.85, −0.0020/°C, 28 °C ref, 65 °C, harness 0.95), MPPT 0.97 | eps.yaml comment quotes 292 W/m². |
| H3b | Body-mounted cell area (stowed) | 0.198 | m² | C | eps.yaml solar_panels px/mx 0.060, py/my 0.030, pz 0.018, mz 0 | Mission overview quotes 0.198 m² stowed. |
| H3c | Orbit-average generation, stowed, uniformly tumbling | 9.05 | W | C | K A/4 × (1 − 0.372); eclipse fraction 0.372 from O1 NUMBER_LOG | Monte Carlo over 200 000 random Sun directions gives mean projected cell area 0.0495 m² = A/4 exactly. |
| H3d | Load in bootloader/beacon configuration | 9.3 | W | C | eps.yaml obc_power_w 6.0 + transponder_rx_power_w 1.5; ttc.yaml beacon.dc_power_w 1.8 | O1 NUMBER_LOG unit powers. |
| H3e | Balance (H3c − H3d) | −0.25 | W | C | H3c, H3d | ±0.25 W is inside the uncertainty of K (temperature of a tumbling panel is not 65 °C): treat the stowed tumbling spacecraft as power-neutral in beacon mode, not as charging. Chapter 8 refines this to −0.44 W by applying the 0.94 charge efficiency to the sunlit surplus, and shows a major-axis flat spin can reach −4.76 W (V2-DR-10). |
| H3f | Battery-only endurance to the UV/load-shed level | 4.75 | h | C | battery 100 Wh; `simulation.yaml` eps.initial.soc_pct = 90, bus_protection.uv_v → 45.8 % SoC | 44.2 Wh / 9.3 W. An S-band contact (TX 5 W, 300 s hold per TC) or wing deployment (about 2 A for 30 s per wing) moves the balance negative. |
| H4a | Antenna burn-wire time after separation | 30.0 | min | C | `simulation.yaml` phases.separation_timer_s = 1800 | Meets [CDS14] 2.4.4 exactly (no margin). |
| H4b | First RF emission after separation | 31.67 | min | C | 1800 s + 30 s + 60 s + 10 s (manual `09_leop.md` §3.1 state durations) | O1 ch. 14 quotes "about 31 minutes". |
| H4c | Shortfall to [CDS14] 2.4.5 (45 min) | 13.33 | min | C | H4b | Timer that would comply: 43.33 min (2600 s) — or a separate 45-min transmitter timer (X8). |
| H5a | Semi-major axis (Kepler, from n = 15.24 rev/day) | 6871.9 | km | C | `orbit.yaml` tle_line2 mean motion | O1 NUMBER_LOG 6871.9 km. |
| H5b | Range from the upper stage at 30 min, 1.5 m/s along / radial / cross-track | 4 962 / 4 015 / 1 234 | m | C | A5, CW equations | Numerical two-body integration (scipy, rtol 1e-12): 4 961 / 4 015 / 1 234 m. |
| H5c | Same at 45 min | 12 558 / 5 387 / 201 | m | C | A5 | Two-body: 12 554 / 5 389 / 201 m. |
| H5d | Along-track drift per orbit for 1.5 m/s along-track separation | 25.5 | km | C | 6π Δv/n | Two-body 25.53 km after one period (difference 20 m). |
| H5e | Period change per 1 m/s along-track | 2.23 | s | C | ΔT = 3TΔv/v | O1 ch. 14 quotes 2.2 s. |
| H6a | grms of the SpaceX rideshare random MPE | 5.57 | grms | C | [SXRPUG] Table 4-6 breakpoints | Published overall 5.57 grms; numerical trapezoid gives 5.57. |
| H6b | grms of GEVS workmanship spectrum | 6.78 | grms | C | GEVS breakpoints (as in D1 ch. 12) | GEVS and D1 quote 6.8 grms. |
| H6c | MPE + 3 dB (component of the protoflight level) | 7.87 | grms | C | H6a × √2 | 5.57 × 1.414. **Protoflight test level (series baseline, Ch 3, Ch 11):** envelope of MPE + 3 dB and GEVS workmanship = **8.19 grms** (`ch03_env_levels.py` rv.grms_PF_envelope; reviewer recomputed 8.189 by a 400 001-point linear-grid trapezoid). The draft plan's "7.87 grms protoflight" is superseded. |
| H6d | Worst margin of GEVS workmanship over MPE + 3 dB | −4.43 dB at 925 Hz | dB | C | H6a/H6b spectra | At 925 Hz (the MPE plateau's upper corner) GEVS workmanship is 0.0216 g²/Hz against 2 × 0.03 g²/Hz. The draft gave 924 Hz from a log-spaced grid that missed the corner; the script now adds the break points to the grid (reviewer fix 2026-12-03). A spacecraft tested only to GEVS workmanship would not cover this rideshare's protoflight level in the 800–925 Hz band, even though its overall grms is higher. |

---

# Chapter numbers (merged 2026-12-03 from `analysis/NUMBERS_ch*.md`; the per-chapter files stay in place)

Each section below is the chapter's own log, with its headings demoted one level. Every keyed value was checked by the reviewer's script against the rerun JSON output (547 keyed values, no mismatch).

<!-- merged from analysis/NUMBERS_ch01.md -->
## NUMBERS — Chapter 1 (V2)
Script(s): `analysis/ch01_launch_trade.py`; run 2026-12-03 (Python 3.13, numpy, scipy, PyYAML); inputs read from `sim/configs/eosat1/` working tree. Labels follow the volume NUMBERS.md (C calculated, A assumed). Every value below is printed by the script; the chapter text quotes them.
Assumptions: trade scores 1-5 are author judgement from the cited sources [ASSUMPTION, Table 1.5]; weights 0.25/0.15/0.20/0.20/0.10/0.10 agreed before scoring; schedule-risk p = 0.3 per quarter (problem only); 12U mass 24 kg (problem only). Constants: mu = 398600.4418 km3/s2, R_E = 6378.137 km, J2 = 1.08263e-3.
Independent checks: Hohmann vs linear dv = v dr/(2r) (63.1 = 63.1 m/s); node-rate sensitivities analytic vs finite difference (4.805 vs 4.804 deg/yr; -1.814 vs -1.808 deg/yr); LTAN of the configured TLE 10.078 h gives |beta| 20.7-31.2 deg against O1 NUMBER_LOG 20.8-31.2 deg (SGP4 + conical shadow); trade winner stable in 12/12 one-at-a-time +-20 % weight changes and in 93.4 % / 98.4 % of 20 000 random weight sets; expected slip truncated 1.28 vs untruncated closed form 1.29 months.

### Output of `ch01_results.json`

| Key | Value | Unit | Inputs / note |
|---|---|---|---|
| orbit.v_circ_513 | 7605.4 | m/s | circular speed at 513 km |
| iss.hohmann_380_to_513 | 74.5 | m/s | [JSSOD] release orbit 380-420 km |
| iss.hohmann_400_to_513 | 63.1 | m/s | [JSSOD] release orbit 380-420 km |
| iss.hohmann_420_to_513 | 51.8 | m/s | [JSSOD] release orbit 380-420 km |
| iss.check_linear_400 | 63.1 | m/s | dv ~ v dr/(2r) at mean radius |
| iss.plane_change_513 | 5918.0 | m/s | 2 v sin(di/2), di = 45.79 deg at 513 km |
| iss.plane_change_ratio_to_vcirc | 0.778 | - |  |
| prop.capability_ideal | 354.3 | m/s | Isp g0 ln(m_wet/m_dry), prop.yaml isp_s 1165 s; header quotes 354 m/s |
| prop.capability_usable | 326.9 | m/s | prop.yaml header: after a 5 % residual and 848 x 12 mg start-up losses |
| prop.total_required | 65.76 | m/s | prop.yaml header |
| prop.disposal | 35.6 | m/s | prop.yaml header: 513 km -> 390 km perigee, 34.32 / 0.964 |
| prop.margin_usable | 261.1 | m/s | usable capability - total required |
| prop.biasing_line | 3.0 | m/s | SMA/LTAN biasing allocation, prop.yaml header |
| prop.dv_per_20min_arc | 0.0776 | m/s | 0.8 mN x 1200 s / 12.378 kg; prop.yaml quotes 0.078 |
| prop.cycles_budgeted | 848 | - | prop.yaml header (109 in the published ground qualification) |
| iss.raise400_fraction_of_capability | 19.3 | % | of the usable 326.9 m/s |
| iss.raise400_arcs | 814 | arcs | 20-min arcs, one per orbit; arc efficiency not applied (lower bound) |
| iss.raise400_days | 54.0 | days | at one arc per orbit of the 513 km period |
| iss.plane_change_over_capability | 18.0 | x | against the usable capability |
| sso.node_rate | 0.9776 | deg/day | J2 secular, circular; Sun 0.9856 |
| sso.node_drift_per_0.1deg_inc | 4.805 | deg/yr | d(Omega_dot)/di = 1.5 n J2 (R/a)^2 sin i |
| sso.ltan_drift_per_0.1deg_inc | 19.2 | min/yr | 15 deg of node = 1 h |
| sso.ltan_drift_per_0.1deg_inc_3yr | 57.7 | min | design life 3 yr |
| sso.node_drift_per_10km | -1.814 | deg/yr | Omega_dot ~ a^-7/2 |
| sso.ltan_drift_per_10km | -7.3 | min/yr |  |
| sso.ltan_drift_per_10km_3yr | -21.8 | min | design life 3 yr |
| sso.check_fd_inc | 4.804 | deg/yr | finite difference |
| sso.check_fd_alt | -1.808 | deg/yr | finite difference |
| sso.dv_fix_0.1deg_inc | 13.3 | m/s | 2 v sin(0.05 deg) |
| sso.dv_fix_10km | 5.52 | m/s | Hohmann 503 -> 513 km |
| sso.arcs_fix_0.1deg_inc | 171 | arcs | 20-min arcs; lower bound, cross-track arcs centred on the nodes |
| sso.arcs_fix_10km | 71 | arcs | 20-min arcs; lower bound |
| sso.dv_fix_0.1deg_inc_pct_usable | 4.1 | % | of 326.9 m/s |
| sso.dv_fix_10km_pct_usable | 1.7 | % | of 326.9 m/s |
| sso.arcs_fix_0.1deg_inc_pct_cycles | 20.0 | % | of the 848 budgeted firing cycles |
| beta.ltan_of_config_tle | 10.078 | h | RAAN 120.0 deg vs mean-Sun RA 148.84 deg |
| beta.shadow_limit | 67.8 | deg | beta* = asin(R/r): no eclipse above |
| beta.range_LTAN_9.0 | [34.8, 46.5] | deg | /beta/ over 2027; cylindrical eclipse fraction 0.314-0.347 |
| beta.range_LTAN_9.5 | [28.4, 39.4] | deg | /beta/ over 2027; cylindrical eclipse fraction 0.337-0.358 |
| beta.range_LTAN_10.0 | [21.8, 32.3] | deg | /beta/ over 2027; cylindrical eclipse fraction 0.352-0.366 |
| beta.range_LTAN_10.078 | [20.7, 31.2] | deg | /beta/ over 2027; cylindrical eclipse fraction 0.354-0.367 |
| beta.range_LTAN_10.5 | [15.0, 25.2] | deg | /beta/ over 2027; cylindrical eclipse fraction 0.363-0.372 |
| beta.range_LTAN_11.0 | [8.1, 18.1] | deg | /beta/ over 2027; cylindrical eclipse fraction 0.370-0.375 |
| beta.range_LTAN_12.0 | [0.0, 6.0] | deg | /beta/ over 2027; cylindrical eclipse fraction 0.376-0.376 |
| beta.check_O1_10h | [20.8, 31.2] | deg | O1 NUMBER_LOG (SGP4 + conical): 20.8-31.2 |
| price.reference_per_kg | 7000 | USD/kg | [SOA26]: from about $350k for about 50 kg |
| price.eosat1_at_ref_rate | 86.6 | kUSD | 12.378 kg x reference rate |
| price.slot_16kg_at_ref_rate | 112.0 | kUSD | if priced on the 6UXL slot allowance, not the actual mass |
| prob.price_6U_12kg | 84.0 | kUSD |  |
| prob.price_12U_24kg | 168.0 | kUSD |  |
| trade.score[Rideshare] | 4.25 | of 5 |  |
| trade.score[Dedicated] | 3.5 | of 5 |  |
| trade.score[ISS] | 2.2 | of 5 |  |
| trade.score[Rideshare+OTV] | 3.45 | of 5 |  |
| trade.score[Secondary] | 2.95 | of 5 |  |
| trade.winner | Rideshare | - |  |
| trade.margin_to_second | 0.75 | points | second: Dedicated |
| trade.oat_flips | 0 | of 12 | [] |
| trade.win_fraction_dirichlet20 | {'Rideshare': 0.984, 'Dedicated': 0.016, 'ISS': 0.0, 'Rideshare+OTV': 0.0, 'Secondary': 0.0} | - |  |
| trade.win_fraction_uniform | {'Rideshare': 0.934, 'Dedicated': 0.064, 'ISS': 0.0, 'Rideshare+OTV': 0.002, 'Secondary': 0.0} | - |  |
| trade.price_weight_breakeven_vs_dedicated | 0.015 | - | below this price weight the dedicated launcher outscores the rideshare |
| trade.orbit_weight_where_winner_changes | 0.572 | - | new winner Dedicated |
| prob.3U_scores | {'Rideshare': 4.4, 'Dedicated': 3.0, 'ISS': 3.2, 'Rideshare+OTV': 3.5, 'Secondary': 3.25} | of 5 | ISS gate removed (3U fits J-SSOD, 1.33 kg/U), orbit score 2 |
| prob.sched_P_on_time | 0.7 | - | p = 0.3 per quarter |
| prob.sched_P_slip_ge_2q | 0.09 | - |  |
| prob.sched_expected_slip_untruncated | 1.29 | months | dT p/(1-p) |
| prob.sched_expected_slip | 1.28 | months | truncated at 4 quarters |
| prob.ltan_tolerance_note | see beta.range_LTAN_* | - |  |

<!-- merged from analysis/NUMBERS_ch02.md -->
## NUMBERS — Chapter 2 (V2)
Script(s): `analysis/ch02_users_guide.py`; run 2026-12-03 (Python 3.13, numpy, scipy, PyYAML); inputs read from `sim/configs/eosat1/` working tree. Labels follow the volume NUMBERS.md (C calculated, A assumed). Every value below is printed by the script; the chapter text quotes them.
Assumptions: separation velocity 1.5 m/s (A5); S-band occupied bandwidth 100 kHz at HIGH tier (ttc.yaml comment); wings T+2 h earliest and NOMINAL T+48-72 h (manual/09_leop.md); MEOP method and A2/A3/X3 as NUMBERS H2.
Independent checks: Table 4-10 rows reduce to a near-constant stand-off v x delay = 5.5-6.0 m at 1 W, so linear interpolation between rows is physically reasonable; MEOP/proof/burst reproduce NUMBERS H2c/H2f; first RF 31.67 min reproduces H4b; hard-body radius: bus half-diagonal 221 mm is the stowed limiting case.

### Output of `ch02_results.json`

| Key | Value | Unit | Inputs / note |
|---|---|---|---|
| t.separation_timer | 1800.0 | s | simulation.yaml phases.separation_timer_s |
| t.antenna_margin_120s | 1680.0 | s | antenna burn wire at timer expiry vs 120 s rule |
| t.wing_margin_120s | 7080 | s | earliest wing deployment T+2 h |
| t.prop_gap_to_7day | [96, 120] | h | prop.yaml interlocks.min_phase = 6 (NOMINAL) reached at T+48-72 h; rule 168 h |
| t.first_RF | 31.67 | min | H4b |
| tx.delay_1W_1.5ms_interp | 4.5 | s | linear between the 1.0 and 2.0 m/s rows |
| tx.delay_1W_conservative | 6 | s | use the 1.0 m/s row (next slower) as the bound |
| tx.check_distance_rows | [5.7, 5.5, 6.0, 6.0, 10.0] | m | v x delay for each row |
| tx.uhf_eirp | 30.0 | dBm | ttc.yaml beacon rf_power_w, 0 dBi dipole |
| tx.sband_eirp_max | 40.0 | dBm | pa_max_power_w 5 W + sc_gain_dbi 3 dBi |
| tx.first_RF_over_delay | 317 | x | first RF 1900 s against 6 s |
| rf.sband_top_edge | 2200.05 | MHz | 2200 MHz + half of 100 kHz |
| rf.gap_to_band1 | 5.95 | MHz | Band 1 lower edge 2206 MHz [SXRPUG Table 4-10 note] |
| geo.deployed_span_y | 1062 | mm | 226 + 4 x 209 |
| geo.hard_body_radius | 564 | mm | about the geometric centre, any drive angle |
| geo.stowed_radius | 221 | mm | bus half-diagonal |
| geo.uhf_half_wave_length | 343 | mm | half-wave dipole at 437.5 MHz, tip to tip |
| prob.delay_1W_0.4ms | 15.0 | s | linear between 0.3 and 0.5 m/s rows |
| prob.standoff_0.4ms | 6.0 | m |  |
| prob.hard_body_one_panel | 374 | mm | 226 + 2 x 209 span |
| prob.max_carrier_HIGH_clear | 2205.95 | MHz |  |
| p.MEOP | 24.86 | bar abs | H2c |
| p.MEOP_barD | 23.85 | bar diff | against 6.9 barD (100 psid) |
| p.proof | 37.3 | bar | Table 5-6 |
| p.burst | 49.7 | bar | Table 5-6 |
| reg.lead | 60 | days | X7: registration with 18 SDS by L-60 d = L-2 months |
| matrix.lines | 20 | - |  |
| matrix.open_or_noncompliant | 6 | - | lines needing action |

<!-- merged from analysis/NUMBERS_ch03.md -->
## NUMBERS — Chapter 3 (V2)
Script(s): `analysis/ch03_env_levels.py`; run 2026-12-03 (Python 3.13, numpy, scipy, PyYAML); inputs read from `sim/configs/eosat1/` working tree. Labels follow the volume NUMBERS.md (C calculated, A assumed). Every value below is printed by the script; the chapter text quotes them.
Tool: tools/testlevels (c2o_testlevels, T5) used for PSD grms, protoflight envelope, Miles and exact SDOF responses, psd_envelope. Assumptions: 7075 yield 503 MPa (illustrative, as S1 H6.7); free gas volume 50 % of envelope (4.14 L); Cd 0.6, 20 degC isothermal venting; shaker stroke 25.4 mm p-p; second launcher MPE in problem 3.5 illustrative.
Independent checks: own log-log integration 5.568 / 6.784 grms vs tool and published 5.57 / 6.8; trapezoid 20 001 points reproduces 8.19 grms; envelope inside bounds max(7.87, 6.78) <= 8.19 <= quadrature sum 10.39; Miles vs exact SDOF integral (Table 3.3); Miles limiting case at 20 Hz (1.77 grms); rail stress reproduces S1 H6.7 (7.20 MPa, MoS 41); venting incompressible lift-off check 218 Pa vs compressible peak 4 547 Pa (explained: peak late in ascent); dimensional check g2/Hz x Hz = g2. Note: NUMBERS H6d location is 925 Hz exactly (break point); baseline 924 Hz is a grid artefact.

### Output of `ch03_results.json`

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

<!-- merged from analysis/NUMBERS_ch04.md -->
## NUMBERS — Chapter 4 (V2)
Script(s): `analysis/ch04_dispenser_fit.py, ch04_detumble.py`; run 2026-12-03 (Python 3.13, numpy, scipy, PyYAML); inputs read from `sim/configs/eosat1/` working tree. Labels follow the volume NUMBERS.md (C calculated, A assumed). Every value below is printed by the script; the chapter text quotes them.
Assumptions: ejection 1.5 m/s (A5); CG and stowed-wing positions from S1 E-10; spring energy 20 J and 12U case (problems only). Detumble model: centred aligned dipole B0 = 3.12e-5 T, stowed diagonal inertia from aocs.yaml (products < 2 % neglected), rods saturating at 1.6 A m2, k = 5e5, 1 Hz finite-difference B-dot, no sensor noise, RK4 dt 0.5 s, eight seeded random rate directions per case (seed 20261201).
Independent checks: mass margins reproduce NUMBERS H1b-H1d; CG utilisation reproduces S1 H1b.3; aocs.yaml inertia vs uniform-box formula (within 5 %); detumble 14 deg/s mean 3 936 s / worst 4 299 s vs simulator sweep 4 322 s (aocs.yaml comment); detumble time constant I/(k B_rms^2) = 235 s and saturation boundary 4.7 deg/s explain the two regimes in Table 4.3; dry CG shift -1.73 mm vs S1 H1b.2 -1.7 mm.

### Output of `ch04_results.json`

| Key | Value | Unit | Inputs / note |
|---|---|---|---|
| mass.wet | 12.378 | kg | prop.yaml |
| mass.margin[CDS 6U] | -0.378 | kg | -3.2 % of 12 kg |
| mass.margin[EXOpod Nova 6U] | 1.622 | kg | +11.6 % of 14 kg |
| mass.margin[EXOpod Nova 6UXL] | 3.622 | kg | +22.6 % of 16 kg |
| mass.margin[J-SSOD W6U 366.0 mm] | -1.578 | kg | -14.6 % of 10.8 kg |
| mass.margin[J-SSOD W6U 340.5 mm] | -2.178 | kg | -21.4 % of 10.2 kg |
| mass.margin[J-SSOD in-line 6U, 1.33 kg/U x 6] | -4.398 | kg | -55.1 % of 7.98 kg |
| env.size | [100.0, 226.0, 366.0] | mm | geometry.yaml |
| env.Z_minus_6U_rail | 25.5 | mm | EXOpod 6U rail 340.5 mm (Exolaunch naming; CDS Rev 14.1 6U is 366.0 mm) |
| env.Z_minus_CDS_6U | 0.0 | mm | CDS Rev 14.1 Appendix B drawing CDS-14-007: 6U rail 366.0 mm |
| env.Z_minus_6UXL_rail | 0.1 | mm | 6UXL 365.9 mm, tolerance +-0.5 mm |
| env.Y_minus_rail_width | -0.3 | mm | EXOpod rail width 226.3 +-0.1 mm (geometry.yaml value rounded) |
| env.rail_standoff_Y | 6.4 | mm | (226.3 - 213.5)/2, rail width seen from the +-Y faces |
| env.rail_standoff_X | 6.4 | mm | (100.0 - 87.2)/2 |
| env.stowed_wing_outer_face | 128.0 | mm | S1 E-10 centroid 123 mm + half of 10 mm stack |
| env.stowed_wing_beyond_rail_plane | 14.85 | mm | against EXOpod 39.5 mm tabulated protrusion |
| env.wing_spare_vs_39.5 | 24.65 | mm | if the 39.5 mm allowance applies to the +-Y faces |
| cg.wet | [0.0, -5.1, 0.4] | mm | S1 E-10 |
| cg.box_EOSAT_axes | [20.0, 45.0, 70.0] | mm | CDS Table 2 and EXOpod Table 2 mapped |
| cg.utilisation | [0.0, 11.3, 0.6] | % |  |
| prob.cg_shift_battery_30mm | 1.45 | mm | 0.60 kg x 30 mm / 12.378 kg |
| cg.dry_z_shift | -1.64 | mm | propellant at z = +52 mm (S1 E-10) removed; S1 H1b.2 gives -1.7 mm |
| I.config_diag | [0.18, 0.15, 0.06] | kg m2 | aocs.yaml |
| I.uniform_box | [0.185, 0.144, 0.061] | kg m2 | m/12 (b^2 + c^2), 12.0 kg |
| ej.momentum | 18.6 | kg m/s | 12.378 kg x 1.5 m/s |
| ej.kinetic_energy | 13.93 | J |  |
| ej.distance_120s | 180 | m | straight-line, before orbital effects |
| ej.distance_1800s_straight | 2700 | m | straight-line; Ch 13 CW gives 4 962 m along-track |
| tip.offset_in_XY | 5.1 | mm |  |
| tip.unguided_bound | 30.1 | deg/s | omega = m v e / I_xx, whole impulse unguided |
| tip.guided_fraction_for_10dps | 0.33 | - | fraction of the impulse acting after the rails release that gives 10 deg/s |
| tip.H_at_10dps_about_X | 0.0314 | N m s |  |
| tip.H_vs_wheel_axis_capacity | 0.8 | x | against 0.037 N m s per X/Y axis of the wheel pyramid (aocs.yaml comment) |
| prob.tip_5mm_unguided | 29.6 | deg/s | about X |
| prob.tip_5mm_unguided_aboutY | 35.5 | deg/s | about Y |
| prob.guided_frac_5mm_X | 0.34 | - |  |
| prob.guided_frac_5mm_Y | 0.28 | - |  |
| prob.spring_20J_fraction | 0.7 | - | [ASSUMPTION 20 J stored] |
| prob.battery_moved_cg_y | -6.55 | mm |  |
| prob.battery_moved_util | 14.6 | % |  |
| prob.12U_margin_pct | 7.7 | % |  |
| prob.12U_cg_util | [22, 67, 57] | % | CG (10,30,40) mm vs +-45/45/70 |
| prob.12U_margin_EXOpod | 2.0 | kg | [ASSUMPTION 24.0 kg spacecraft]; EXOpod 12U 26.0 kg |

### Output of `ch04_detumble_results.json`

| Key | Value | Unit | Inputs / note |
|---|---|---|---|
| detumble[2 deg/s] | mean 1207 s, range 617-1712 s, 0.21 orbits | s | 8/8 converged |
| detumble[3.5 deg/s] | mean 2141 s, range 1831-2576 s, 0.38 orbits | s | 8/8 converged |
| detumble[5 deg/s] | mean 2575 s, range 2389-2860 s, 0.45 orbits | s | 8/8 converged |
| detumble[10 deg/s] | mean 3248 s, range 2934-3751 s, 0.57 orbits | s | 8/8 converged |
| detumble[14 deg/s] | mean 3936 s, range 3645-4299 s, 0.69 orbits | s | 8/8 converged |
| orbit_period_s | 5693.1 | | |
| check_time_constant_s | 235.0 | | |
| check_saturation_rate_dps | 4.69 | | |
| sim_reference_14dps_s | 4322 | | |

<!-- merged from analysis/NUMBERS_ch05.md -->
## Numbers — Chapter 5 (ICDs and the launch documentation set)

Script: `analysis/ch05_icd.py` (run 2026-12-03; output `ch05_results.json`, table `ch05_icd_table.md`). Inputs from
`sim/configs/eosat1/` and `00_baseline_check.py` (H1–H6). Labels: C calculated, A assumed.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| ICD lines generated | 29 | lines | C | configs + X1–X10 | Count of Table 5.3 rows in chapter |
| Open items TBD / TBC / non-compliant | 4 / 6 / 1 | items | C | status column | Hand count of Table 5.3 |
| Wet mass | 12.378 | kg | C | prop.yaml 12.0 + 0.378 | O1 NUMBER_LOG 12.4 kg (before iodine); H1a |
| Battery capacity | 3.47 | Ah | C | 100 Wh / 28.8 V | 3.47 × 28.8 = 99.9 Wh |
| Cell window (8S) | 3.00–4.20 | V/cell | C | 24.0–33.6 V / 8 | Standard 18650 Li-ion window (limiting-case plausibility) |
| S-band EIRP LOW / NOM / HIGH | 3.0 / 6.0 / 10.0 | dBW | C | eirp_dbw 3.0 @ 2 W, 1/2/5 W, 3 dBi | Second route: 2 W × 1.995 = 3.99 W → 6.01 dBW |
| UHF beacon EIRP | 0.0 | dBW | C | 1.0 W, 0 dBi | 10 log10(1) = 0 |
| First RF after separation | 31.67 | min | C | H4b | baseline script |
| TBD closure rate L-12 M → L-6 M | 1.67 | items/month | C | 10 items / 6 months [ASSUMPTION: register opens at L-12 M] | dimensional |
| Deliverable dates | L-15, -14, -8, -3, -1 M | months | A | planning assumptions (undated in RPUG Table G-3) | — |
| Deliverable dates | L-6, -5, -2 M | months | C (read) | [SXRPUG] Table G-3, §9.5.7 | — |
| P5.2 EIRP 0.5 W, 0 dBi | −3.0 | dBW | C | — | 10 log10 0.5 = −3.01 |
| P5.3 new mass / margin 6UXL / margin CDS | 12.63 / 3.37 / −0.63 | kg | C | +0.25 kg | hand subtraction |
| P5.3 final tolerance ±1 % / ratio | 0.124 / 2.0 | kg / – | C | RPUG G-3 | 0.25/0.124 = 2.02 |
| P5.5 months to empty / rate for 9 months / open after 3 / target after 3 | 12 / 4.67 / 18 / 16.0 | – | C | 24 items, −4 +2 per month | closed form 24/(4−2) = 12 |
| P5.6 days before launch | 183 / 61 / 60 | days | C | 30.44 d/month | hand multiplication |

<!-- merged from analysis/NUMBERS_ch06.md -->
## Numbers — Chapter 6 (Procurement and contracts)

Script: `analysis/ch06_procurement.py` (run 2026-12-03; output `ch06_results.json`; Monte Carlo seed 20261201, N = 200 000).

Assumptions: **A6-1** 6UXL slot price triangular 200k/300k/400k USD (no open source; replace with quotation).
**A6-2** payment fractions 10/20/30/30/10 % at L-15, L-12, L-6, L-2, L-0 months. **A6-3** readiness planned at L-4 M;
35 % on time, else lateness lognormal median 2.0 months, σ_ln 0.8. **A6-4** rideshare cadence 4 months. **A6-5** LV slip:
50 % none, else exponential mean 1.5 months. Problem data (15k USD/month standing cost, 10 % rebooking fee, P = 0.3)
are illustrative.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Price per kg, SOA26 point | 7000 | USD/kg | C | 350k / 50 kg [SOA26] | hand division |
| Pro-rata 12.378 kg / 16.0 kg | 86 600 / 112 000 | USD | C | 7000 × m | hand (86 646 before rounding to hundreds) |
| Slot price mean | 300 000 | USD | A | A6-1 | (200+300+400)/3 |
| Slot / pro-rata (mode) | 3.5 | × | C | 300k / 86.6k | hand 3.46 |
| Payments | 30k, 60k, 90k, 90k, 30k (cum. 30k, 90k, 180k, 270k, 300k) | USD | C | A6-1, A6-2 | sums to 300k (assert) |
| Paid before shipment (L-2 M) | 180 000 | USD | C | first three payments | 60 % × 300k |
| Margin readiness → delivery | 2.03 | months | C | 4.0 − 60/30.44 | hand |
| P(meet delivery), L-4 M plan | 0.679 | – | C (MC) | A6-3 | closed form 0.68; MC standard error 0.001 |
| P(rebooked) | 0.321 | – | C (MC) | A6-3, A6-4 | = 1 − 0.679 |
| Delay P50 / mean / P80 / P95 | 0.9 / 2.34 / 4.1 / 8.0 | months | C (MC) | A6-3 to A6-5 | limiting case: no lateness → LV slip only |
| P(meet), L-6 M plan / P80 delay | 0.876 / 2.6 | – / months | C (MC) | margin 4.03 months | closed form not run; monotonic with margin |
| P(launch on booked date) | 0.341 | – | C (MC) | — | product 0.679 × 0.5 = 0.34 (independence) |
| P6.1 impact / exposure | 120 000 / 36 000 | USD | C | 6 × 15k + 10 % × 300k; × 0.3 | hand |
| P6.2 sponsored launch from today | 23–47 | months | C | AoPO in 3 months + P6.5 | hand |
| P6.3 payments / paid by L-6 M | 150k, 75k, 75k / 225k | USD | C | 50/25/25 % | hand |
| P6.5 AoPO→launch / →delivery | 20–44 / 14–43 | months | C | 3+5+12..36; −6..−1 | hand |
| P6.6 pro-rata 3U 4 kg / 12U 24 kg | 28 000 / 168 000 | USD | C | 7000 USD/kg | hand |

<!-- merged from analysis/NUMBERS_ch07.md -->
## Numbers — Chapter 7 (Launch safety and the safety data package)

Script: `analysis/ch07_safety.py` (run 2026-12-03; output `ch07_results.json`). Imports `00_baseline_check.py` (H2).

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Battery energy full / at 90 % SoC | 360 / 324 | kJ | C | eps.yaml 100 Wh; simulation.yaml 90 % | 100 × 3600 J |
| Pressurant energy (N₂, isentropic) | 863 | J | C | H2d | bounds 1439 J (to vacuum), 1843 J (isothermal) |
| Battery / pressurant ratio | 375 | × | C | 324 kJ / 863 J | hand |
| Pressurant as % of 20 000 J threshold | 4.3 | % | C | [SXRPUG] Table 5-7 | hand |
| Fault tolerance RF path (in dispenser) | 2 | faults | C | X2: 3 switches in series | brute-force subset search agrees |
| Fault tolerance premature deployment | 2 | faults | C | X2 | brute-force agrees |
| Fault tolerance propellant, naive / X4 counting | 4 / 2 | faults | C | 5 series barriers; X4 paths {line, LV-A, FCV}, {line, LV-B, FCV} | brute-force agrees |
| Fault tolerance of TX after separation, before 45 min | 0 | faults | C | only software timer | by definition (timer not an inhibit, CDS 2.3.7.2) |
| S-band EIRP HIGH / NOM; UHF | 9.98 / 3.99; 1.0 | W | C | ttc.yaml 5 W, 2 W @ 3 dBi; 1 W @ 0 dBi | 10^(10.0/10) = 10.0 W |
| Power density at 1 m HIGH / NOM / UHF | 0.794 / 0.318 / 0.08 | W/m² | C | S = EIRP/(4πr²) | inverse-square check: ratio at 2 m = 0.25 |
| UHF wavelength / far-field distance | 0.686 / 0.34 | m | C | 437.5 MHz; [ASSUMPTION: dipole 0.34 m tip to tip] | 2D²/λ |
| P7.2 MEOP | 113.6 bar abs, 1634 psid | – | C | 100 bar × 333.15/293.15 | Charles' law by hand |
| P7.2 stored energy / upper bound | 10 518 / 14 206 | J | C | 0.5 L, γ 1.40 | isentropic < pV/(γ−1) |
| P7.6 density at 0.5 m (HIGH) | 3.18 | W/m² | C | — | 4 × 0.794 |
| P7.7 inhibits / FT | 3 / 2 | – | C | 2 switches + FET | brute force |

<!-- merged from analysis/NUMBERS_ch08.md -->
## Numbers — Chapter 8 (Batteries for launch)

Script: `analysis/ch08_battery.py` (run 2026-12-03; output `ch08_results.json`; Monte Carlo seed 8, 400 000 phases).

Assumptions: **A8-1** self-discharge 1 % of capacity per 30.44-day month at 20 °C; **A8-2** protection-circuit quiescent
current 20 µA (both to be replaced by BPX datasheet values; together within X5's ≤ 3 %/60 d and ch12's 3 % bound).
Eclipse fraction 0.372 (O1 NUMBER_LOG worst case). Separation at the start of the sunlit arc for the "sun" traces.
Stowed principal-axis ratio from a uniform box [ESTIMATE; S4 owns the stowed inertia].

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Capacity | 3.47 | Ah | C | 100 Wh / 28.8 V | — |
| UV / load-shed SoC | 45.8 | % | C | uv_v 28.4 V on 24.0–33.6 V linear OCV | H3f basis |
| Short-circuit current | 576 | A | C | 28.8 V / 0.05 Ω | hand |
| Drain 60 d: self / quiescent / total | 1.97 / 0.83 / 2.8 | % SoC | C | A8-1, A8-2 | quiescent alone 0.829 Wh = 0.83 % |
| Final charge for 90 % at separation | 92.8 | % | C | 90 + 2.8 | hand |
| Separation SoC if charged to 90 % | 87.2 | % | C | 90 − 2.8 | hand |
| Drain 45 d (RPUG scenario A) | 2.1 | % SoC | C | A8-1, A8-2 | hand |
| K (BOL) | 291.2 | W/m² | C | eps.yaml loss stack | H3a; config comment 292 |
| Orbit period / eclipse | 94.49 / 35.15 | min | C | TLE n = 15.24 rev/d; 0.372 | 1440/15.24 |
| Sunlit power uniform tumble | 14.41 | W | C | K × 0.198/4 | MC 0.0495 m² (H3c) |
| Orbit-average balance without / with charge efficiency | −0.25 / −0.44 | W | C | 9.3 W load; η_c 0.94 | H3e |
| SoC at timer end / 6 h: sun-sim | 94.93 / 89.3 | % | C | 10 s stepping, CV taper ≥ 90 % | — |
| SoC at timer end / 6 h: sun-manual | 92.78 / 88.6 | % | C | 7.5 W during timer | — |
| SoC at timer end / 6 h: dark-sim | 90.0 / 38.8 | % | C | — | hand 90 − 9.3 × 5.5 |
| SoC at timer end / 6 h: dark-manual | 86.25 / 35.1 | % | C | — | timer drop 3.75 % by hand |
| SoC at 6 h, X-spin Sun ⟂ | 66.7 | % | C | area 0.0248 m² | — |
| Endurance dark from 90 % / from 87.2 % | 4.75 / 4.45 | h | C | (SoC − 45.8) × 100/9.3 | H3f |
| Endurance per 3 % SoC | 0.32 | h | C | 3 Wh / 9.3 W | hand |
| Break-even area | 0.0521 | m² | C | 9.3 (1 + 0.372/(0.628·0.94))/291.2 | dimensional |
| X spin: min/max area, frac negative, worst balance, worst endurance | 0.0248 (90°) / 0.0649, 0.513, −4.76 W, 9.28 h | – | C | analytic spin average | mean over sphere = 0.0495 = A/4; MC at 45° 0.0600 = analytic |
| Y spin: same | 0.030 (0°) / 0.0532, 0.661, −3.81 W, 11.58 h | – | C | — | mean = A/4 |
| Z spin: same | 0.0 (180°) / 0.0601, 0.424, −9.3 W, 4.75 h | – | C | −Z has no cells | limiting case: dark endurance |
| Box inertia ratio X:Y:Z | 1.0 : 0.778 : 0.33 | – | E | 100 × 226 × 366 mm uniform box | X major axis |
| P8.1 drain 90 d (self/quiescent), SoC, endurance, loss | 4.2 (2.96/1.24), 85.8 %, 4.30 h, 0.45 h | – | C | A8-1, A8-2 | hand |
| P8.2 cell energy / two packs | 12.5 Wh / 200 Wh | – | C | 3.47 Ah × 3.6 V | vs [CFR173185] 20 Wh, 100 Wh |
| P8.3 cell window / cell V at UV | 3.0–4.2 / 3.55 | V | C | /8 | hand |
| P8.4 SoC at first sun, sim / manual | 89.2 / 85.45 | % | C | separation at eclipse entry | trace check 85.45 % |
| P8.5 TX on / energy / SoC | 840 s / 1.17 Wh / 1.17 % | – | C | 9 × 60 + 300 s at 5 W | hand |
| P8.6 energy per wing / both wings | 1728 J / 0.96 % | – | C | 2 A × 28.8 V × 30 s | hand |
| P8.7 X-spin ⟂ generation / sunlit deficit | 7.23 / 2.07 | W | C | 0.078/π m² | hand |
| P8.8 sep SoC from 100 % / endurance / gain | 97.2 % / 5.52 h / 0.77 h | – | C | — | hand |

<!-- merged from analysis/NUMBERS_ch09.md -->
## V2 Chapter 9 numbers (pressure systems and propellants)

Run 2026-12-03, Python 3 with numpy, scipy, PyYAML; inputs read from `sim/configs/eosat1/` at the working-tree state of 2026-12-01. Labels: C calculated, A assumed, X extension. Every value below is printed by the script named; the chapter text quotes these values only.

### Inputs and assumptions
- `prop.yaml`: tank_volume_cm3 560, tank_pressure_bol_bar 22.0, propellant_mass_kg 0.400, propellant_density_kg_m3 1240, tank_pressure_eol_bar 9.33, isp_bol_s 220, isp_eol_s 196, thrust_bol_n 0.33, interlocks tank_p_max_bar 24.0, tank_p_min_bar 6.0.
- `mcs/limits.yaml` 0x0B01: yellow_high 24.0, red_high 26.0 (asserted by the script).
- A2 load at 20 °C; A3 beta 6e-4 /K; X3 50 °C hot case, nitrogen.
- [SXRPUG] v11: Table 5-6 factors; 5.5.2 thresholds 20 000 J / 100 psid; 5.5.2.2 relief 1.1 x MEOP; Table 4-11 hot boundary 69 °C; Table 4-12 15-30 °C and ~90 days; Table 6-2 thermal range -24..61 °C; Tables 6-9/6-10 leak test MEOP +5/-0 %, 1e-4 sccs.

### Independent checks
- Limiting case: beta = 0 gives 24.25 bar = 22.0 x 323.15/293.15 (Charles' law by hand).
- Slope by two methods: central difference 0.098 bar/K; analytic p[1/T + (m beta/rho)/V_u] 0.0977 bar/K.
- Energy ordering isentropic 863 J < vacuum 1 439 J < isothermal 1 843 J; He/N2 ratio 0.728.
- Dimensional: pV at MEOP = 576 J.
- Configuration check: blowdown end 9.33 bar = prop.yaml tank_pressure_eol_bar.
- Chemical-energy lower bound 0.832 MJ = 1/2 x 0.400 x (9.80665 x 208)^2 by hand.

### Values
| Key | Value | Unit | Script | Note / check |
|---|---|---|---|---|
| `liquid_volume_20C` | 322.6 | cm3 | `ch09_pressure.py` | 0.400 kg / 1240 kg/m3 |
| `ullage_volume_20C` | 237.4 | cm3 | `ch09_pressure.py` | H2a |
| `fill_fraction` | 0.576 | - | `ch09_pressure.py` | liquid / tank |
| `pressurant_moles` | 0.2143 | mol | `ch09_pressure.py` | ideal gas at 22.0 bar, 20 degC |
| `pressurant_mass_N2` | 6.0 | g | `ch09_pressure.py` | X3 nitrogen |
| `pressurant_mass_He` | 0.86 | g | `ch09_pressure.py` | helium alternative |
| `p_tank[15C]` | 21.54 | bar abs | `ch09_pressure.py` | with liquid expansion |
| `p_tank[20C]` | 22.0 | bar abs | `ch09_pressure.py` | with liquid expansion |
| `p_tank[30C]` | 22.94 | bar abs | `ch09_pressure.py` | with liquid expansion |
| `p_tank[40C]` | 23.89 | bar abs | `ch09_pressure.py` | with liquid expansion |
| `p_tank[50C]` | 24.86 | bar abs | `ch09_pressure.py` | with liquid expansion |
| `p_tank[61C]` | 25.94 | bar abs | `ch09_pressure.py` | with liquid expansion |
| `p_tank[69C]` | 26.75 | bar abs | `ch09_pressure.py` | with liquid expansion |
| `MEOP_X3` | 24.86 | bar abs | `ch09_pressure.py` | H2c, 50 degC |
| `MEOP_gas_only` | 24.25 | bar abs | `ch09_pressure.py` | H2b |
| `MEOP_liquid_share` | 0.61 | bar | `ch09_pressure.py` | contribution of liquid expansion |
| `MEOP_psid` | 346.0 | psid | `ch09_pressure.py` | 100 psid threshold |
| `MEOP_barD` | 23.85 | bar diff | `ch09_pressure.py` |  |
| `dp_dT_at_50C` | 0.098 | bar/K | `ch09_pressure.py` | central difference |
| `dp_dT_analytic` | 0.0977 | bar/K | `ch09_pressure.py` | p[1/T + (m beta/rho)/V_u], second method |
| `pV_at_MEOP` | 576.0 | J | `ch09_pressure.py` | dimensional check |
| `He_over_N2_energy` | 0.728 | - | `ch09_pressure.py` |  |
| `dp_dT_gas_only` | 0.075 | bar/K | `ch09_pressure.py` | p0/T0, check |
| `T_at[arm_interlock_24]` | 41.1 | degC | `ch09_pressure.py` | tank temperature at 24.0 bar |
| `T_at[mcs_red_26]` | 61.6 | degC | `ch09_pressure.py` | tank temperature at 26.0 bar |
| `MEOP_69C_case` | 26.75 | bar abs | `ch09_pressure.py` | RPUG Table 4-11 hot boundary 69 degC as tank temperature (bounding) |
| `burst_69C_case` | 53.5 | bar | `ch09_pressure.py` | 2.0 x MEOP |
| `proof_69C_case` | 40.1 | bar | `ch09_pressure.py` | 1.5 x MEOP |
| `p_at_61C_TVAC` | 25.94 | bar abs | `ch09_pressure.py` | if flown pressurised through the -24..61 degC acceptance range |
| `MEOP_beta[0]` | 24.25 | bar abs | `ch09_pressure.py` | A3 sensitivity |
| `MEOP_beta[0.0006]` | 24.86 | bar abs | `ch09_pressure.py` | A3 sensitivity |
| `MEOP_beta[0.0012]` | 25.5 | bar abs | `ch09_pressure.py` | A3 sensitivity |
| `MEOP_load[0.380kg]` | 24.79 | bar abs | `ch09_pressure.py` | fill sensitivity, same 22.0 bar load |
| `MEOP_load[0.400kg]` | 24.86 | bar abs | `ch09_pressure.py` | fill sensitivity, same 22.0 bar load |
| `MEOP_load[0.420kg]` | 24.94 | bar abs | `ch09_pressure.py` | fill sensitivity, same 22.0 bar load |
| `MEOP_load[0.450kg]` | 25.08 | bar abs | `ch09_pressure.py` | fill sensitivity, same 22.0 bar load |
| `liquid_full_temperature` | 1247.0 | degC | `ch09_pressure.py` | linear expansion, far above any case |
| `ullage_hot` | 231.6 | cm3 | `ch09_pressure.py` | at 50 degC |
| `E_isentropic[N2]` | 863.0 | J | `ch09_pressure.py` | H2d |
| `E_isentropic[He]` | 628.0 | J | `ch09_pressure.py` | H2d |
| `E_isothermal` | 1843.0 | J | `ch09_pressure.py` | upper bound |
| `E_vacuum_N2` | 1439.0 | J | `ch09_pressure.py` | pV/(g-1) |
| `E_isentropic_N2_69C` | 926.0 | J | `ch09_pressure.py` | 69 degC case |
| `p_for_20kJ_N2` | 421.0 | bar abs | `ch09_pressure.py` | same 231.6 cm3 ullage |
| `p_100psid_abs` | 7.908 | bar abs | `ch09_pressure.py` | threshold as absolute |
| `E_chem_lower_bound` | 0.832 | MJ | `ch09_pressure.py` | 1/2 m (g0 Isp)^2 at mean Isp 208 s; chemical energy is larger |
| `E_chem_over_threshold` | 42.0 | x | `ch09_pressure.py` | ratio to 20 000 J |
| `proof_vessel` | 37.3 | bar | `ch09_pressure.py` | Table 5-6 |
| `burst_vessel` | 49.7 | bar | `ch09_pressure.py` | Table 5-6 |
| `burst_valves` | 62.1 | bar | `ch09_pressure.py` | valves, regulators: 2.5 x MEOP |
| `ultimate_small_lines` | 99.4 | bar | `ch09_pressure.py` | lines < 1.5 in: 4.0 x MEOP |
| `relief_setpoint` | 27.3 | bar | `ch09_pressure.py` | 5.5.2.2: 10 % above MEOP, if means of exceeding MEOP |
| `leak_test_p_min` | 24.86 | bar | `ch09_pressure.py` | MEOP +5/-0 % |
| `leak_test_p_max` | 26.1 | bar | `ch09_pressure.py` |  |
| `hazard_4to1_line` | 99.4 | bar | `ch09_pressure.py` | burst below which a system is 'hazardous' (11.2) |
| `leak_90d_scc` | 778.0 | scc | `ch09_pressure.py` | 1e-4 sccs for 90 days |
| `leak_90d_frac_He_rate` | 16.2 | % | `ch09_pressure.py` | of pressurant moles if gas escaped at the He test rate |
| `molecular_flow_factor_N2` | 0.378 | - | `ch09_pressure.py` | sqrt(M_He/M_N2), free-molecular leak |
| `leak_90d_frac_N2` | 6.1 | % | `ch09_pressure.py` | N2 at the molecular-flow-scaled rate |
| `leak_90d_dp_N2` | 1.35 | bar | `ch09_pressure.py` | pressure drop at 20 degC |
| `p_EOL_check` | 9.33 | bar | `ch09_pressure.py` | H2g; prop.yaml 9.33 |
| `load_p_for_100psid` | 7.0 | bar abs | `ch09_pressure.py` | load pressure at 20 degC giving MEOP = 100 psid |
| `eol_p_100psid_design` | 2.97 | bar | `ch09_pressure.py` | blowdown end |
| `thrust_bol_100psid_design` | 0.105 | N | `ch09_pressure.py` | F proportional to p |
| `interlock_min_bar` | 6.0 | bar | `ch09_pressure.py` | tank_p_min_bar |
| `P1_MEOP_60C` | 56.82 | bar abs | `ch09_pressure.py` | Charles |
| `P1_proof` | 85.2 | bar | `ch09_pressure.py` | 1.5 x MEOP |
| `P1_burst` | 113.6 | bar | `ch09_pressure.py` | 2.0 x MEOP |
| `P2_E_isentropic_N2` | 39.0 | kJ | `ch09_pressure.py` |  |
| `P2_E_isothermal` | 105.7 | kJ | `ch09_pressure.py` |  |
| `P3_vessel_burst_300` | 600.0 | bar | `ch09_pressure.py` | 2.0 x 300 |
| `P3_valve_burst_300` | 750.0 | bar | `ch09_pressure.py` | 2.5 x 300 |
| `P3_line_ult_300` | 1200.0 | bar | `ch09_pressure.py` | 4.0 x 300 |
| `P6_ullage_0.450` | 197.1 | cm3 | `ch09_pressure.py` |  |

<!-- merged from analysis/NUMBERS_ch10.md -->
## V2 Chapter 10 numbers (inhibits, switches and timers)

Run 2026-12-03, Python 3 with numpy, scipy, PyYAML; inputs read from `sim/configs/eosat1/` at the working-tree state of 2026-12-01. Labels: C calculated, A assumed, X extension. Every value below is printed by the script named; the chapter text quotes these values only.

### Inputs and assumptions
- `simulation.yaml` phases.separation_timer_s 1800; `manual/09_leop.md` 3.1 durations 30/60/10 s; `ttc.yaml` beacon.rf_power_w 1.0, pa_low/nominal/max 1/2/5 W, sc_gain_dbi 3.0, dl_freq_mhz 2200.0, HIGH tier 128 kbps QPSK RS; `eps.yaml` battery capacity 100 Wh.
- A5 ejection 1.5 m/s; A10 contact bounce <= 10 ms (switch datasheet to replace); A11 timer tolerance cases 0.1/1/2/5 %; X5 3 % SoC over 60 days; 28.8 V nominal (8S x 3.6 V).
- [SXRPUG] Table 4-10 (interpolated: log EIRP, linear velocity); [EXONOVA] 6UXL rail 365.9 mm.

### Independent checks
- Cut-set code: series chain gives one cut set of order m; a parallel pair doubles the count at equal order; one command over two valves lowers the order by one (rows PROP_* in the table).
- Timeline by hand: 1800 + 100 = 1900 s = 31.67 min; 2700 - 1900 = 800 s = 13.33 min.
- Simulator (`ch10_sim_timeline.py`, `ch10_sim_timeline.json`): phase 1 -> 2 at 1800 s and 2 -> 3 at 1805 s, matching the config; beacon_active = 1 from 840 s to 1640 s in phase 1 (800 s, 5 s resolution) -> finding V2-DR-17.
- Interpolation reproduces table entries at grid points (1 W and 10 W at 1.0 m/s: 6 s and 18 s).
- Quiescent: 0.010 A x 1440 h = 14.4 Ah against 3.47 Ah by hand.

### Values
| Key | Value | Unit | Script | Note / check |
|---|---|---|---|---|
| `cut[RF_as_written].min_order` | 2 | events | `ch10_inhibits.py` | RF path, PA switch included as an event |
| `cut[RF_as_written].fault_tolerance` | 1 | failures | `ch10_inhibits.py` | min order - 1 |
| `cut[RF_as_written].n_min_cuts` | 2 | sets | `ch10_inhibits.py` |  |
| `cut[RF_as_written].lowest_order_sets` | [['LIGHT', 'PA_SW']] | - | `ch10_inhibits.py` |  |
| `cut[RF_as_written_CDScount].min_order` | 1 | events | `ch10_inhibits.py` | PA switch assumed commanded on (software/timer is not an inhibit) |
| `cut[RF_as_written_CDScount].fault_tolerance` | 0 | failures | `ch10_inhibits.py` | min order - 1 |
| `cut[RF_as_written_CDScount].n_min_cuts` | 2 | sets | `ch10_inhibits.py` |  |
| `cut[RF_as_written_CDScount].lowest_order_sets` | [['LIGHT']] | - | `ch10_inhibits.py` |  |
| `cut[RF_corrected].min_order` | 4 | events | `ch10_inhibits.py` | RF path, PA switch included as an event |
| `cut[RF_corrected].fault_tolerance` | 3 | failures | `ch10_inhibits.py` | min order - 1 |
| `cut[RF_corrected].n_min_cuts` | 1 | sets | `ch10_inhibits.py` |  |
| `cut[RF_corrected].lowest_order_sets` | [['PA_SW', 'SWA', 'SWB', 'SWC']] | - | `ch10_inhibits.py` |  |
| `cut[RF_corrected_CDScount].min_order` | 3 | events | `ch10_inhibits.py` | PA switch assumed commanded on (software/timer is not an inhibit) |
| `cut[RF_corrected_CDScount].fault_tolerance` | 2 | failures | `ch10_inhibits.py` | min order - 1 |
| `cut[RF_corrected_CDScount].n_min_cuts` | 1 | sets | `ch10_inhibits.py` |  |
| `cut[RF_corrected_CDScount].lowest_order_sets` | [['SWA', 'SWB', 'SWC']] | - | `ch10_inhibits.py` |  |
| `cut[DEPLOY_corrected_CDScount].min_order` | 3 | events | `ch10_inhibits.py` | burn-wire FET assumed commanded |
| `cut[DEPLOY_corrected_CDScount].fault_tolerance` | 2 | failures | `ch10_inhibits.py` | min order - 1 |
| `cut[DEPLOY_corrected_CDScount].n_min_cuts` | 1 | sets | `ch10_inhibits.py` |  |
| `cut[DEPLOY_corrected_CDScount].lowest_order_sets` | [['SWA', 'SWB', 'SWC']] | - | `ch10_inhibits.py` |  |
| `cut[DEPLOY_corrected_withFET].min_order` | 4 | events | `ch10_inhibits.py` | FET counted |
| `cut[DEPLOY_corrected_withFET].fault_tolerance` | 3 | failures | `ch10_inhibits.py` | min order - 1 |
| `cut[DEPLOY_corrected_withFET].n_min_cuts` | 1 | sets | `ch10_inhibits.py` |  |
| `cut[DEPLOY_corrected_withFET].lowest_order_sets` | [['BW_ANT', 'SWA', 'SWB', 'SWC']] | - | `ch10_inhibits.py` |  |
| `cut[PROP_activation].min_order` | 6 | events | `ch10_inhibits.py` | electrical activation only |
| `cut[PROP_activation].fault_tolerance` | 5 | failures | `ch10_inhibits.py` | min order - 1 |
| `cut[PROP_activation].n_min_cuts` | 1 | sets | `ch10_inhibits.py` |  |
| `cut[PROP_activation].lowest_order_sets` | [['FCV_CMD', 'LATCH_CMD', 'PROP_LINE', 'SWA', 'SWB', 'SWC']] | - | `ch10_inhibits.py` |  |
| `cut[PROP_with_seats].min_order` | 2 | events | `ch10_inhibits.py` | activation or seat leak |
| `cut[PROP_with_seats].fault_tolerance` | 1 | failures | `ch10_inhibits.py` | min order - 1 |
| `cut[PROP_with_seats].n_min_cuts` | 6 | sets | `ch10_inhibits.py` |  |
| `cut[PROP_with_seats].lowest_order_sets` | [['FCV_SEAT', 'LA_SEAT'], ['FCV_SEAT', 'LB_SEAT']] | - | `ch10_inhibits.py` |  |
| `cut[PROP_single_command_variant].min_order` | 5 | events | `ch10_inhibits.py` | both valves on one command |
| `cut[PROP_single_command_variant].fault_tolerance` | 4 | failures | `ch10_inhibits.py` | min order - 1 |
| `cut[PROP_single_command_variant].n_min_cuts` | 1 | sets | `ch10_inhibits.py` |  |
| `cut[PROP_single_command_variant].lowest_order_sets` | [['ONE_CMD', 'PROP_LINE', 'SWA', 'SWB', 'SWC']] | - | `ch10_inhibits.py` |  |
| `X4_stage_count` | 3 | inhibits | `ch10_inhibits.py` | power line, latch stage (A||B counted once), FCV |
| `X4_mechanical_seals_in_series` | 2 | seals | `ch10_inhibits.py` | latch seat (either branch) + FCV seat |
| `cut[IODINE_heating].min_order` | 5 | events | `ch10_inhibits.py` | reservoir heated in the dispenser, commanded switches included |
| `cut[IODINE_heating].fault_tolerance` | 4 | failures | `ch10_inhibits.py` | min order - 1 |
| `cut[IODINE_heating].n_min_cuts` | 1 | sets | `ch10_inhibits.py` |  |
| `cut[IODINE_heating].lowest_order_sets` | [['HTR_CMD', 'PROP_LINE', 'SWA', 'SWB', 'SWC']] | - | `ch10_inhibits.py` |  |
| `cut[IODINE_firing].min_order` | 6 | events | `ch10_inhibits.py` | thruster fired in the dispenser, commanded switches included |
| `cut[IODINE_firing].fault_tolerance` | 5 | failures | `ch10_inhibits.py` | min order - 1 |
| `cut[IODINE_firing].n_min_cuts` | 1 | sets | `ch10_inhibits.py` |  |
| `cut[IODINE_firing].lowest_order_sets` | [['ARM_CMD', 'HTR_CMD', 'PROP_LINE', 'SWA', 'SWB', 'SWC']] | - | `ch10_inhibits.py` |  |
| `cut[IODINE_heating_CDScount].min_order` | 3 | events | `ch10_inhibits.py` | prop line and heater assumed commanded on (software is not an inhibit) |
| `cut[IODINE_heating_CDScount].fault_tolerance` | 2 | failures | `ch10_inhibits.py` | min order - 1 |
| `cut[IODINE_heating_CDScount].n_min_cuts` | 1 | sets | `ch10_inhibits.py` |  |
| `cut[IODINE_heating_CDScount].lowest_order_sets` | [['SWA', 'SWB', 'SWC']] | - | `ch10_inhibits.py` |  |
| `cut[IODINE_heating_after_separation].min_order` | 2 | events | `ch10_inhibits.py` | switches released: commanded switches only |
| `cut[IODINE_heating_after_separation].fault_tolerance` | 1 | failures | `ch10_inhibits.py` | min order - 1 |
| `cut[IODINE_heating_after_separation].n_min_cuts` | 1 | sets | `ch10_inhibits.py` |  |
| `cut[IODINE_heating_after_separation].lowest_order_sets` | [['HTR_CMD', 'PROP_LINE']] | - | `ch10_inhibits.py` |  |
| `cut[IODINE_firing_after_separation].min_order` | 3 | events | `ch10_inhibits.py` | switches released: commanded switches only |
| `cut[IODINE_firing_after_separation].fault_tolerance` | 2 | failures | `ch10_inhibits.py` | min order - 1 |
| `cut[IODINE_firing_after_separation].n_min_cuts` | 1 | sets | `ch10_inhibits.py` |  |
| `cut[IODINE_firing_after_separation].lowest_order_sets` | [['ARM_CMD', 'HTR_CMD', 'PROP_LINE']] | - | `ch10_inhibits.py` |  |
| `X4_iodine_stage_count_heating` | 2 | inhibits | `ch10_inhibits.py` | prop line (held off by the switches, default OFF), heater command; as Ch 7 H-03 |
| `X4_iodine_stage_count_firing` | 3 | inhibits | `ch10_inhibits.py` | as heating plus the two-step arm; as Ch 7 H-03a |
| `iodine_vapour_kPa[25C]` | 0.041 | kPa | `ch10_inhibits.py` | room temperature |
| `iodine_vapour_kPa[50C]` | 0.281 | kPa | `ch10_inhibits.py` | module +50 C operating limit quoted in S2-DR-19 |
| `iodine_vapour_kPa[69C]` | 1.0 | kPa | `ch10_inhibits.py` | rideshare guide hot boundary used in Ch 9 |
| `iodine_vapour_kPa[80C]` | 1.95 | kPa | `ch10_inhibits.py` | arm interlock reservoir_min_c |
| `iodine_vapour_kPa[110C]` | 10.04 | kPa | `ch10_inhibits.py` | arm interlock reservoir_max_c |
| `iodine_load_kg` | 0.378 | kg | `ch10_inhibits.py` | prop.yaml propellant_mass_kg |
| `iodine_heater_W` | 20.0 | W | `ch10_inhibits.py` | prop.yaml reservoir_heater_w |
| `iodine_arm_window_s` | 300.0 | s | `ch10_inhibits.py` | prop.yaml arm_window_s |
| `t_antenna` | 30.0 | min | `ch10_inhibits.py` | H4a |
| `t_first_RF` | 31.67 | min | `ch10_inhibits.py` | H4b |
| `RF_shortfall` | 13.33 | min | `ch10_inhibits.py` | H4c |
| `deploy_margin` | 0.0 | min | `ch10_inhibits.py` |  |
| `timer_for_RF_compliance` | 2600.0 | s | `ch10_inhibits.py` | single-timer alternative, X8 |
| `X8_first_RF` | 45.0 | min | `ch10_inhibits.py` |  |
| `X8_extra_silence` | 13.33 | min | `ch10_inhibits.py` |  |
| `min_deploy_timer_nominal[tol=0.1%]` | 1801.8 | s | `ch10_inhibits.py` | nominal so that the fast limit meets 30 min |
| `min_TX_timer_nominal[tol=0.1%]` | 2702.7 | s | `ch10_inhibits.py` | nominal so that the fast limit meets 45 min |
| `early_deploy_at_1800[tol=0.1%]` | 29.97 | min | `ch10_inhibits.py` | fast-timer deployment time |
| `min_deploy_timer_nominal[tol=1%]` | 1818.2 | s | `ch10_inhibits.py` | nominal so that the fast limit meets 30 min |
| `min_TX_timer_nominal[tol=1%]` | 2727.3 | s | `ch10_inhibits.py` | nominal so that the fast limit meets 45 min |
| `early_deploy_at_1800[tol=1%]` | 29.7 | min | `ch10_inhibits.py` | fast-timer deployment time |
| `min_deploy_timer_nominal[tol=2%]` | 1836.7 | s | `ch10_inhibits.py` | nominal so that the fast limit meets 30 min |
| `min_TX_timer_nominal[tol=2%]` | 2755.1 | s | `ch10_inhibits.py` | nominal so that the fast limit meets 45 min |
| `early_deploy_at_1800[tol=2%]` | 29.4 | min | `ch10_inhibits.py` | fast-timer deployment time |
| `min_deploy_timer_nominal[tol=5%]` | 1894.7 | s | `ch10_inhibits.py` | nominal so that the fast limit meets 30 min |
| `min_TX_timer_nominal[tol=5%]` | 2842.1 | s | `ch10_inhibits.py` | nominal so that the fast limit meets 45 min |
| `early_deploy_at_1800[tol=5%]` | 28.5 | min | `ch10_inhibits.py` | fast-timer deployment time |
| `X8b_deploy_margin_frac` | 3.23 | % | `ch10_inhibits.py` | nominal 1860 s covers this tolerance |
| `X8b_TX_margin_frac` | 2.17 | % | `ch10_inhibits.py` | nominal 2760 s covers this tolerance |
| `drift_12ppm_on_2760s` | 0.033 | s | `ch10_inhibits.py` | negligible against minutes |
| `EIRP[UHF beacon]` | 1.0 | W | `ch10_inhibits.py` |  |
| `RPUG_delay[UHF beacon]` | 4.5 | s | `ch10_inhibits.py` | Table 4-10 interpolated at 1.5 m/s |
| `EIRP[S-band LOW]` | 2.0 | W | `ch10_inhibits.py` |  |
| `RPUG_delay[S-band LOW]` | 7.2 | s | `ch10_inhibits.py` | Table 4-10 interpolated at 1.5 m/s |
| `EIRP[S-band NOMINAL]` | 3.99 | W | `ch10_inhibits.py` |  |
| `RPUG_delay[S-band NOMINAL]` | 9.9 | s | `ch10_inhibits.py` | Table 4-10 interpolated at 1.5 m/s |
| `EIRP[S-band HIGH]` | 9.98 | W | `ch10_inhibits.py` |  |
| `RPUG_delay[S-band HIGH]` | 13.5 | s | `ch10_inhibits.py` | Table 4-10 interpolated at 1.5 m/s |
| `Sband_HIGH_occupied_bw` | 98.8 | kHz | `ch10_inhibits.py` | 1.35 x symbol rate |
| `Sband_upper_edge_to_band1` | 5.951 | MHz | `ch10_inhibits.py` | positive = outside the end-of-mission bands |
| `antenna_vs_120s_rule` | 1680.0 | s | `ch10_inhibits.py` | margin |
| `seven_day_gap_if_NOMINAL_at_48h` | 120 | h | `ch10_inhibits.py` | propulsion permitted on board but forbidden by RPUG 3.3.4 |
| `seven_day_gap_if_NOMINAL_at_72h` | 96 | h | `ch10_inhibits.py` | propulsion permitted on board but forbidden by RPUG 3.3.4 |
| `eject_time_const_v` | 0.244 | s | `ch10_inhibits.py` | L/v lower bound |
| `eject_time_uniform_acc` | 0.488 | s | `ch10_inhibits.py` | 2L/v, uniform acceleration over the full rail |
| `debounce_window` | 50.0 | ms | `ch10_inhibits.py` | proposed; >= 5 x A10 bounce (10 ms) |
| `debounce_vs_ejection` | 4.9 | x | `ch10_inhibits.py` | ejection time over debounce window |
| `P2_eject_L_over_v` | 0.189 | s | `ch10_inhibits.py` | 340.5 mm rail, 1.8 m/s |
| `P2_eject_2L_over_v` | 0.378 | s | `ch10_inhibits.py` |  |
| `P2_ratio_25ms` | 7.6 | x | `ch10_inhibits.py` |  |
| `P7_deploy_nom_3pct` | 1855.7 | s | `ch10_inhibits.py` |  |
| `P7_TX_nom_3pct` | 2783.5 | s | `ch10_inhibits.py` |  |
| `P7_2790_covers` | 3.23 | % | `ch10_inhibits.py` |  |
| `P6_interlock_s` | 604800 | s | `ch10_inhibits.py` |  |
| `battery_capacity_Ah` | 3.47 | Ah | `ch10_inhibits.py` | 100 Wh / 28.8 V |
| `CDS_RTC_10mA_60d_charge` | 14.4 | Ah | `ch10_inhibits.py` | 10 mA for 60 days |
| `CDS_RTC_10mA_60d_fraction` | 415.0 | % of capacity | `ch10_inhibits.py` |  |
| `I_allowed_3pct_60d` | 72.0 | uA | `ch10_inhibits.py` | X5 budget, all of it to the timer |
| `t_to_flat_at_10mA` | 14.5 | days | `ch10_inhibits.py` |  |

<!-- merged from analysis/NUMBERS_ch11.md -->
## V2 Chapter 11 numbers (verification for launch)

Run 2026-12-03, Python 3 with numpy, scipy, PyYAML; inputs read from `sim/configs/eosat1/` at the working-tree state of 2026-12-01. Labels: C calculated, A assumed, X extension. Every value below is printed by the script named; the chapter text quotes these values only.

### Inputs and assumptions
- [SXRPUG] Table 4-6 MPE breakpoints (20 0.01, 50 0.015, 700 0.015, 800 0.03, 925 0.03, 2000 0.00644 g2/Hz); GEVS workmanship (20 0.01, 80 0.04, 500 0.04, 2000 0.01); Tables 6-1/6-2; App. G mass tolerances +-15 % / +-1 %.
- `prop.yaml` masses (12.378 kg wet); [CDS14] 12.00 kg; [EXONOVA] 16.0 kg, CG guideline +-45/+-20/+-70 mm.
- A12: three load cells at 120 deg on r = 0.20 m, sigma_F = 0.05 N.

### Independent checks
- grms closed form vs `tools/testlevels` (5.568, 6.784 grms) and exact envelope 8.189 grms vs 20 001-point trapezoid 8.19 grms; published 5.57 (RPUG) and 6.8 (GEVS). Envelope 8.19 grms equals the series-baseline protoflight level.
- Worst margin -4.43 dB at 925 Hz (the baseline script now reports the same corner).
- CG sigma closed form 0.101 mm vs Monte Carlo 0.10 mm (200 000 draws).
- Mass by hand: 12.378 x 0.99 = 12.254; 16.0 - 12.502 = 3.498; 0.378/12.378 = 3.1 % (3.2 % of the 12.00 kg limit).
- VCD counts computed from the same REQS list that prints Table 11.2.

### Values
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

<!-- merged from analysis/NUMBERS_ch12.md -->
## V2 Chapter 12 — numbers log

Script: `analysis/ch12_campaign.py` (run 2026-12-03; Python 3, numpy, scipy, sgp4 2.27, PyYAML). Inputs from `sim/configs/eosat1/` unless stated. Every value below is printed by the script and matches the chapter text.

### Assumptions

- [ASSUMPTION A8-1, A8-2] storage drain from Chapter 8 (1 %/month self-discharge, 20 µA quiescent): 2.8 % in 60 days.
- [EXTENSION X7] campaign timeline; final charge through an access window at close-out (L-30).
- [ASSUMPTION] GSE charge current 1 A for an access-window recharge.
- Separation-SoC floor 84 % from `ch13_separation.py` (F.SoC_req_first[LEOP] = 83.3 %, rounded up).

### Values

| Key | Value | Unit | Inputs / note | Independent check |
|---|---|---|---|---|
| A.ship_day | -60 | d | X7 | Day count from X7 by hand |
| A.team_on_site_days | 26 | d | arrival L-56 to close-out L-30 | Day count from X7 by hand |
| A.closeout_to_launch | 30 | d | X7: dispenser handed over at L-30 | Day count from X7 by hand |
| A.ship_to_launch | 60 | d | X7 | Day count from X7 by hand |
| B.drain_60d | 2.8 | % SoC | Ch 8: self-discharge 1 %/month + 20 uA (A8-1, A8-2) | Ch 8 hand check 1.97 + 0.83 = 2.8 % |
| B.drain_rate | 0.0467 | %/day | linear | 2.8/60 |
| B.drain_power_equiv | 1.94 | mW | average power equivalent | dimensional: %/day x Wh |
| B.SoC_final[X5] | 90 | % | X5 as written | dimensional: %/day x Wh |
| B.SoC_final[DR09] | 93 | % | V2-DR-09 option 1 (92.8 % rounded up) | dimensional: %/day x Wh |
| B.SoC_sep_nominal[X5] | 88.6 | % | 30 days from close-out to launch | hand: 93 - 0.0467 x 30 = 91.6 |
| B.SoC_sep_60d[X5] | 87.2 | % | at the X5 storage limit | dimensional: %/day x Wh |
| B.SoC_sep_nominal[DR09] | 91.6 | % | 30 days from close-out to launch | hand: 93 - 0.0467 x 30 = 91.6 |
| B.SoC_sep_60d[DR09] | 90.2 | % | at the X5 storage limit | dimensional: %/day x Wh |
| C.SoC_floor_calc | 83.3 | % | ch13: battery-only to worst-case first Iqaluit/Troll pass |  |
| C.SoC_floor_rule | 84 | % | rounded up |  |
| C.days_to_floor[X5,x1] | 129 | d | storage days from a 90.0 % final charge to the 84 % floor, drain x1 | inverse scaling with drain multiplier (193/96/64) |
| C.days_to_floor[X5,x2] | 64 | d | storage days from a 90.0 % final charge to the 84 % floor, drain x2 | inverse scaling with drain multiplier (193/96/64) |
| C.days_to_floor[X5,x3] | 43 | d | storage days from a 90.0 % final charge to the 84 % floor, drain x3 | inverse scaling with drain multiplier (193/96/64) |
| C.days_to_floor[DR09,x1] | 193 | d | storage days from a 93 % final charge to the 84 % floor, drain x1 | inverse scaling with drain multiplier (193/96/64) |
| C.days_to_floor[DR09,x2] | 96 | d | storage days from a 93 % final charge to the 84 % floor, drain x2 | inverse scaling with drain multiplier (193/96/64) |
| C.days_to_floor[DR09,x3] | 64 | d | storage days from a 93 % final charge to the 84 % floor, drain x3 | inverse scaling with drain multiplier (193/96/64) |
| D.SoC_sep[X5,slip 14 d,x1] | 87.9 | % | storage 44 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| D.SoC_sep[X5,slip 14 d,x2] | 85.9 | % | storage 44 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| D.SoC_sep[X5,slip 45 d,x1] | 86.5 | % | storage 75 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| D.SoC_sep[X5,slip 45 d,x2] | 83 | % | storage 75 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| D.SoC_sep[X5,slip 75 d,x1] | 85.1 | % | storage 105 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| D.SoC_sep[X5,slip 75 d,x2] | 80.2 | % | storage 105 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| D.SoC_sep[X5,slip 100 d,x1] | 83.9 | % | storage 130 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| D.SoC_sep[X5,slip 100 d,x2] | 77.9 | % | storage 130 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| D.SoC_sep[DR09,slip 14 d,x1] | 90.9 | % | storage 44 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| D.SoC_sep[DR09,slip 14 d,x2] | 88.9 | % | storage 44 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| D.SoC_sep[DR09,slip 45 d,x1] | 89.5 | % | storage 75 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| D.SoC_sep[DR09,slip 45 d,x2] | 86 | % | storage 75 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| D.SoC_sep[DR09,slip 75 d,x1] | 88.1 | % | storage 105 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| D.SoC_sep[DR09,slip 75 d,x2] | 83.2 | % | storage 105 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| D.SoC_sep[DR09,slip 100 d,x1] | 86.9 | % | storage 130 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| D.SoC_sep[DR09,slip 100 d,x2] | 80.9 | % | storage 130 d | hand subtraction; D.check.E_lost_75d = 3.5 Wh |
| P4.drain_0p3mA | 0.24 | %/day | self-discharge (Ch 8) + 0.3 mA at 28.8 V | 0.3 mA x 28.8 V x 24 h = 0.207 Wh/d + 0.033 %/d self-discharge |
| P4.days_to_floor_0p3mA[DR09] | 37 | d | from 93 % |  |
| P4.uA_equiv_of_drain | 68 | uA | total drain expressed as an equivalent current |  |
| D.check.E_lost_75d | 3.5 | Wh | drain x 100 Wh x 75 d |  |
| E.recharge_energy[X5] | 6 | Wh | 84 % -> 90.0 % |  |
| E.recharge_time_1A[X5] | 0.22 | h | CC at 1 A, 28.8 V, charge efficiency 0.94; CV taper ignored | 9.0/(0.94 x 28.8) = 0.33 h |
| E.recharge_energy[DR09] | 9 | Wh | 84 % -> 93 % |  |
| E.recharge_time_1A[DR09] | 0.33 | h | CC at 1 A, 28.8 V, charge efficiency 0.94; CV taper ignored | 9.0/(0.94 x 28.8) = 0.33 h |

<!-- merged from analysis/NUMBERS_ch13.md -->
## V2 Chapter 13 — numbers log

Script: `analysis/ch13_separation.py` (run 2026-12-03; Python 3, numpy, scipy, sgp4 2.27, PyYAML). Inputs from `sim/configs/eosat1/` unless stated. Every value below is printed by the script and matches the chapter text.

### Assumptions

- [ASSUMPTION A5] ejection 1.5 m/s.
- [ASSUMPTION] a pass is usable for LEOP-001 if at least 4 min remain after transmitter enable.
- Separation at `orbit.yaml t0_epoch` for the single-epoch case; 288 separation times every 5 min over one day for the sweep.
- [EXTENSION X8] first RF 45.0 min; [EXTENSION X9] receiver on at 30.5 min (nothing powered during the timer).
- Worst eclipse fraction 0.372 (O1 NUMBER_LOG).

### Values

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

<!-- merged from analysis/NUMBERS_ch14.md -->
## V2 Chapter 14 — numbers log

Script: `analysis/ch14_registration.py` (run 2026-12-03; Python 3, numpy, scipy, sgp4 2.27, PyYAML). Inputs from `sim/configs/eosat1/` unless stated. Every value below is printed by the script and matches the chapter text.

### Assumptions

- Heights above the 6378.137 km equatorial radius.
- [ASSUMPTION] ISED application at L-12 months; provider document deadline L-90 d; debris assessment L-180 d; CDR at L-285 d.
- Launch service agreement at L-15 months from Chapter 6.
- Residual lifetimes and natural decay quoted from `prop.yaml` comments (S5/L2 own them).

### Values

| Key | Value | Unit | Inputs / note | Independent check |
|---|---|---|---|---|
| A.EOSAT1.nodal_period_sgp4 | 94.55 | min | mean interval between ascending nodes, SGP4, 1 day |  |
| A.EOSAT1.period_from_n | 94.49 | min | 1440 / mean motion (TLE) |  |
| A.EOSAT1.nodal_period_J2_kozai_n | 94.61 | min | first-order J2 draconitic period, TLE n taken as the unperturbed mean motion (approximate check) |  |
| A.EOSAT1.nodal_period_secular | 94.55 | min | 2 pi /(Mdot + argp-dot), SGP4 secular rates (check, no periodic terms) |  |
| A.EOSAT1.inclination | 97.39 | deg | TLE |  |
| A.EOSAT1.apogee_sgp4 | 502 | km | max |r| - 6378.137 over 1 day (SGP4 osculating) |  |
| A.EOSAT1.perigee_sgp4 | 485.5 | km | min |r| - 6378.137 over 1 day (SGP4 osculating) |  |
| A.EOSAT1.apogee_mean_elem | 494.6 | km | a(1+e) - Re, Kepler a, TLE e |  |
| A.EOSAT1.perigee_mean_elem | 493 | km | a(1-e) - Re |  |
| A.EOSAT1.mean_radius_minus_6371 | 502.4 | km | mean |r| - 6371 km (spherical-Earth convention of orbit.yaml) |  |
| A.EOSAT1.mean_geodetic_alt | 505.8 | km | WGS-84 geodetic height averaged over 1 day (series baseline: 505.8 km) |  |
| A.EOSAT1.geodetic_alt_range | [495.9, 523.0] | km | min / max |  |
| B.disposal_dv[Re=6371.0] | 34.4 | m/s | prop.yaml formula, retrograde at r1 | small-burn approximation 34.0 m/s; prop.yaml 34.3 m/s |
| B.disposal_dv[Re=6378.137] | 34.3 | m/s | prop.yaml formula, retrograde at r1 | small-burn approximation 34.0 m/s; prop.yaml 34.3 m/s |
| B.disposal_dv_linear | 34 | m/s | dv ~ (v/4) * (ra - rp)/a for a small perigee drop (check) |  |
| B.disposal_dv_config | 34.3 | m/s | prop.yaml comment |  |
| B.residual_life_solmin | 4.2 | yr | prop.yaml comment (513 x 390 km, CIRA-72 x 0.35) |  |
| B.residual_life_sustained_F70 | 7.2 | yr | prop.yaml comment, NRLMSIS 2.1 sustained F10.7 = 70 |  |
| B.natural_decay_solmin | 14.2 | yr | prop.yaml comment, no disposal burn |  |
| C.RSSSA_decision_window | 180 | d | RSSSR s. 7 | dates added back from launch; RSSSR s.7, s.22; ISED N2 cl. 9 |
| C.ISED_operational | 60 | d before launch | N2 cl. 9 | dates added back from launch; RSSSR s.7, s.22; ISED N2 cl. 9 |
| C.RSSSA_launch_report | 45 | d before launch | RSSSR s. 22(1) | dates added back from launch; RSSSR s.7, s.22; ISED N2 cl. 9 |
| C.RSSSA_post_report | 21 | d after operational | RSSSR s. 23(1) | dates added back from launch; RSSSR s.7, s.22; ISED N2 cl. 9 |
| C.ISED_LEO_disposal | 5 | yr | N2 cl. 15: LEO NGSO re-entry no later than 5 years after end of life, >= 90 % success | dates added back from launch; RSSSR s.7, s.22; ISED N2 cl. 9 |
| C.ISED_decom_notice | 6 | months | N2 cl. 19.3 | dates added back from launch; RSSSR s.7, s.22; ISED N2 cl. 9 |
| C.RSSSA_latest_complete_application | -225 | d | licence must exist to file the s.22 launch report at L-45; s.7 decision window 180 d | dates added back from launch; RSSSR s.7, s.22; ISED N2 cl. 9 |
| C.RSSSA_latest_months | 7.4 | months before launch |  | dates added back from launch; RSSSR s.7, s.22; ISED N2 cl. 9 |
| A.EOSAT1.nodal_minus_1440_over_n | 3.6 | s | nodal period - 1440/n |  |
| A.P1.nodal_period_sgp4 | 92.84 | min | mean interval between ascending nodes, SGP4, 1 day |  |
| A.P1.period_from_n | 92.9 | min | 1440 / mean motion (TLE) |  |
| A.P1.nodal_period_J2_kozai_n | 92.83 | min | first-order J2 draconitic period, TLE n taken as the unperturbed mean motion (approximate check) |  |
| A.P1.nodal_period_secular | 92.84 | min | 2 pi /(Mdot + argp-dot), SGP4 secular rates (check, no periodic terms) |  |
| A.P1.inclination | 51.64 | deg | TLE |  |
| A.P1.apogee_sgp4 | 424.1 | km | max |r| - 6378.137 over 1 day (SGP4 osculating) |  |
| A.P1.perigee_sgp4 | 407.4 | km | min |r| - 6378.137 over 1 day (SGP4 osculating) |  |
| A.P1.apogee_mean_elem | 420.1 | km | a(1+e) - Re, Kepler a, TLE e |  |
| A.P1.perigee_mean_elem | 413.3 | km | a(1-e) - Re |  |
| A.P1.mean_radius_minus_6371 | 423.4 | km | mean |r| - 6371 km (spherical-Earth convention of orbit.yaml) |  |
| P7.RSSSA_complete | 2027-01-19 | date | L-225 d for launch 2027-09-01 | calendar arithmetic (datetime) |
| P7.ISED_operational | 2027-07-03 | date | L-60 d for launch 2027-09-01 | calendar arithmetic (datetime) |
| P7.RSSSA_launch_report | 2027-07-18 | date | L-45 d for launch 2027-09-01 | calendar arithmetic (datetime) |

<!-- merged from analysis/NUMBERS_appendices.md -->
## V2 Appendices A, C, D — numbers log

Scripts: `analysis/appA_icd.py` (ICD and compliance matrix, from `ch05_icd.py` and `ch02_users_guide.py`), `analysis/appC_checks.py` (derivation checks), `analysis/appD_validation.py` (validation cases). Run 2026-12-03.

### Appendix C

| Key | Value | Unit | Note |
|---|---|---|---|
| C1.ode_residual_max | 5.05e-10 | m/s^2 | finite-difference residual of the CW ODEs (should be ~0) |
| C1.closed_vs_numeric | 0.0 | m | position difference at 5000 s, closed form vs numerical CW |
| C2.E_isentropic_N2 | 862 | J | H2d gives 863 J from unrounded p and V |
| C2.E_isentropic_He | 628 | J | H2d gives 628 J |
| C2.E_vacuum_N2 | 1439 | J | pa -> 0 limit |
| C2.E_isen_N2_pa_1e-4 | 1438 | J | isentropic with pa = 1e-4 Pa approaches the vacuum limit |
| C2.E_isothermal | 1842 | J | g -> 1 limit |
| C2.E_isen_g_1.0001 | 1842 | J | approaches the isothermal value |
| C3.flat_0.04 | 8.899 | grms | sqrt(0.04 x 1980) = 8.899 |
| C3.slope_minus1_closed | 3.0349 | grms | a1 f1 ln(f2/f1) branch |
| C3.slope_minus1_trap | 3.0349 | grms | trapezoid on log grid |
| C3.MPE_closed | 5.568 | grms | SXRPUG 5.57 |
| C3.MPE_trap | 5.568 | grms |  |
| C4.box[unit cube] | 0.9999 | - | Monte Carlo mean projected area / (A/4); A = 6.0000 |
| C4.box[EOSAT-1 bus 0.100x0.226x0.366 m] | 1.0003 | - | Monte Carlo mean projected area / (A/4); A = 0.2838 |
| C4.one_sided_plate | 0.2496 | - | mean of max(cos theta, 0) over the sphere; exact 1/4 |
| C4.MC_std_error | 0.00051 | - |  |

### Appendix D

| Module | Case | Expected | Obtained | Tolerance | Pass |
|---|---|---|---|---|---|
| dispenser | EOSAT-1 margin to CDS Rev 14.1 6U (12.00 kg) | -0.378 | -0.378 | 0.005 kg | True |
| dispenser | EOSAT-1 margin to EXOpod Nova 6UXL (16.0 kg) | 3.622 | 3.622 | 0.005 kg | True |
| dispenser | EOSAT-1 margin to J-SSOD W6U, 366.0 mm (10.8 kg) | -1.578 | -1.578 | 0.005 kg | True |
| dispenser | J-SSOD W6U 366.0 mm limit from the 115 kg/m2 ballistic number, truncated | 10.8 | 10.8 | 0.001 kg | True |
| dispenser | Z length minus 6UXL rail (365.9 mm), within +-0.5 mm | 0.1 | 0.1 | 0.05 mm | True |
| dispenser | CG offset in EOSAT-1 Y (5.1 mm) against the mapped +-45 mm box, utilisation | 11.3 | 11.3 | 0.05 % | True |
| pressure | Blowdown end pressure reproduces prop.yaml 9.33 bar | 9.33 | 9.33 | 0.005 bar | True |
| pressure | Isentropic energy below the expansion-to-vacuum bound pV/(g-1) | 1.0 | 1.0 | 0.0 - | True |
| pressure | Isentropic energy below the isothermal bound pV ln(p/pa) | 1.0 | 1.0 | 0.0 - | True |
| pressure | RPUG Table 5-7 threshold logic on three cases | 3 | 3 | 0 cases | True |
| pressure | Load pressure giving MEOP = 100 psid at 50 degC | 7.0 | 7.0 | 0.05 bar abs | True |
| sepgeo | CW vs two-body, along-track 1.5 m/s at 45 min, relative difference | 0.0 | 0.032 | 0.1 % | True |
| sepgeo | Along-track drift per orbit = 6 pi dv / n (two-body check) | 25.51 | 25.53 | 0.05 km | True |
| sepgeo | Period change per m/s against O1 ch. 14 (2.2 s) | 2.2 | 2.23 | 0.05 s | True |
| sepgeo | Radial impulse: return after one period (two-body minimum range) | 0.0 | 2.5 | 3.0 m | True |
| sepgeo | Pass list vs simulator propagator (max AOS difference, 12 h) | 0.0 | 12 | 20.0 s | True |
| levels | SpaceX RPUG v11 MPE overall level | 5.57 | 5.568 | 0.005 grms | True |
| levels | GEVS workmanship overall level | 6.8 | 6.784 | 0.05 grms | True |
| levels | Protoflight envelope (MPE + 3 dB with GEVS workmanship minimum) | 8.19 | 8.189 | 0.005 grms | True |
| levels | Own log-log integration of the MPE (baseline script) | 5.57 | 5.57 | 0.005 grms | True |
| levels | Closed form vs trapezoid, same MPE | 5.57 | 5.57 | 0.01 grms | True |

### Appendix A

ICD lines 36; status {'value': 22, 'TBC': 11, 'TBD': 2, 'non-compliant': 1}; compliance-matrix lines 20. Lines changed from Chapter 5:

- Centre of gravity (stowed, wet): TBD / TBD → 0.0 / -5.1 / 0.4 / TBC (Ch 4 analysis value)
- Stowed protrusions (wings, UHF dipole): TBD / TBD → wings 14.85 beyond the +-Y rail planes; dipole TBD / TBC (V2-DR-05) (Ch 4 analysis value)
- SoC at final charge / at separation: TBC / 90 / TBC → 93 / 90 / TBC (V2-DR-09) (final charge 93 % for 90 % at separation after 60 d)
- Charging through the dispenser: none / value → access windows only, by a person (no umbilical) / value (Ch 12 campaign)
- First RF emission after separation: 31.67 / non-compliant (V2-DR-16), unchanged; source now names the Ch 10 timer analysis

## 2026-12-15 — values added or corrected from the GenCube review

Computed values are in the blocks above (H1, Chapter 1, Chapter 3, Chapter 4, Chapter 11, Appendix D), regenerated
from the scripts on this date. The table below lists quoted values with their source and reading status. "Extracted"
means read by text extraction for the GenCube research (files 03, 04, 11) and not yet checked against the PDF;
"direct" means read from the PDF itself (file 14).

| ID | Quantity | Value | Source | Status | Used in |
|---|---|---|---|---|---|
| Q-01 | J-SSOD W6U mass limit at 340.5 mm / 366.0 mm | 10.2 / 10.8 kg | JAXA JX-ESPC-101133-E Rev E, clause 2.1.5(1) | direct | Ch 1, Ch 4, H1d, Appendix D |
| Q-02 | J-SSOD ballistic-number limit | 115 kg/m², Cd 2, mean of three face areas | same, clause 2.1.5(2) | direct | Ch 4 Table 4.2 note; baseline check |
| Q-03 | CDS Rev 14.1 rail length, 6U and 12U / 3U | 366.0 / 340.5 mm | CDS Rev 14.1 Appendix B drawings CDS-14-007, -008, -004 | direct (rendered pages) | Ch 4 §4.2.3, §4.9 |
| Q-04 | Exolaunch rail length names | 340.5 mm "6U", 365.9 mm "6UXL" | EXOpod Nova User Manual Rev 1.2, Table 1 | direct | Ch 4 |
| Q-05 | CSD tab length, 3U/6U/12U | 361 to 366 mm | PSC 2002367 Rev F, parameter table | direct | Ch 4 §4.3 |
| Q-06 | NRCSD mass 1U / 2U / 3U; double-wide 6U | 2.40 / 3.60 / 4.80 kg; 12.0 kg | NR-NRCSD-S0003; NR-NRCSD-S0002 Rev A | extracted; S0002 through a stored copy | Ch 4 Table 4.4 |
| Q-07 | NRCSD rail edge radius; double-wide 6U rail length | 0.5 ± 0.1 mm; 366 mm +0/−65 | same | extracted | Table 4.4 |
| Q-08 | NRCSD random test, soft-stowed / hard-mounted | 5.76 / 9.47 grms, 60 s per axis | NR-NRCSD-S0003 | extracted | Table 4.4 |
| Q-09 | J-SSOD random test by cargo vehicle | 2.44 to 4.05 grms, 60 s per axis | JX-ESPC-101133-E | extracted (grms only) | Table 4.4 |
| Q-10 | Nanoracks safety data packages | L-10, L-7, L-4 months | NR-NRCSD-S0003 template schedule | extracted | Table 4.4 |
| Q-11 | JSC 20793 propagation trigger | 80 Wh | JSC 20793 Rev D §5.1.5.1 | extracted | Ch 4 §4.4.1 |
| Q-12 | 6U specification ceiling on stored chemical energy | 100 Wh | CP-6UCDS-1.0 §3.1.5 | extracted; to be read and confirmed with the launch provider | Ch 7, Ch 8, V2-DR-21 |
| Q-13 | Battery energy by S3's arithmetic | 3.5 Ah × 28.8 V = 100.8 Wh; 0.8 Wh over | S3 Chapter 6; owner ruling 5 of 15 December 2026 | arithmetic | Ch 8, V2-DR-21 |
| Q-14 | Catalogue lead times, structure / electric thruster | 4 to 6 weeks / 16 weeks | CubeSatShop product pages, stored copies of unknown date | extracted; indicative only | Ch 6 §6.6.4 |
| Q-15 | ISED application: latest date / ITU-preferred plan | 186 / 547 days before launch | L1 §1.6 | cross-volume | Ch 14, Appendix B |
| Q-16 | Environmental verification report date in the guide | L-2 months | SpaceX guide v11 Table G-3 | extracted; to be confirmed | Appendix B |
| Q-17 | EOSAT-1 against the Nanoracks double-wide limit | 12.378 − 12.0 = 0.378 kg over | H1a; Q-06 | arithmetic | Ch 4 §4.4.1 |
