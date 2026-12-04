# L1 — Numbers, Chapter 3 (Registration and the State of registry)

Script: `analysis/ch03_registration.py` (run 2026-12-01; outputs `analysis/ch03_registration.json`, `analysis/ch03_heights.npz`). Inputs: `orbit.yaml` TLE and t0_epoch; μ = 398 600.4418 km³/s², R_E = 6 378.137 km, J₂ = 1.08262668 × 10⁻³, WGS-84 f = 1/298.257223563; python-sgp4 2.27; CA-SER-E-1221 dates.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Period from mean motion | 94.49 | min | C | 1440/15.24 | O1 NUMBER_LOG 94.49 |
| Nodal period, first-order J₂ | 94.55 | min | C | n, a_Brouwer, e, i | SGP4 ascending-node crossings over 1 day: 94.55 min |
| Nodal − anomalistic | 3.6 | s | C | difference | sign: 5cos²i − 1 = −0.917 < 0 ⇒ ω̇ < 0 ⇒ T_N > T |
| RAAN rate | 0.9881 | deg/day | C | J₂ secular | sun-synchronous 0.9856 °/day (orbit.yaml derivation) |
| Route A: a / apogee / perigee | 6 871.9 / 494.6 / 493.0 | km | C | Kepler from n | P3.3 function reproduces it |
| Route B: a / apogee / perigee | 6 868.9 / 491.6 / 489.9 | km | C | SGP4 Brouwer a | orbit.yaml comment a = 6 868.9 km |
| Route C: osculating geocentric max/min − R_E | 502.0 / 485.5 | km | C | SGP4, 10 s steps, 1 day | brackets A and B as it must |
| Route D: geodetic max / min / mean | 523.0 / 495.9 / 505.8 | km | C | SGP4 + WGS-84 | series baseline 505.8 km mean |
| Spread of apogee across routes | 31.4 | km | C | 523.0 − 491.6 | ≈ equatorial–polar radius difference 21.4 km plus short-period terms |
| Registration values (route A, rounded) | 94.5 min; 97.39°; 495 km; 493 km | – | C | – | – |
| Launch → note verbale: LEO 3 / Transporter-9 | 433 / 317 | days | C | CA-SER-E-1221 | by hand |
| Transporter-9 launch → Register entry | 328 | days | C | 2023-11-11 → 2024-10-04 | by hand |
| Kepler-1 re-entry → note verbale | 578 | days | C | 2023-02-23 → 2024-09-23 | by hand |
| P3.3 (n 15.10, e 0.0012, i 97.5°): a / apogee / perigee / T / T_N | 6 914.3 / 544.5 / 527.9 / 95.36 / 95.42 | km, min | C | route A | same code as EOSAT-1 route A check |
