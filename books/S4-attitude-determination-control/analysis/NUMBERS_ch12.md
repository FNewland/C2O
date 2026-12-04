# S4 Chapter 12 — Number log

Scripts `ch12_mode_fdir.py` and `ch12_sim_fdir.py` (the ST cases rerun with `ch12_sim_fdir.py st` after the FINE-retry change), run 2026-12-01.

| Quantity | Value | Unit | Script / inputs | Independent check |
|---|---|---|---|---|
| Mode powers, dwells, pointing σ | Table 12.1 | — | aocs_mode_codes.yaml, aocs.yaml [config] | Same as `_MODE_POWER_W` etc. in code |
| AOCS energy per orbit: COARSE_SUN / NOMINAL / FINE | 6.30 / 14.17 / 23.62 | Wh | power × 5669 s | — |
| Array loss at 15° | 3.4 % | — | 1 − cos 15° | — |
| Rate-limited time above 5° from 120° / 166° / 180° | 230 / 322 / 350 | s | (φ − 5°)/0.5 °/s | Simulator below |
| Simulator acquisition: < 5° and < 0.1° from 120°, 166°, 175° | 249/328; 342/421; 360/439 | s | seed 7, NOMINAL | fdir.yaml comment (~4 min for 120°) |
| Margin to 420 s persistence from 175° / 166° | 60 / 78 | s | — | — |
| False alarms per day, 3σ, τ_c 10 s, persistence 1/5/10/30 s | 226.15 / 8.21 / 0.43 / none in 4.6 days | day⁻¹ | Gauss–Markov simulation, 400 000 s, seed 1 | Monotonic, steep beyond τ_c |
| DETUMBLE commanded, magnetometer failed | refused, DETUMBLE_NO_MAG (0x0A20) | — | ch12_sim_fdir.py | Manual §2.1.1 |
| Mag fails at 300 s in DETUMBLE from 3 °/s: rate at 300 s and 1500 s; healthy at 1500 s | 1.38, 1.39; 0.60 | ° s⁻¹ | seed 8 | — |
| DESAT with mag failed: accepted; |h| | yes; 19.89 → 7.79 mN m s in 1500 s | — | — | Contradicts manual (finding) |
| COARSE_SUN on wheels, no ST, seeds 9/10: sunlit mean, max; eclipse knowledge max; error at eclipse exit (healthy mag) | 2.2°, 6.5°; 48.0°/17.8°; 154.0°/82.2° | — | 1.25 orbits | — |
| Same with mag failed | 2.0°, 6.5°/6.4°; 180° (ceiling); 4.1°/4.1° | — | — | — |
| Momentum of 1.39 °/s about X (stowed) | 4.4 | mN m s | 0.180 × 0.0243 rad/s | Within one wheel's 30 mN m s |
| ST runs (two orbits, β −20.8°): 15° ST1; 45° ST1; 45° ST2 | ST1 blind 0.0/22.8/22.3 %; eclipse 36.9 %; FINE 62.7/39.0/62.7 %; NOMINAL 0.5/24.2/0.5 %; knowledge max 0.014/7.80/0.014°; pointing max 0.079/1.75/0.071° | — | exclusion set at run time [EXTENSION E4] | Closed form 22.7 % (H7) |
| TRIAD knowledge 3σ | 7.80 | deg | 3√3 × 1.5° | Equals simulator value |
| Debris CSV: rows, channels; impact; tumble jump; recovery; τ_cmd X vs Y (20 s); |h_x| change; |h_y| max in 60 s; second SAFE | 16 001, 38; 3000 s; 0.084 → 1.851 °/s; 5180 s; 73.5 vs 2.72 mN m; 10.2 → 20.2 mN m s; 25.8 mN m s; 5247 s | — | sim/ADCS_failure_sim CSV read as data | Scenario config: X gain ×10 |
| Largest tumble step and end rate in the CSV | 7.51 → 25.66 °/s at 5219 s; 3.21 °/s | — | — | — |
