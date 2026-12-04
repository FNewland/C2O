# NUMBERS — Chapter 2 (V2)
Script(s): `analysis/ch02_users_guide.py`; run 2026-12-03 (Python 3.13, numpy, scipy, PyYAML); inputs read from `sim/configs/eosat1/` working tree. Labels follow the volume NUMBERS.md (C calculated, A assumed). Every value below is printed by the script; the chapter text quotes them.
Assumptions: separation velocity 1.5 m/s (A5); S-band occupied bandwidth 100 kHz at HIGH tier (ttc.yaml comment); wings T+2 h earliest and NOMINAL T+48-72 h (manual/09_leop.md); MEOP method and A2/A3/X3 as NUMBERS H2.
Independent checks: Table 4-10 rows reduce to a near-constant stand-off v x delay = 5.5-6.0 m at 1 W, so linear interpolation between rows is physically reasonable; MEOP/proof/burst reproduce NUMBERS H2c/H2f; first RF 31.67 min reproduces H4b; hard-body radius: bus half-diagonal 221 mm is the stowed limiting case.

## Output of `ch02_results.json`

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
