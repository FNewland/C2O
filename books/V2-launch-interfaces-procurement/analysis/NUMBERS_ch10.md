# V2 Chapter 10 numbers (inhibits, switches and timers)

Run 2026-12-03, Python 3 with numpy, scipy, PyYAML; inputs read from `sim/configs/eosat1/` at the working-tree state of 2026-12-01. Labels: C calculated, A assumed, X extension. Every value below is printed by the script named; the chapter text quotes these values only.

## Inputs and assumptions
- `simulation.yaml` phases.separation_timer_s 1800; `manual/09_leop.md` 3.1 durations 30/60/10 s; `ttc.yaml` beacon.rf_power_w 1.0, pa_low/nominal/max 1/2/5 W, sc_gain_dbi 3.0, dl_freq_mhz 2200.0, HIGH tier 128 kbps QPSK RS; `eps.yaml` battery capacity 100 Wh.
- A5 ejection 1.5 m/s; A10 contact bounce <= 10 ms (switch datasheet to replace); A11 timer tolerance cases 0.1/1/2/5 %; X5 3 % SoC over 60 days; 28.8 V nominal (8S x 3.6 V).
- [SXRPUG] Table 4-10 (interpolated: log EIRP, linear velocity); [EXONOVA] 6UXL rail 365.9 mm.

## Independent checks
- Cut-set code: series chain gives one cut set of order m; a parallel pair doubles the count at equal order; one command over two valves lowers the order by one (rows PROP_* in the table).
- Timeline by hand: 1800 + 100 = 1900 s = 31.67 min; 2700 - 1900 = 800 s = 13.33 min.
- Simulator (`ch10_sim_timeline.py`, `ch10_sim_timeline.json`): phase 1 -> 2 at 1800 s and 2 -> 3 at 1805 s, matching the config; beacon_active = 1 from 840 s to 1640 s in phase 1 (800 s, 5 s resolution) -> finding V2-DR-17.
- Interpolation reproduces table entries at grid points (1 W and 10 W at 1.0 m/s: 6 s and 18 s).
- Quiescent: 0.010 A x 1440 h = 14.4 Ah against 3.47 Ah by hand.

## Values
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
