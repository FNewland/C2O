# S2 number log — Chapter 10 (variable and storage devices)

Scripts: `analysis/ch10_cooler.py` (→ `ch10_cooler.json`), `analysis/ch10_pcm.py` (→ `ch10_pcm.json`),
`analysis/ch10_vardevice.py` (→ `ch10_vardevice.json`); network from `ch09_harness.py`. Run 2026-12-01.
Rerun in that order (`ch10_vardevice.py` imports `ch10_cooler.py`).

| Quantity | Value | Unit | Inputs | Independent check |
|---|---|---|---|---|
| FPA parasitic UA | 0.833 | W/K | tcs.yaml fpa zone 100 J/K / 120 s | NUMBERS H6 |
| Lift, pumped heat, COP at +12 °C sink | 27.0; 22.5; 1.50 | K; W; — | setpoint −15 °C, 15 W | tcs.yaml derivation 1.50 |
| Carnot COP; fraction | 9.56; 15.7 % | — | Tc/ΔT | tcs.yaml 9.56, 15.7 % |
| TEC COP_max (Goldsmid), ZT 0.73 / 0.70 | 0.87 / 0.83 | — | Tm mean of Th, Tc | tcs.yaml quotes 0.88 (Tm choice) |
| Floor at +12 °C (idle); margin | −20.4; +5.4 | °C; K | η 0.23, quadratic | bracketed root identical |
| Floor at +16.4 °C (engine nominal standby, cooler on); margin; COP needed (fraction) | −16.2; +1.2; 1.74 (21.2 %) | — | — | engine "≈ 2 K" margin (transient vs steady) |
| Floor at +37.9 °C imaging (engine hot); margin; COP needed (fraction) | +5.1; −20.1; 3.07 (63.0 %) | — | Q_L 2 W | engine FPA +5.1 °C (exact) |
| Sink limit for −15 °C: idle / imaging / TEC idle | +17.7 / +16.5 / +6.6 | °C | brentq | — |
| Carnot-limit lift (η 1, no load, uncapped) | 63.2 | K | — | residual 7e-15 W |
| Floor slope vs sink | 0.99 | K/K | 21.5 K sink → 21.3 K floor | near-linear as derived |
| Cooler bus cost (engine): structure / OBC / imager rise | 13.2 / 13.2 / 5.5; 0.88 K/W | K | §8.1 nominal vs cooler off | Ch 12 slope 0.86 K/W |
| Imager if it followed structure | +24.1 | °C | 10.9 + 13.2 | > 17.7 limit |
| Imager island C | 1125 | J/K | payload 990 + panel_mz 135 | — |
| Capture pulse: E; ΔT; eicosane mass | 372; 0.33; 1.5 | J; K; g | 3.1 W × 120 s; L 246 kJ/kg [SSC21-P2-06 published value] | OBC study 0.3 K |
| 10-min pass: E; ΔT adiabatic; PCM; device | 1860; 1.65; 7.6; 15 | J; K; g; g | [ASSUMPTION 50 % PCM fraction] | — |
| Problem 1: 20 W × 10 min | 12 kJ; 48.8 g eicosane; 49.2 g octadecane | — | L 246/244 kJ/kg | — |
| Island hot idle / imaging equilibrium; G_eff; τ | +21.2 / +38.4; 0.181; 6220 s (1.73 h) | °C; W/K | Newton steady state, hot inputs | first-order 120 s rise 0.33 K = adiabatic |
| 10-min pass rise with rejection | 1.58 | K | first-order | ≈ adiabatic 1.65 |
| Continuous hot imaging: t to 37 °C; 12 h end with/without 30 g PCM; melt fraction | 4.4 h; +37.1 / +38.3 °C; 0.82 | — | lumped island, G_pcm 2 W/K [ASSUMPTION] | PCM heat flow ≤ 0.181×1.4 ≈ 0.25 W |
| −Z ε baseline (area-weighted) | 0.914 | — | 0.85×0.92 + 0.15×0.88 | THERMAL_MODEL.md 0.91 |
| Table 10.1 rows (ε_white 0.92/0.70/0.50/0.30/0.15): cold min | −30.5/−25.9/−20.8/−14.4/−8.4 | °C | cold shed lines off, β −20.8, sim conv. | single-node estimate 46 K per halving vs network 13.4 K (paths explained) |
| … nominal imager mean | +11.3/+15.6/+20.5/+26.9/+33.3 | °C | nominal cooler off | — |
| … nominal FPA floor imaging | −19.9/−15.9/−11.3/−5.2/+0.8 | °C | cooler model | — |
| … hot imager mean | +38.7/+45.1/+52.6/+62.5/+72.7 | °C | hot, physical conv. | — |
| Survival heater P → imager min (0/0.5/1/1.5/2/3 W) | −30.5/−26.5/−22.6/−18.8/−15.1/−8.0 | °C | cold shed, β −20.8 | slope 7.5 K/W vs hot-island 5.5 K/W; (243/311)³ = 0.48 |
| P for −20 °C / −25 °C min | 1.35 / 0.70 | W | interpolation | — |
| Trade totals (baseline / power-heavy) | heater 4.10/3.80; rule 3.70/4.15; VE 3.25/3.40; PCM 2.95/3.55; deployable 2.70/3.30 | — | scores [ASSUMPTION: author judgement] | weights sum 1.00 |
| Problem 6 tie | w = 0.22, 3.94 | — | heater 3.50+2w, rule 4.60−3w | — |
| Problem 4 louvre | εA 0.0209 / 0.0137 m²; ratio 1.52; A 0.0261 m²; ε_closed 0.53 | — | 10 W @ 30 °C, 5 W @ 10 °C | — |
| Problem 5 switch | G_on ≥ 0.10, G_off ≤ 0.05 W/K, 2:1 | — | 1 W | — |
| PCM cycles in 3 years | ≈ 16 700 | — | 15.24 orbits/day | — |
