# NUMBERS — Chapter 14 (correlation)

Run 2026-12-01. Scripts: `ch14_simarticle.py` (loads `sim/.../models/thermal_network.py` read-only as the test
article), `ch14_correlation.py` (seed 20261201), `ch14_inflight.py` (seed 20261202), `ch14_problems.py`.
Rerun order: correlation, inflight, problems. Measurement noise σ = 0.25 K [ASSUMPTION: X5 ±0.5 K read as 2σ].

## WE14.1 synthetic balance correlation

| Number | Value | Check |
|---|---|---|
| Code check at true parameters (test article vs book model) | 3.6e-12 K, 1.7e-13 W | independent codes agree to round-off: second method |
| True battery heater duty hot / cold / survival | 0 / 9.86 / 45.47 % | |
| Start set | conductances ×1.3/×0.7 alternating, (εA)int ×1.3, ε_ext ×0.92 | |
| Before: mean / sd / max / n>5 K / duty error | +4.85 K / 1.81 K / 9.85 K / 19 of 42 / 18.5 pts | mean dominated by ε_ext: −73 K per ln ε × ln 0.92 = +6.1 K, consistent |
| After: mean / sd / max / duty error | −0.0005 K / 0.22 K / 0.57 K / 0.24 pts | sd ≈ injected σ 0.25 K: residual = noise |
| nfev | 8 | |
| Fitted multipliers (1σ ln) | pmX 1.015 (0.102); pmY 1.002 (0.079); pZ 0.933 (0.107); mZ 0.915 (0.259); obc 0.974 (0.077); bat_pY 1.010 (0.043); bat_str 0.966 (0.193); payload_mZ 1.049 (0.088); ttc 0.990 (0.037); aocs 0.957 (0.018); eA_int 1.081 (0.731); eps_ext 1.0006 (0.0011) | all within 2σ of truth (1.0) |
| Singular values (max, min) / condition | 1559.4, 1.26 / 1236 | |
| Top correlations | mZ–eA_int −0.991; pmX–eA_int −0.914; pmX–mZ +0.904; pmY–eA_int −0.875; pmY–mZ +0.867; obc–eA_int −0.865 | |
| Sensitivity: ε_ext column | −73 K/ln (hot), −50…−56 (survival) | single node dT/dlnε = −T/4 = −75 K at 300 K (ch14_problems text) |
| 10 % ε change in hot case | −6.96 K | −73 ln 1.1 |
| −Z back linearised G at 300 K | 0.018 W/K | 4σ·0.003·300³ |
| Four-case fit (extra 3 W on −Z face): 1σ mZ / eA_int; condition; corr mZ–eA | 0.166 / 0.590; 1095; −0.985 | improvement vs 0.259 / 0.731; 1236 |
| Flight hot-case 2σ from parameter covariance: OBC / battery / imager | 0.33 / 0.43 / 0.47 K | linearised propagation, central differences |
| Fitted-model error vs truth (same) | −0.04 / −0.11 / −0.17 K | within 2σ |
| Start-set error (same) | +4.28 / +5.22 / +7.55 K | |

## WE14.2 / 14.3 in-orbit correlation (`ch14_inflight.py`)

| Number | Value | Check |
|---|---|---|
| Samples per sensor (3 orbits at 60 s) | 284 | 3 × 94.49 min / 1 min |
| Model at true parameters vs data: mean / sd / max | +0.026 / 0.253 / 0.98 K | equals noise: transient code check |
| Before (start ±30 %): mean / sd / max | +0.17 / 1.55 / 5.04 K; RMS −Y 1.91 K, −Z 0.23 K | −Z unperturbed, consistent |
| After: mean / sd / max | +0.02 / 0.253 / 0.96 K | |
| Fitted pmX / pmY / pZ / obc (1σ ln) | 1.000 (0.0018) / 0.999 (0.0022) / 0.994 (0.0024) / 1.009 (0.0034) | pZ, obc 2.4σ, 2.6σ off: model-form floor ≈ 1 % |
| Max |correlation| among the four | 0.21 | eclipse transient decorrelates |
| nfev | 13 | |

## Problems (`ch14_problems.py`)

P14.1 mean 1.39 K, sd 2.08 K, one > 5 K. P14.2 −0.991; 0.259→0.166, 0.731→0.590. P14.3 P_h 0.789 W, G 0.250 W/K;
0.273 W/K with +0.5 K error. P14.5 94.5 samples/orbit, 33.4 in eclipse. P14.6 factor 2.08; condition 1236.
