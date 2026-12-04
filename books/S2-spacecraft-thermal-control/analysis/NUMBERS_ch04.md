# S2 number log — Chapter 4 (View factors and radiative exchange)

Drafting pass 1, 2026-12-01. Scripts: `ch04_viewfactors.py` (closed forms, Monte Carlo tracer, Earth factors,
linearisation; ~10 s, seed 20261201), `ch04_internal_exchange.py` (~10 s, seed 42), `ch04_wing_body_vf.py` (~10 s,
seed 7; reads `ch03_wing_plate.json`). `tools/viewfactor` does not exist; these scripts stand in for it.

## Closed forms and Monte Carlo (`ch04_viewfactors.py`)

| Number | Value | Method | Independent check |
|---|---|---|---|
| Perpendicular unit squares | 0.20004 | [Calc] closed form | catalogue value (HOWELL) 0.20004; MC 10⁶ rays 0.20002 |
| Parallel unit squares, c = 1 | 0.19982 | [Calc] | MC 0.20035 ± 0.00063 |
| Parallel 2×1 at 0.5; perp 1×1→1×2; 1×2→1×1 | 0.50899; 0.23285; 0.11643 | [Calc] | reciprocity 0.23285 = 2 × 0.11643; MC A1F12 0.23296, A2F21 0.23342 |
| Cube: opposite + 4 adjacent | 1.0000 | [Calc] | MC row sum 1.0000, none to space |
| MC RMS error (N = 10²…10⁶) | 0.0331, 0.0219, 0.0129, 0.0081, 0.0055, 0.0021, 0.0012, 0.00061, 0.00029 | [Calc] 20 (5) repeats | binomial σ 0.040 … 0.00040 |
| Rays for ±0.005 at 95 % | 24 590 (F 0.2); 38 416 (F 0.5) | [Calc] (1.96/δ)² F(1−F) | — |
| Earth F nadir / 45° / 60° / side / sphere | 0.8565 / 0.6322 / 0.5086 / 0.2647 / 0.3106 | [Calc] c2o_core | quadrature 0.8565 / 0.6323 / 0.5088 / 0.2650 / mean over cos θ 0.3106 |
| ρ; full-view and no-view limits | 67.74°; 22.26°; 157.74° | [Calc] | — |
| Linearised h: secant 250–290 K; error at 290 K / at mean | 4.489 W/(m² K); +23.2 % / −0.55 % | [Calc] | — |
| 330–290 K | 6.785; −18.5 % / −0.41 % | [Calc] | — |
| 4σT³ at 283 K | 5.15 W/(m² K) | [Calc] (`ch04_internal_exchange.py` derived) | — |
| Problems: hemisphere cavity F; apparent ε (0.85) | 0.5; 0.919 | [Calc] | — |
| Problem 4.4 cube (ε 0.9/0.1/0.5) | B_top,bottom 0.0358, B_bottom,top 0.3220, (εA) 0.0322 m²; B row sums 1.0000 | [Calc] Gebhart | reciprocity εAB symmetric |

## Internal enclosure (`ch04_internal_exchange.py`)

| Number | Value | Method | Independent check |
|---|---|---|---|
| F to core (±X, ±Y, +Z, −Z) | 0.861/0.860, 0.759/0.758, 0.732, 0.733 | [Calc] MC 2×10⁵ rays | F row sums 1.0000 (core 1.0005) |
| (εA) to core, m² | 0.0548/0.0547, 0.0219/0.0218, 0.0129, 0.0008 | [Calc] Gebhart | radiosity route agrees to 5e-5; parallel-plate bound +X 0.0611 |
| (εA) to other panels | 0.0127, 0.0087/0.0088, 0.0062, 0.0004; ratio to core 0.23…0.49 | [Calc] | — |
| Configured / computed | 0.55, 0.69, 0.78, 3.97 | [Calc] | — |
| Gap 5 / 20 mm (εA) to core | +X 0.0584 / 0.0472; +Y 0.0246 / 0.0166; +Z 0.0148 / 0.0094; −Z 0.0009 / 0.0005 | [Calc] | bracket the 10 mm values |
| Implied interior ε | ±X 0.567, ±Y 0.653/0.654, +Z 0.711, −Z inner 0.199 | [Calc] bisection | — |
| −Z leak at ΔT 20 K (283/263 K) | configured 0.28 W, computed 0.07 W, conduction 0.8 W | [Calc] | → S2-DR-04 |
| +X view not on core | 13.9 % | [Calc] | — |

## Wing–body (`ch04_wing_body_vf.py`)

| Number | Value | Method | Independent check |
|---|---|---|---|
| F +Y face → wing (both sides) | 0.327 (a 90°) … 0.402 (a 0°); orbit mean 0.356 | [Calc] MC reciprocity | direct trace 0.3978 (0°), 0.3261 (90°) |
| F wing side → +Y face | 0.041 … 0.051 (se 0.0005) | [Calc] | wing/face area ratio 3.91 |
| F wing front → +X | ≤ 0.0083 | [Calc] | +Z sees none (geometry) |
| +Y Earth view hidden | 0.097 … 0.122 of 0.2645 (mean 0.107) | [Calc] | F_earth MC 0.2645 vs closed 0.2647 |
| Irradiation from wing (orbit mean) | 4.06 W | [Calc] | product of means 4.057 W (mean σT_w⁴ 424.8 W/m²) |
| Earth load hidden | 1.14 W | [Calc] 2.82 W × F_blocked/F_earth | — |
| Net change on +Y panel | +2.92 W | [Calc] | — |
| Net exchange wing–panel at 0 °C | −1.62 … +3.14 W | [Calc] | — |
| +Y local ΔT; body ΔT (both wings) | 2.0 K (G 1.47 W/K); 4.7 K (εA 0.2470, 7.1 °C) | [Calc] | → S2-DR-05 |

Assumptions: [ASSUMPTION: core gap 10 mm]; [ASSUMPTION: interior ε 0.85, −Z inner 0.05]; [ASSUMPTION: no hinge
stand-off]; [ASSUMPTION: +Y panel at 0 °C for the exchange estimate; single-reflection approximation].
