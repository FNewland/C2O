# S4 Chapter 10 — Number log

Scripts run 2026-12-01 (environment as NUMBERS_ch09.md). Simulator runs: `ch10_sim_loop.py` (seed 5, β −20.8°, start phase −60°, NOMINAL settled 1200 s with ST1).

| Quantity | Value | Unit | Script | Inputs | Independent check |
|---|---|---|---|---|---|
| NOMINAL gains X/Y/Z (configured formula) | Kp 5.76e-4, 4.80e-4, 1.92e-4; Kd 1.01e-2, 8.40e-3, 3.36e-3 | N m rad⁻¹; N m s rad⁻¹ | ch10_loop_design.py | ω_n 0.040, ζ 0.70 [config]; stowed inertia [config] | Same formula as _pd_torque |
| FINE gains X/Y/Z | Kp 2.30e-3, 1.92e-3, 7.68e-4; Kd 2.16e-2, 1.80e-2, 7.20e-3 | as above | ch10_loop_design.py | 0.080, 0.75 | — |
| SLEW, DESAT gains | see script output | — | ch10_loop_design.py | — | — |
| Effective loop (error = 2 q_v): ω_eff, ζ_eff per mode | NOMINAL 0.0566, 0.495; FINE 0.1131, 0.530; SLEW 0.0849, 0.636; DESAT 0.0283, 0.495 | rad s⁻¹; — | ch10_loop_design.py | √2 ω_n, ζ/√2 | Simulator kick test (below) |
| Effective frequency NOMINAL / FINE | 9.00 / 18.01 | mHz | ch10_loop_design.py | — | — |
| Overshoot intended / actual | NOMINAL 4.6/16.7 %; FINE 2.8/14.0 %; SLEW 0.2/7.5 %; DESAT 4.6/16.7 % | — | ch10_loop_design.py | exp(−πζ/√(1−ζ²)) | — |
| 2 % settling | 143, 67, 74, 286 | s | ch10_loop_design.py | 4/(ζω_n) | Unchanged by the factor (ζ_eff ω_eff = ζ ω_n) |
| Crossover; PM no delay / 0.75 s; delay margin | NOMINAL 0.0716, 51.4/48.3°, 11.8 s; FINE 0.1479, 54.2/47.9°, 5.6 s; SLEW 0.1229, 61.5/56.2°, 8.0 s; DESAT 0.0358, 51.4/49.9°, 24.3 s | — | ch10_loop_design.py | T_d 0.75 s [calculated: 1 s hold/2 + 0.5 s step/2] | PM₀ = arctan(K_d ω_c/K_p) increases with ζ; phase loss ω_c T_d (FINE 6.4°) |
| Simulator rate kick 0.05 °/s about Y: peaks; ratio; ζ; ω_n | 0.4575° at 20 s, −0.0727° at 82 s; 0.159; 0.505; 0.0587 rad s⁻¹ | — | ch10_sim_loop.py | NOMINAL | Effective loop 0.495, 0.0566 (2 %, 4 %) |
| Disturbance offset θ = T/Kp about Y, NOMINAL (RSS / aero) | 0.0773 / 0.0273 | deg | ch10_loop_design.py | T 6.48e-7, 2.29e-7 N m (H3) | — |
| FINE offset (RSS / aero) | 0.0193 / 0.0068 | deg | ch10_loop_design.py | — | — |
| Simulator NOMINAL with FF: mean X/Y/Z; mean total; max | −0.0287/−0.0411/−0.0501; 0.0714; 0.0874 | deg | ch10_sim_loop.py | 600 s | Offset size above + misalignment |
| Lag without rate FF, ζn/ω_n: NOMINAL / FINE / SLEW / DESAT | 1.107 / 0.593 / 0.949 / 2.213 | deg | ch10_loop_design.py | n 1.1037e-3 | Simulator NOMINAL 1.152° (+4 %) |
| Error saturation ω_cap ζ/ω_n: NOMINAL/FINE/SLEW/DESAT | 8.75 / 4.69 / 7.50 / 17.50 | deg | ch10_loop_design.py | ω_cap 0.5 °/s [config default slew_rate_dps] | — |
| 120° acquisition, linear model: unsaturated peak rate, time to 0.1°; saturated peak, time to 0.1° | 3.73 °/s, 42 s; 0.500 °/s, 261 s | — | ch10_loop_design.py | NOMINAL, Y axis | 120/0.5 = 240 s |
| Torque at saturated error (Y, NOMINAL) | 73.3 | µN m | ch10_loop_design.py | — | ≪ 2 mN m |
| Simulator 120° acquisition: peak relative rate; < 1°; < 0.1° | 0.501 °/s; 259 s; 328 s | — | ch10_sim_loop.py | — | Linear model |
| 30° bang-bang slew in 120 s: α; torque Y; peak rate; momentum | 1.45e-4 rad s⁻²; 21.8 µN m; 0.500 °/s; 1.309 mN m s | — | ch10_loop_design.py | — | 4φ/T² |
| Simulator 30° slew at 0.5 °/s: completion; peak |ω|; peak wheel torque | 60 s; 0.590 °/s; 63.1 µN m | — | ch10_sim_loop.py | — | test_slew_30deg (< 300 s) |
| Gyroscopic term for 20 mN m s at orbit rate | 22.1 | µN m | ch09_10_11_problems.py | — | 34× the 0.648 µN m RSS |
| Wing separation 1 Hz / closed loop: NOMINAL, FINE | 111×, 56× | — | ch10_loop_design.py | S1 E-07 ≥ 1 Hz | — |
| FINE integral corner ω_n/8 | 0.0100 | rad s⁻¹ | ch10_loop_design.py | — | time constant 100 s |
| Estimate noise; pointing jitter through the FINE loop (1σ) | 4.83; 3.09 | arcsec | ch09_10_11_problems.py | K 0.206, NEA 3″ per averaged fix, ARW 3.6″ per 1 s; 1 s hold, 0.5 s steps | Estimate σ equals the Riccati value 4.81″ |
| FINE four wheels: mean, 99th, max total error | 0.0103, 0.0499, 0.0730 | deg | ch10_sim_loop.py | 954 s in FINE | aocs.yaml 0.0208° (different geometry) |
| FINE three wheels (RW4 off, spun down) | 0.0119, 0.0534, 0.0765 | deg | ch10_sim_loop.py | — | aocs.yaml 0.0188° |
| RW4 isolated in FINE: momentum; peak error; time; back < 0.05° | −6.51 mN m s; 12.67°; 33 s; 134 s | — | ch10_sim_loop.py | — | Bias momentum I_w × 1200 rpm = 6.53 mN m s (H4) |
| Deployed NOMINAL gains (problem 2) | Kp 1.363e-3, 4.45e-4, 9.70e-4; Kd 2.386e-2, 7.78e-3, 1.697e-2 | — | ch09_10_11_problems.py | E1 | — |
| Bandwidth ratio X, stowed gains on deployed inertia | 0.65 | — | ch09_10_11_problems.py | √(0.180/0.426) | — |
| Torque gain 0.5 on Y: ω_eff, ζ_eff | 0.0400, 0.350 | rad s⁻¹, — | ch09_10_11_problems.py | — | √g scaling |
