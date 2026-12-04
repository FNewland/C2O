# S5 Chapter 7 — proposed update to extension X3 (no new extension)

**X3 — Orbit-determination accuracy requirements.** Keep the values (definitive 20 m 3D 1σ; predicted along-track
1 km 1σ at 24 h, 5 km at 72 h) and replace "[ASSUMPTION] until computed" with the analysis now done:

- Definitive: six-hour GPS batch on the simulator GPS model gives an actual 3D error of 7.0 m against SGP4
  truth (formal 0.38 m), range-only from five stations 4.5 m RMS (1 day); X3 met with margin (Ch 7, WE 7.1, 7.4).
- Prediction: with B = 77.9 kg/m² and a 20 % (1σ) density forecast error, along-track 1σ is 553 m at 24 h and
  4959 m at 72 h (Ch 8, WE 8.4); the 72 h limit is met with 0.8 % margin. The density forecast dominates (536 m
  at 24 h from density alone); tracking contributes about 40 m (Ch 7, Table 7.3).
- With the geometric B = 21.3 kg/m² (finding S5-DR-51) the prediction becomes 2025 m at 24 h and 18.2 km at
  72 h: X3 cannot be met by any tracking. If S5-DR-51 re-baselines B, X3's prediction values must be relaxed
  (to about 2.5 km at 24 h and 20 km at 72 h) or the prediction interval for screening deliveries shortened.

Consistency: no configuration value changes. Inputs: `analysis/ch07_*.py`, `analysis/ch08_write_oem.py`.
