# P1 Ch. 14 — Numbers

Run 2026-12-01. Scripts: `ch14_onorbit_snr.py`, `ch14_geolocation.py`, `ch14_constraints.py`, `ch14_problems.py`.

| ID | Quantity | Value | Inputs | Independent check |
|---|---|---|---|---|
| G1 | Ground displacement: 0.05° gate / 0.10° misalignment / 0.007° / 0.5° | 447.7 m (13.41 GSD) / 895.4 m (26.81) / 62.7 m (1.88) / 4476.9 m (134.08) | C: 513 km, aocs.yaml; A: 0.10° | small angle vs tangent ≤ 0.1 m |
| G2 | Per-image error (pointing, GCP 0.3 px, orbit 10 m) | 64.3 m | A: GCP, orbit | — |
| G2.1 | Residual bias N = 5 / 10 / 20 / 40 | 28.7 / 20.3 / 14.4 / 10.2 m | — | MC 28.5 / 19.9 / 14.3 / 10.2 |
| G3 | Budget (20 images): pointing 62.7, orbit 10.0, time 7.0, thermo-elastic 8.3, bias 14.4 m; RSS | 66.0 m, 1.98 GSD; pointing 90.2 % of variance | A: 1 ms time tag; ch12 S3 | ≈ H6 62.7 m when one term dominates |
| S | Model SNR at 2.0 ms 443/560/665/865 | 70.6 / 90.4 / 59.3 / 24.7 | H3 signal × 2/4.098; X-04 | = H3 2.0 ms values |
| S.1 | E1 / E2 / E3 medians | 68.9/70.5/70.2; 87.6/90.7/90.9; 58.4/59.3/59.5; 24.6/24.7/24.7 | A: texture 0.5 %, 6 px; gradient 2 % | no-scene limit 443: E1 70.9, E2 70.6 |
| S.2 | E1 / E2 bias | −2.4/−0.2; −3.0/+0.3; −1.5/0.0; −0.2/0.0 % | — | — |
| S.3 | 9×9 aggregate measured / √81 law; ratio | 302.7/635.3 (0.477); 326.0/813.3 (0.401); 294.8/533.9 (0.552); 190.3/222.3 (0.856) | — | — |
| S.4 | Relative uncertainty of one 16×16 window estimate | 4.57 % | — | √(1/(2·239)) |
| C1 | Orbit period; thermal limit fraction; power duty minutes | 94.49 min; 0.318; 72.8 min | C: TLE, manual 06 | 1440/15.24 |
| C1.1 | Capture duration; strip | 8.39 s; 59.1 km | C: 2048 lines, 244 Hz | H2 59.1 km |
| C1.2 | Cooler energy per 660 s activity at 15 W / 4.81 W; battery share | 2.75 / 0.88 Wh; 2.75 % | C: activity_types.yaml; ch12 T3 | — |
| C1.3 | 4 MiB dump with 0.8 allowance; fraction of 445 s pass | 327.7 s; 0.74 | C: ttc.yaml; manual 06 §8 | O1 327.7 s |
| C2 | Card active times (estimates) COM-009/010/012/011; total | 25/50/40/75 min; 3.17 h | A: from cards' timed steps | — |
| C3 | Slope σ, 1 % per view, monthly: 1 / 2 / 3 yr | 1.003 / 0.354 / 0.193 %/yr | — | MC 0.993 / 0.354 / 0.193; Ch. 10 §10.5.1 0.193 |
| C3.1 | Months to detect 0.5 %/yr at 2σ; views per year for it in 1 yr | 31; 193 | — | Ch. 10: 31 months |

Problems (`ch14_problems.py`): P14.1 1343.1 m, 40 px; P14.2 −3.0 / +0.3 %, 0.401; P14.4 −16…−10 °C, −3 °C, 60 s,
−22.5 °C; P14.5 1.003 %/yr, 31 months; P14.6 28.7 m, 70.5 m, 2.11 GSD; P14.7 2 activities, 22.0 min; P14.8 27.5 / 8.8 Wh.
