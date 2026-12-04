# EOSAT-1 extension values proposed in Chapter 2 (refines X4; for the editor)

**X4 (refined) — design environments matched to time constant.** Source NASA/TM-2001-211221 Tables 4.2.3-3 (high inclination) and 4.2.1-1 (orbit-average albedo correction ⟨C⟩, 0.0508 at |β| 20.8°, 0.0612 at 31.2°); solar flux from S0 = 1361 W/m² and e = 0.0167. Albedo values below already include ⟨C⟩ and are for analyses that weight albedo by cos(SZA).

| Set | Use | S (W/m²) | Albedo | OLR (W/m²) | β |
|---|---|---|---|---|---|
| Hot, 90 min | structure, battery, internal units, body | 1407.6 | 0.321 | 244 | −31.2° |
| Cold, 90 min | same | 1316.7 | 0.311 | 193 | −20.8° |
| Hot, 896 s | panels, wings, radiators (τ ≈ 5–20 min) | 1407.6 | 0.261 | 294 | −31.2° |
| Cold, 896 s | same | 1316.7 | 0.381 | 148 | −20.8° |
| Hot / cold, 128 s | nodes with τ < ~5 min where single-scene response matters | 1407.6 / 1316.7 | 0.281 (max OLR) or 0.551 (max albedo) / 0.431 | 331 or 184 / 111 | as above |

Governing pair chosen on the EOSAT-1 body (90 min) and on the −Z radiator (896 s) by `analysis/ch02_environment_cases.py`. The simulator keeps its configured sets (1414/0.35/261, 1322/0.25/218); body temperatures with the two differ by 1.4 K hot and 0.8 K cold. Finding S2-DR-03 (provisional). Consistency: no configured value changes.
