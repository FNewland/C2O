# S6 Chapter 9 — Number log (Time and clocks)

Scripts, run 2026-12-01 against the working tree of `sim/configs/eosat1/`:

- `analysis/ch09_clock_budget.py` → `ch09_clock_budget_output.txt`, `results_ch09_clock.json`
- `analysis/ch09_cuc.py` → `ch09_cuc_output.txt`, `results_ch09_cuc.json`

Rerun: `python3 books/S6-onboard-computers-fpgas/analysis/ch09_clock_budget.py; python3 books/S6-onboard-computers-fpgas/analysis/ch09_cuc.py`

Labels: C calculated from configuration; M manual; X extension; A assumption.

## Inputs and assumptions

| ID | Input | Value | Source | Label |
|---|---|---|---|---|
| — | Oscillator offset nominal / σ / failure | 12 / 4 / 500 ppm | `obdh.yaml` (E7) | C |
| — | Clock-event threshold | 1.0 s | `obdh.yaml clock_jump_event_threshold_s` | C |
| — | SAFE_BOOT jump rule | 5 s | manual 12 §7 | M |
| — | `time_since_sync_s` limits | 12 h yellow, 24 h red | manual 12 §4 | M |
| — | Altitude, Earth radius | 513 km, 6 371 km | `orbit.yaml` | C |
| — | Pixel pitch, focal length | 5.5 µm, 84.5 mm | `payload.yaml` | C |
| — | CUC format, epoch | 4 + 2 octets, 2000-01-01T12:00:00 | manual 12 §3, `mission.yaml` | C |
| — | T-0 | 2026-08-20T12:00:00Z | `orbit.yaml t0_epoch` | C |
| — | Leap seconds 2006, 2009, 2012-07, 2015-07, 2017; TAI−UTC 32 s (2000), 37 s (after 2017) | — | [BIPM-LEAPTAB] (SOURCES_ch09.md) | C |
| A9.1 | Ground time-correlation error | 10 ms | [ASSUMPTION: EOSAT-1 ground segment; replace with MCS correlation accuracy] | A |
| A9.2 | GPS PPS error | 1 µs | [ASSUMPTION: receiver not selected] | A |
| A9.3 | Software time-stamping latency uncertainty | 1 ms | [ASSUMPTION: image line stamped on an interrupt] | A |
| A9.4 | Earth rotation neglected in ground-track speed | — | [ASSUMPTION: changes speed by < 7 % at 97.4° inclination] | A |
| A9.5 | Allan-deviation noise levels (TCXO 1e-9 white FM, 2e-11 RWFM, 1e-9/day drift; OCXO 1e-11, 2e-13, 1e-10/day; CSAC 3e-10, 1e-13, 1e-11/day) | — | [ASSUMPTION: illustrative, Figure 9.1 only] | A |
| A9.6 | TCXO ageing for the offset-vs-ageing comparison | 1e-9 per day | [ASSUMPTION: illustrative] | A |

## Results

| Quantity | Value | Unit | Script key | Independent check | Result |
|---|---|---|---|---|---|
| Drift, nominal | 1.0368 (1.04) | s/day | drift_nominal_s_per_day | Stepping `obc += dt(1+ppm·1e-6)` 86 400 times: 1.0368; S6 H1a | pass |
| Drift, ±2σ | 0.3456 to 1.728 | s/day | drift_2sig_* | Linear in ppm; brackets nominal; S6 H1b | pass |
| Drift, failed | 43.2 | s/day | drift_fail_s_per_day | manual 12 §5 "~43 s/day" | pass |
| Failed / nominal | 41.67 | – | fail_over_nominal | 500/12 | pass |
| Time to 1 s: nominal / +2σ / −2σ / failed | 23.15 h / 13.89 h / 69.44 h / 33.33 min | – | t_to_1s_* | 1 s / (ppm·1e-6); S6 H1d | pass |
| Offset at 12 h and 24 h since sync | 0.5184 / 1.0368 | s | offset_at_yellow_s / red | Linear | pass |
| Offset after 3 days / 10 min | 3.1104 s / 7.2 ms | – | offset_3day_s / offset_10min_s | manual 12 §5 example "3 s after 3 days" | pass |
| Offset after 8 h at +2σ | 0.576 | s | offset_8h_2sig_hi_s | 20e-6 × 28 800 | pass |
| Holdover to 100 ms: nominal / +2σ | 2.315 / 1.389 | h | holdover_100ms_* | 0.1/y | pass |
| Free-run time to 5 s jump: nominal / +2σ / failed | 4.823 d / 2.894 d / 2.778 h | – | t_safeboot_* | 5/y | pass |
| Frequency-estimate error, 2 points 24 h apart, 10 ms each | 0.1637 | ppm | rate_est_err_ppm_24h | √2·σ/Δt; dimensional | pass |
| Orbital speed / ground-track speed | 7.609 / 7.042 | km/s | v_orbit_km_s / v_ground_km_s | payload.yaml comment: v_ground 7.06 km/s at 513 km (different R_E) | pass (0.3 %) |
| GSD | 33.39 | m | gsd_m | payload.yaml comment: 33.4 m at 513 km | pass |
| Clock error per GSD | 4.741 | ms | t_per_gsd_ms | GSD / v_ground | pass |
| Holdover to 1 GSD at 12 ppm | 395.1 | s | holdover_1gsd_s | 4.741 ms / 12e-6 | pass |
| Slant range at 5° / light time | 2 110.8 km / 7.041 ms | – | slant_range_5deg_km / light_time_5deg_ms | Law of cosines gives 2 110.84 km | pass |
| Light time at zenith | 1.711 | ms | light_time_zenith_ms | 513 km / c | pass |
| Budget, GPS-disciplined | 1.009 ms → 7.10 m (0.21 GSD) | – | budget_gps_disciplined | Linear sum of terms; dimensional | pass |
| Budget, GPS holdover 10 min | 8.209 ms → 57.8 m (1.73 GSD) | – | budget_gps_holdover_10min | > 1 GSD consistent with 395 s holdover limit | pass |
| Budget, ground set 8 h | 356.6 ms → 2 511 m (75 GSD) | – | budget_ground_8h | — | pass |
| Budget, ground set 24 h | 1 048 ms → 7 379 m (221 GSD) | – | budget_ground_24h | — | pass |
| Ground post-correction residual / budget | 17.07 ms; 18.08 ms → 127 m (3.8 GSD) | – | postcorr_residual_ms / budget_ground_postcorrected | 10 ms + 0.164 ppm × 12 h | pass |
| Strip start shift, tag 1 day after correlation | 7.301 | km | strip_early_km_1day | 1.0368 s × 7.042 km/s | pass |
| Timeline offset at 30 h / 66 h | 1.305 / 1.037 | s | timeline_offset_* | 10 ms + 12e-6 × 30 h; 12e-6 × 24 h | pass |
| CUC 4+2 resolution | 15.259 | µs | res_4p2_us | S6 H2a | pass |
| CUC 4-octet span / rollover | 136.10 yr / 2136-02-07 | – | span_4_years / wrap_4p2 | S6 H2b | pass |
| CUC 3+1: resolution / span / rollover | 3.906 ms / 194.18 d / 2000-07-13 | – | field_table | 2^-8, 2^24 s | pass |
| CUC 4+3 resolution | 59.60 | ns | res_4p3_ns | 2^-24 s | pass |
| CUC 2-octet coarse span | 18.20 | h | span_2_hours | 65 536 s | pass |
| P-field 4+2 agency / 1958 epoch | 0x2E / 0x1E | – | pfield_* | Bit layout per CCSDS 301.0-B-4 §3.2 | pass |
| WE9.1 coarse / fine / octets | 840 499 200 / 16 384 / 32 19 00 00 40 00 | – | example_* | Round-trip error 0; `struct.pack('>IH')` agrees | pass |
| Problem 9.5 decode 3A 1B 2C 4D 80 00 | 974 859 341 s → 2030-11-22T14:15:41.5 | – | dump_* | Hand: 0x3A1B2C4D = 974 859 341; 0x8000 = 0.5 s | pass |
| Leap seconds epoch → T-0 / TAI count at T-0 | 5 / 840 499 205 s | – | leaps_epoch_to_t0 / elapsed_si_s | TAI−UTC 37 − 32 = 5 | pass |
| TT − UTC at J2000 | 64.184 | s | tt_minus_tai + tai_minus_utc_2000 | J2000.0 = 11:58:55.816 UTC | pass |
| ADEV white-FM check: σ(1 s) / slope | 9.96e-10 / −0.5001 | – | adev_whitefm_* | Expected 1e-9 / −0.5 | pass |
| ADEV drift check ratio | 1.0000 | – | adev_drift_ratio | σ = Dτ/√2 | pass |
| Offset vs ageing term after 1 d / 30 d | 1.0368 s vs 43.2 µs / 31.10 s vs 38.88 ms | – | x_offset_* / x_ageing_* | y0T vs DT²/2 | pass |
| Problem 9.2 offset after 3 days at +2σ | 5.184 | s | p2_offset_3day_2sig_s | 20e-6 × 259 200 | pass |
| Problem 9.7 rate / uncertainty | 312.5 / 1.964 | ppm | p7_rate_ppm / p7_rate_unc_ppm | 2.25 s / 7 200 s | pass |
| Problem 9.8 jump of first sync after reboot at T-0 | 26.63 | yr | p8_jump_years | 840 499 200 s / Julian year | pass |
